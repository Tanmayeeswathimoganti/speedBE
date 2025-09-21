import traceback
from fastapi import HTTPException
from app.logging.logger import logger
from sqlalchemy import func, join, select


from app.models_definitions.permission import Permissions
from app.models_definitions.rolePermissionMap import RolePermissionMap
from app.models_definitions.roles import Roles
from app.models_definitions.systems import Systems
from app.models_definitions.team import Team
from app.models_definitions.teamrolemap import TeamRoleMap
from app.models_definitions.userRoleMap import UserRoleMap
from app.models_definitions.users import Users
from app.models_definitions.userteamRoleMap import UserTeamRoleMap


stack_trace = traceback.format_exc()


def get_teams_query(skip, page_size):
    try:
        return (
            select(Team)
            .distinct()
            .order_by(Team.updated_dt.desc())
            .offset(skip)
            .limit(page_size)
        )

    except Exception as e:
        logger.error(
            f"error while query formating for table count for  get_teams_query({skip},{page_size}): {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for table count for  get_teams_query({skip},{page_size}) : {str(e)}",
    )


def get_team_members_query(teams):
    try:
        return (
            select(TeamRoleMap.team_id, func.count().label("count"))
            .where(TeamRoleMap.team_id.in_(teams), TeamRoleMap.is_deleted == False)
            .group_by(TeamRoleMap.team_id)
        )

    except Exception as e:
        logger.error(
            f"error while query formating for table count for get_team_members_query({teams}):: {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for table count for get_team_members_query({teams}): : {str(e)}",
    )


def get_team_roles_query(teams):
    try:
        return (
            select(UserTeamRoleMap.team_id, Roles.id, Roles.role_name, Roles.description)
            .join(Roles, Roles.id == UserTeamRoleMap.role_id)
            .where(UserTeamRoleMap.team_id.in_(teams))
        )

    except Exception as e:
        logger.error(
            f"error while query formating for table count for  get_team_roles_query({teams}): {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for table count for  get_team_roles_query({teams}): {str(e)}",
    )
    
def get__role_info_by_permission_query(teams):
    try:
        return (
        select(UserRoleMap.role_id, Permissions.permission_name)
        .join(Permissions, Permissions.id == UserRoleMap.permission_id)
        .where(UserRoleMap.role_id.in_(teams))
    )

    except Exception as e:
        logger.error(
            f"error while query formating for table count for  get_team_roles_query({teams}): {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for table count for  get_team_roles_query({teams}): {str(e)}",
    )

def get_system_access_query(teams):
    try:
        return (
        select(
            Teamsystemmap.team_id,
            Systems.system_name.label("system_name"),
            SystemDataType.system_type.label("system_data_type")
        )
        .join(Systems, Teamsystemmap.system_name == Systems.id)
        .join(SystemDataType, Teamsystemmap.system_type == SystemDataType.id)
        .where(Teamsystemmap.team_id.in_(teams))
    )

    except Exception as e:
        logger.error(
            f"error while query formating for table count for  get_system_access_query({teams}): {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for table count for  get_system_access_query({teams}): {str(e)}",
    )
    
    
def get_updater_query(updater_id):
    try:
        return select(Users.id, Users.ldap_id).where(Users.id.in_(updater_id))

    except Exception as e:
        logger.error(
            f"error while query formating for table count for get_updater_query({updater_id}): {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for table count for get_updater_query({updater_id}): {str(e)}",
    )