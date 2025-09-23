import traceback
from fastapi import HTTPException
from app.logging.logger import logger
from sqlalchemy import func, join, select


from app.models_definitions.permission import Permissions
from app.models_definitions.rolePermissionMap import RolePermissionMap
from app.models_definitions.roles import Roles
from app.models_definitions.team import Team
from app.models_definitions.teamrolemap import TeamRoleMap
from app.models_definitions.userRoleMap import UserRoleMap
from app.models_definitions.users import Users
from app.models_definitions.userteamRoleMap import UserTeamRoleMap


stack_trace = traceback.format_exc()


def get_count_query(table_name: str = None, userId: int = 0):
    try:
        if table_name == "permission":
            from app.models_definitions.users import Users
            from sqlalchemy import text
            return text("SELECT COUNT(*) FROM user_permissions")
        if table_name == "roleMaintainer":
            return (
                select(func.count(func.distinct(TeamRoleMap.role_id)))
                .select_from(TeamRoleMap)
                .join(Team, TeamRoleMap.team_id == Team.id)
                .where(TeamRoleMap.user_id == userId)
            )
        if table_name == "role":
            return (
                select(func.count()).select_from(Roles)
            )
        if table_name == "teams":
            return (
                select(func.count()).select_from(Team)
            )
        if table_name == "teamsMaintainer":
            return (
                (select(func.count(func.distinct(TeamRoleMap.team_id))))
                .select_from(TeamRoleMap)
                .join(Team, TeamRoleMap.team_id == Team.id)
                .where(TeamRoleMap.user_id == userId)
            )
        if table_name == "users":
            return select(func.count()).select_from(Permissions)

    except Exception as e:
        logger.error(
            f"error while query formating for table count for {table_name}: {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for table count for {table_name} : {str(e)}",
    )


def get_count_distribution_query(
    table_name: str = None,
):
    try:
        if table_name == "role":
            return (
                select(
                    RolePermissionMap.permission_id,
                    func.count(func.distinct(RolePermissionMap.role_id)).label(
                        "role_count"
                    ),
                )
                .group_by(RolePermissionMap.permission_id)
                .subquery()
            )

        if table_name == "team":
            return (
                select(
                    RolePermissionMap.permission_id,
                    func.count(UserTeamRoleMap.team_id.distinct()).label(
                        "team_count"
                    ),
                )
                .join(Roles, Roles.id == RolePermissionMap.role_id)
                .join(UserTeamRoleMap, Roles.id == UserTeamRoleMap.role_id)
                .group_by(RolePermissionMap.permission_id)
                .subquery()
            )

        if table_name == "user":
            return (
                select(
                    RolePermissionMap.permission_id,
                    func.count(TeamRoleMap.user_id.distinct()).label("user_count"),
                )
                .join(Roles, Roles.id == RolePermissionMap.role_id)
                .join(TeamRoleMap,( Roles.id == TeamRoleMap.role_id) & (TeamRoleMap.is_deleted == False))
                .group_by(RolePermissionMap.permission_id)
                .subquery()
            )

    except Exception as e:
        logger.error(
            f"error while query formating for table count for {table_name}: {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for table count for {table_name} : {str(e)}",
    )


def get_permission_distribution_query(
    role_counts, team_counts, user_counts, skip, page_size, role, permissionId
):

    try:
        from sqlalchemy import text
        return text(
            "SELECT id as permissionId, permission_name as permissionName, description, "
            "risk_level as riskLevel, category, status, updated_dt as updatedAt, "
            "updated_dt as createdAt, 0 as totalAssignedRoles, 0 as totalAssignedTeams, "
            "0 as totalAssignedUsers FROM user_permissions "
            "ORDER BY updated_dt DESC LIMIT :page_size OFFSET :skip"
        ).bindparam(skip=skip, page_size=page_size)

    except Exception as e:
        logger.error(
            f"error while query formating for table count for Permissions get_permission_distribution_query(): {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for table count for Permissions get_permission_distribution_query(): {str(e)}",
    )


def get_role_details_query(skip, page_size, role, userId):
    try:
        if role == "maintainer":
            return (
                select(Roles)
                .join(TeamRoleMap, Roles.id == TeamRoleMap.role_id)
                .join(Team, TeamRoleMap.team_id == Team.id)
                .where(
                    TeamRoleMap.user_id == userId,
                    TeamRoleMap.is_deleted == False
                )
                .order_by(Roles.updated_dt.desc())
                .offset(skip)
                .limit(page_size)
            )
        else:
            return (
                select(Roles)
                .order_by(Roles.updated_dt.desc())
                .offset(skip)
                .limit(page_size)
            )
    except Exception as e:
        logger.error(
            f"error while query formating for table count for Permissions get_role_details_query(): {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for table count for Permissions get_role_details_query(): {str(e)}",
    )


def get_permission_role_query(role_ids):
    try:
        join_stmnt = join(
            RolePermissionMap,
            Permissions,
            RolePermissionMap.permission_id == Permissions.id,
        )
        return (
            select(RolePermissionMap.role_id, Permissions.permission_name)
            .select_from(join_stmnt)
            .where(RolePermissionMap.role_id.in_(role_ids))
        )
    except Exception as e:
        logger.error(
            f"error while query formating for table count for Permissions get_permission_distribution_query(): {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for table count for Permissions get_permission_distribution_query(): {str(e)}",
    )
