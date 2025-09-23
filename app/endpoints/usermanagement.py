from collections import defaultdict
from typing import Optional
from fastapi import APIRouter, HTTPException, Header, Query, status, Request
from sqlalchemy import and_, distinct, func, select
from app.database import Session
from app.logging.logger import logger
from app.logging.local_logging import stack_trace

from app.dependencies import check_authorization
from app.models_definitions.permission import Permissions
from app.models_definitions.rolePermissionMap import RolePermissionMap
from app.models_definitions.roles import Roles
from app.models_definitions.team import Team
from app.models_definitions.teamrolemap import TeamRoleMap
from app.models_definitions.userRoleMap import UserRoleMap
from app.models_definitions.users import Users
from app.models_definitions.userteamRoleMap import UserTeamRoleMap
from app.services.datavalidation import get_user_details
from app.services.usermanagement import (
    check_role,
    get_permission_details,
    get_permission_names,
    get_roles,
    get_total_count
)


router = APIRouter()


@router.get("/permissions")
async def get_all_users(page: int, page_size: int, authorization: str = Header(None)):
    try:
        user_name = await check_authorization(authorization)
        user_role = await check_role(user_name)
        user_id = await get_user_details(user_name)
        skip = (page - 1) * page_size

        if user_name:
            total = await get_total_count("permission")
            if "maintainer" in user_role:
                async with Session() as session:
                    roles = await get_roles(skip, page_size, "maintainer", user_id.id)
                    for row in roles:
                        role_ids = [row["Roles"].id for row in roles]
                    permission_id_query = await session.execute(
                        select(distinct(RolePermissionMap.permission_id)).where(
                            RolePermissionMap.role_id.in_(role_ids)
                        )
                    )
                    permission_ids = [
                        permission[0] for permission in permission_id_query.all()
                    ]

                    if not permission_ids:
                        return {"message": "No permissions found"}

                    permissions = await get_permission_details(
                        skip, page_size, "maintainer", permission_ids
                    )
                    total_query = await session.execute(
                        select(
                            func.count(distinct(RolePermissionMap.permission_id))
                        ).where(RolePermissionMap.role_id.in_(role_ids))
                    )
                    total = total_query.scalar_one()
            else:
                permissions = await get_permission_details(skip, page_size)

            return {
                "total": total,
                "page": page,
                "page_size": page_size,
                "data": permissions,
            }
        return "not found"
    except Exception as e:
        logger.error(f"Error while retrieving users: {str(e)} \n {stack_trace}")
        raise HTTPException(status_code=e.status_code, detail=e.detail)


@router.get("/permissions/{permission_id}")
async def get_all_permissions(permission_id: int, authorization: str = Header(None)):
    try:
        user_name = await check_authorization(authorization)
        if user_name:
            # 1. Fetch permission metadata
            async with Session() as session:
                stmt = select(Permissions).where(Permissions.id == permission_id)
                res = await session.execute(stmt)
                permission = res.scalar_one_or_none()

                if not permission:
                    raise HTTPException(status_code=404, detail="Permission not found")

                # 2. Fetch assigned roles
                rp_stmt = select(RolePermissionMap.role_id).where(
                    RolePermissionMap.permission_id == permission_id
                )
                rp_res = await session.execute(rp_stmt)
                role_ids = [r.role_id for r in rp_res.all()]

                # 3. Fetch roles with member count and status
                roles_stmt = (
                    select(
                        Roles.id,
                        Roles.role_name,
                        Roles.description,
                        func.count(func.distinct(Roles.id)).label("member_count"),
                        Roles.is_deleted,
                    )
                    .where(Roles.id.in_(role_ids))
                    .outerjoin(RolePermissionMap, Roles.id == RolePermissionMap.role_id)
                    .group_by(Roles.id)
                )
                roles_result = await session.execute(roles_stmt)
                assigned_roles = []
                for r in roles_result.all():
                    assigned_roles.append({
                            "roleId": r.id,
                            "roleName":r.role_name,
                            "description": r.description,
                            "membersCount": r.member_count,
                            "status": "active" if not r.is_deleted else "inactive",
                        })

                # 4. Fetch team_ids from team-role map
                team_stmt = (
                    select(
                        Team.id,
                        Team.team_name,
                        Team.description,
                        func.count(UserTeamRoleMap.id.distinct()).label("member_count"),
                        Team.is_deleted
                    )
                    .join(UserTeamRoleMap, (Team.id == UserTeamRoleMap.team_id))
                    .join(Roles, Roles.id == UserTeamRoleMap.role_id)
                    .join(
                        RolePermissionMap,
                        RolePermissionMap.role_id == UserTeamRoleMap.role_id,
                    )
                    .where(RolePermissionMap.permission_id == permission_id)
                    .group_by(Team.id)
                )
                team_result = await session.execute(team_stmt)
                assigned_teams = []
                for t in team_result.all():
                    
                    assigned_teams.append({
                            "teamId": t.id,
                            "teamName": t.team_name,
                            "description": t.description,
                            "membersCount": t.member_count,
                            "status": "active" if not t.is_deleted else "inactive"
                        })

                # 5. Fetch users assigned via roles
                user_stmt = (
                    select(Users.id, Users.ldap_id, Users.is_active)
                    .distinct()
                    .join(TeamRoleMap, (Users.id == TeamRoleMap.user_id) & (TeamRoleMap.is_deleted == False) )
                    .join(
                        RolePermissionMap,
                        TeamRoleMap.role_id == RolePermissionMap.role_id,
                    )
                    .where(RolePermissionMap.permission_id == permission_id)
                    .distinct(Users.id)
                )

                user_result = await session.execute(user_stmt)

                assigned_users = []
                for u in user_result.all():
                    team_stmt = (
                        select(Team.team_name)
                        .join(UserTeamRoleMap, Team.id == UserTeamRoleMap.team_id)
                        .join(
                            TeamRoleMap, TeamRoleMap.role_id == UserTeamRoleMap.role_id
                        )
                        .where(and_(TeamRoleMap.user_id == u.id, TeamRoleMap.is_deleted == False))
                        .where(TeamRoleMap.user_id == u.id)
                    )
                    team_res = await session.execute(team_stmt)
                    team_names = [t[0] for t in team_res.all()]
                    teams_with_permission_stmt = (
                        select(Team.team_name)
                        .join(UserTeamRoleMap, Team.id == UserTeamRoleMap.team_id)
                        .join(
                            RolePermissionMap,
                            RolePermissionMap.role_id == UserTeamRoleMap.role_id,
                        )
                        .join(
                            TeamRoleMap,( TeamRoleMap.role_id == UserTeamRoleMap.role_id)
                        )
                        .where(
                            TeamRoleMap.user_id == u.id,
                            RolePermissionMap.permission_id == permission_id,
                        )
                    )
                    teams_with_permission_res = await session.execute(
                        teams_with_permission_stmt
                    )
                    teams_with_permission = [
                        t[0] for t in teams_with_permission_res.all()
                    ]
                    assigned_users.append(
                        {
                            "userId": u.id,
                            "userAlias": u.ldap_id,
                            "email": "N/A",
                            "name": "N/A",
                            "team": teams_with_permission,
                            "teamsList": team_names,
                            "status": "active" if u.is_active else "inactive",
                        }
                    )

                data = {
                    "permissionId": permission.id,
                    "name": permission.permission_name,
                    "description": permission.description,
                    "category": permission.category,
                    "riskLevel": permission.risk_level,
                    "updatedAt": permission.updated_dt,
                    "updatedBy": "N/A",
                    "status": permission.status,
                    "permissionUsers": assigned_users,
                    "permissionTeams": assigned_teams,
                    "permissionRoles": assigned_roles,
                }

                # 6. Final response
                return {"data": data}

        return "not found"
    except Exception as e:
        logger.error(f"Error while retrieving users: {str(e)} \n {stack_trace}")
        raise HTTPException(status_code=500, detail=f"{str(e)}")


@router.get("/roles")
async def get_all_roles(page: int, page_size: int, authorization: str = Header(None)):
    try:
        user_name = await check_authorization(authorization)
        user_role = await check_role(user_name)
        user_id = await get_user_details(user_name)
        if user_name:
            total = await get_total_count("role")

            skip = (page - 1) * page_size

            if "maintainer" in user_role:
                async with Session() as session:
                    roles = await get_roles(skip, page_size, "maintainer", user_id.id)
                    for row in roles:
                        role_ids = [row["Roles"].id for row in roles]
                    total = await get_total_count("roleMaintainer", user_id.id)

            else:
                roles = await get_roles(skip, page_size)
                for row in roles:
                    role_ids = [row["Roles"].id for row in roles]

            if not role_ids:
                return {
                    "page": page,
                    "page_size": page_size,
                    "total": 0,
                }

            permissions = await get_permission_names(role_ids)

            role_perm_map = defaultdict(list)
            for row in permissions:
                role_perm_map[row["role_id"]].append(row["permission_name"])
            async with Session() as session:
                from sqlalchemy import text
                user_count_stmt = text(
                    "SELECT team_role_map.role_id, COUNT(DISTINCT team_role_map.user_id) "
                    "FROM team_role_map "
                    "WHERE team_role_map.role_id = ANY(:role_ids) AND team_role_map.is_deleted = false "
                    "GROUP BY team_role_map.role_id"
                )
                user_count_res = await session.execute(user_count_stmt, {"role_ids": role_ids})
                user_count_map = {r[0]: r[1] for r in user_count_res.fetchall()}

                # Team count mapping
                team_count_stmt = text(
                    "SELECT team_role_map.role_id, COUNT(DISTINCT team_role_map.team_id) "
                    "FROM team_role_map "
                    "WHERE team_role_map.role_id = ANY(:role_ids) AND team_role_map.is_deleted = false "
                    "GROUP BY team_role_map.role_id"
                )
                team_count_res = await session.execute(team_count_stmt, {"role_ids": role_ids})
                team_count_map = {r[0]: r[1] for r in team_count_res.fetchall()}

                # Fetch updated_by user names
                updater_ids = list(
                    set(
                        [
                            row["Roles"].updated_by
                            for row in roles
                            if row["Roles"].updated_by
                        ]
                    )
                )
                updater_stmt = select(Users.id, Users.ldap_id).where(
                    Users.id.in_(updater_ids)
                )
                updater_res = await session.execute(updater_stmt)
                updater_map = {u.id: u.ldap_id for u in updater_res.all()}

                data = [
                    {
                        "roleId": row["Roles"].id,
                        "roleName": row["Roles"].role_name,
                        "description": row["Roles"].description,
                        "status": (
                            "active" if not row["Roles"].is_deleted else "inactive"
                        ),
                        "permissionsList": role_perm_map.get(row["Roles"].id, []),
                        "totalMembersAssignedTo": user_count_map.get(
                            row["Roles"].id, 0
                        ),
                        "totalTeamsAssignedTo": team_count_map.get(row["Roles"].id, 0),
                        "updatedBy": updater_map.get(row["Roles"].updated_by, "-"),
                        "updatedAt": row["Roles"].updated_dt,
                    }
                    for row in roles
                ]

                return {
                    "total": total,
                    "page": page,
                    "page_size": page_size,
                    "data": data,
                }
        return "not found"
    except HTTPException as http_exc:
        raise http_exc
    except Exception as e:
        logger.error(
            f"Error while retrieving users get_all_roles(): {str(e)} \n {stack_trace}"
        )
        raise HTTPException(status_code=500, detail="Internal server error")
