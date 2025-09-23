from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import APIRouter, HTTPException, Header, Query, status, Request
import pytz
from sqlalchemy import delete, func, select
from app.database import Session
from app.logging.logger import logger
from app.logging.local_logging import stack_trace

from app.dependencies import check_authorization
from app.models_definitions.permission import Permissions
from app.models_definitions.rolePermissionMap import RolePermissionMap
from app.models_definitions.roles import Roles
from app.models_definitions.team import (
    Team,
    TeamCreateRequest,
    TeamDeleteRequest,
    TeamUpdateRequest,
)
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
    get_total_count,
    get_user_roles_permissions,
)
from app.services.usermanagementtabs.teams import (
    get_all_teams_info,
    get_role_info_by_permission,
    get_system_access_info,
    get_team_members_count,
    get_team_roles,
    get_updater_map,
)


router = APIRouter()


@router.get("/teams")
async def get_all_teams(page: int, page_size: int, authorization: str = Header(None)):
    try:
        user_name = await check_authorization(authorization)
        user_role = await check_role(user_name)
        user_id = await get_user_details(user_name)
        skip = (page - 1) * page_size
        total = await get_total_count("teams")

        if user_name:
            teams = await get_all_teams_info(skip, page_size)
            team_ids = [team.id for team in teams]

            teams_members_count = await get_team_members_count(team_ids)
            team_roles = await get_team_roles(team_ids)
            team_roles_map = defaultdict(list)
            role_ids = set()

            if "maintainer" in user_role:
                async with Session() as session:
                    teams_res = await session.execute(
                        select(Team)
                        .select_from(TeamRoleMap)
                        .join(Team, TeamRoleMap.team_id == Team.id)
                        .where(
                            TeamRoleMap.user_id == user_id.id
                        )
                        .order_by(Team.updated_dt.desc())
                        .offset(skip)
                        .limit(page_size)
                    )
                    teams = teams_res.scalars().all()
                    team_ids = [team.id for team in teams]

                    teams_members_count = await get_team_members_count(team_ids)
                    team_roles = await get_team_roles(team_ids)
                    total = await get_total_count("teamsMaintainer", user_id.id)

            for team_id, role_id, role_name, description in team_roles:
                team_roles_map[int(team_id)].append(
                    {"team_id": team_id, "role_id": role_id, "role_name": role_name, "description": description},
                )

            if role_ids:
                permission_by_role = await get_role_info_by_permission(role_ids)
            else:
                permission_by_role = {}

            updater_id = [team.updated_by for team in teams if team.updated_by]

            if updater_id:
                update_map = await get_updater_map(updater_id)
            else:
                update_map = {}

            seen = set()
            data = []
            for team in teams:
                if team.id in seen:
                    continue
                seen.add(team.id)

                roles_output = []
                for role in team_roles_map.get(team.id, []):
                    roles_output.append({"roleName" : role["role_name"], "roleId": role["role_id"], "description": role["description"]})
                    role_ids.add(role["role_id"])

                if role_ids:
                    permission_by_role = await get_role_info_by_permission(role_ids)
                    permission_length = len(permission_by_role)
                else:
                    permission_length = 0

                data.append(
                    {
                        "teamId": team.id,
                        "teamName": team.team_name,
                        "description": team.description,
                        "status": team.status,
                        "updatedAt": team.updated_dt,
                        "totalMembersAssignedTo": teams_members_count.get(team.id, 0),
                        "totalPermissionsAssignedTo": permission_length,
                        "rolesList": roles_output,
                        "updatedBy": update_map.get(team.updated_by, None),
                    }
                )
            # if 'maintainer' in user_role:
            #     async with Session() as session:
            #         allowed_team_id_q = await session.execute(select(TeamRoleMap.team_id).where(TeamRoleMap.user_id == user_id.id))
            #         allowed_team_id = {row[0] for row in allowed_team_id_q.all()}

            #         return [
            #             team for team in data
            #             if int(team["teamId"] in allowed_team_id)
            #         ]

            return {"page": page, "page_size": page_size, "total": total, "data": data}

        return {"message": "user not found"}
    except HTTPException as http_exc:
        raise http_exc
    except Exception as e:
        logger.error(f"Error while retrieving users: {str(e)} \n {stack_trace}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/teams/{team_id}")
async def get_team_details(team_id: int, authorization: str = Header(None)):
    try:
        user_name = await check_authorization(authorization)
        async with Session() as session:

            if user_name:
                teams_data = []

                teams = await session.execute(
                    select(Team).where(Team.is_deleted == False, Team.id == team_id)
                )
                team = teams.scalars().first()

                if not team:
                    return {"message": "team not found"}

                    # Get team role mappings using raw SQL
                from sqlalchemy import text
                team_roles_q = await session.execute(
                    text("SELECT user_roles.id, user_roles.role_name, user_roles.description, user_roles.is_deleted "
                         "FROM team_role_map JOIN user_roles ON user_roles.id = team_role_map.role_id "
                         "WHERE team_role_map.team_id = :team_id"),
                    {"team_id": team.id}
                )
                team_roles = team_roles_q.fetchall()

                team_roles_data = []
                for role in team_roles:
                    permissions_q = await session.execute(
                        text("SELECT user_permissions.permission_name "
                             "FROM role_permission_map JOIN user_permissions ON user_permissions.id = role_permission_map.permission_id "
                             "WHERE role_permission_map.role_id = :role_id"),
                        {"role_id": role[0]}
                    )
                    permissions = [p[0] for p in permissions_q.fetchall()]

                    team_roles_data.append(
                        {
                            "roleId": role[0],
                            "roleName": role[1],
                            "description": role[2],
                            "status": ("active" if not role[3] else "inactive"),
                            "permissionsList": permissions,
                        }
                    )

                # Get team users
                team_users_q = await session.execute(
                    select(Users)
                    .join(TeamRoleMap, Users.id == TeamRoleMap.user_id)
                    .where(TeamRoleMap.team_id == team.id, TeamRoleMap.is_deleted == False)
                )
                team_users = team_users_q.scalars().all()

                team_users_data = []
                for user in team_users:
                    # Get all teams user belongs to
                    user_teams_q = await session.execute(
                        select(Team.team_name)
                        .join(TeamRoleMap, (Team.id == TeamRoleMap.team_id))
                        .where(TeamRoleMap.user_id == user.id)
                    )
                    team_names = [t[0] for t in user_teams_q.all()]

                    team_users_data.append(
                        {
                            "userId":user.id,
                            "name": user.ldap_id,
                            "description": user.description,
                            "status": "active" if user.is_active else "inactive",
                            "joinedAt": user.created_dt.isoformat(),
                            "teamsList": team_names,
                        }
                    )

                # Get team permissions (from all roles in the team)
                team_permissions_q = await session.execute(
                    text("SELECT DISTINCT user_permissions.id, user_permissions.permission_name, user_permissions.description, user_permissions.is_deleted, user_permissions.category "
                         "FROM team_role_map "
                         "JOIN role_permission_map ON role_permission_map.role_id = team_role_map.role_id "
                         "JOIN user_permissions ON user_permissions.id = role_permission_map.permission_id "
                         "WHERE team_role_map.team_id = :team_id"),
                    {"team_id": team.id}
                )
                permission_objs = team_permissions_q.fetchall()

                unique_permissions = {}
                for perm in permission_objs:
                    unique_permissions[perm[1]] = {
                        "permissionsId": perm[0],
                        "permissionsName": perm[1],
                        "description": perm[2],
                        "status": "active" if not perm[3] else "inactive",
                        "category": perm[4],
                    }
                updated_user_name = await session.execute(
                    select(Users.ldap_id).where(Users.id == team.updated_by)
                )

                teams_data.append(
                    {
                        "teamId": f"{team.id}",
                        "teamName": team.team_name,
                        "description": team.description,
                        "status": "active" if not team.is_deleted else "inactive",
                        "teamRoles": team_roles_data,
                        "teamUsers": team_users_data,
                        "teamPermissions": list(unique_permissions.values()),
                        "updatedAt": (
                            team.updated_dt.isoformat() if team.updated_dt else None
                        ),
                        "updatedBy": updated_user_name.scalar(),
                    }
                )

                return {"teams": teams_data}

        return {"message": "user not found"}
    except HTTPException as http_exc:
        raise http_exc
    except Exception as e:
        logger.error(f"Error while retrieving users: {str(e)} \n {stack_trace}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/teams")
async def create_teams(payload: TeamCreateRequest, authorization: str = Header(None)):
    try:
        user_name = await check_authorization(authorization)
        user_id = await get_user_details(user_name)
        if user_name:
            async with Session() as session:
                existing_team = await session.execute(
                    select(Team).where(Team.team_name == payload.name)
                )
                if existing_team.scalars().first():
                    raise HTTPException(
                        status_code=400, detail="Team name already exists"
                    )

                # Create team entry
                new_team = Team(
                    team_name=payload.name,
                    description=payload.description,
                    is_deleted=False if payload.status == "active" else True,
                    is_active = True,
                    updated_by=user_id.id,
                    updated_dt = datetime.now()
                )
                session.add(new_team)
                await session.flush()

                # Assign roles to team
                for role_id in payload.roleIds:
                    session.add(UserTeamRoleMap(team_id=new_team.id, role_id=role_id))

                await session.commit()
                return {
                    "teamId": f"{new_team.id}",
                    "message": "Team created successfully",
                }

    except Exception as e:
        logger.error(f"Error while retrieving users: {str(e)} \n {stack_trace}")
        raise HTTPException(status_code=e.status_code, detail=e.detail)


@router.put("/teams")
async def update_team(payload: TeamUpdateRequest, authorization: str = Header(None)):
    try:
        user_name = await check_authorization(authorization)
        user_id = await get_user_details(user_name)
        if user_name:
            async with Session() as session:

                raw_team_id = int(payload.teamId)

                # 1. Fetch the team
                team_q = await session.execute(
                    select(Team).where(Team.id == raw_team_id)
                )
                team = team_q.scalar_one_or_none()
                if not team:
                    raise HTTPException(status_code=404, detail="Team not found")

                # 2. Check uniqueness of name (excluding current team)
                name_check_q = await session.execute(
                    select(Team).where(
                        Team.team_name == payload.name,
                        Team.is_deleted == False,
                        Team.id != raw_team_id
                    )
                )
                if name_check_q.scalar_one_or_none():
                    raise HTTPException(
                        status_code=400, detail="Team name already exists"
                    )

                # 3. Update fields
                team.team_name = payload.name
                team.description = payload.description
                team.is_deleted = False if payload.status == "active" else True
                team.updated_dt = datetime.now()
                team.updated_by = user_id.id  # Replace with current user identity

                # 4. Remove existing role mappings
                await session.execute(
                    delete(UserTeamRoleMap).where(
                        UserTeamRoleMap.team_id == raw_team_id
                    )
                )

                await session.flush()

                # 5. Re-insert updated role list
                for role_id in payload.roleIds:
                    session.add(UserTeamRoleMap(team_id=raw_team_id, role_id=role_id))

                await session.commit()
                return {
                    "teamId": f"{raw_team_id}",
                    "message": "Team updated successfully",
                }

        return {"message": "user not found"}

    except HTTPException as http_exc:
        raise http_exc
    except Exception as e:
        logger.error(f"Error while retrieving users: {str(e)} \n {stack_trace}")
        raise HTTPException(status_code=500, detail="internal server error")


@router.delete("/teams")
async def delete_teams(payload: TeamDeleteRequest, authorization: str = Header(None)):
    try:
        user_name = await check_authorization(authorization)
        user_id = await get_user_details(user_name)
        if user_name:
            async with Session() as session:
                # Extract raw team IDs (remove T prefix)
                raw_team_ids = []
                for tid in payload.teamIds:
                    try:
                        raw_team_ids.append(int(tid))
                    except ValueError:
                        continue  # Skip invalid IDs

                if not raw_team_ids:
                    raise HTTPException(
                        status_code=400, detail="No valid team IDs provided"
                    )

                # Fetch matching teams
                result = await session.execute(
                    select(Team).where(Team.id.in_(raw_team_ids))
                )
                teams = result.scalars().all()

                # Mark each as deleted
                deleted_ids = []
                for team in teams:
                    if not team.is_deleted:
                        team.is_deleted = True
                        team.is_active = False
                        team.status = 'inactive'
                        team.updated_dt = datetime.now()
                        team.updated_by = user_id.id
                        deleted_ids.append(f"{team.id}")
                        await session.commit()

                

                return {
                    "deletedTeamIds": deleted_ids,
                    "message": "Teams soft-deleted successfully",
                }

            return {"page": page, "page_size": page_size, "total": total, "data": data}

        return {"message": "user not found"}
    except Exception as e:
        logger.error(f"Error while retrieving users: {str(e)} \n {stack_trace}")
    raise HTTPException(status_code=e.status_code, detail=e.detail)
