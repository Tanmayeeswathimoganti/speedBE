import traceback
from fastapi import HTTPException
from app.logging.logger import logger
from sqlalchemy import select


from app.models_definitions.permission import Permissions
from app.models_definitions.rolePermissionMap import RolePermissionMap
from app.models_definitions.roles import Roles
from app.models_definitions.team import Team
from app.models_definitions.teamrolemap import TeamRoleMap
from app.models_definitions.userRoleMap import UserRoleMap
from app.models_definitions.users import Users


stack_trace = traceback.format_exc()


def get_user_role(
    user_name: str = None,
):
    try:
        return (
            select(Roles.role_name)
            .join(TeamRoleMap,( TeamRoleMap.role_id == Roles.id) & (TeamRoleMap.is_deleted == False) )
            .join(Users, Users.id == TeamRoleMap.user_id)
            .where(Users.ldap_id == user_name)
        )

    except Exception as e:
        logger.error(f"error while query formating for kpi: {str(e)}\n{stack_trace}")
    raise HTTPException(
        status_code=500, detail=f"error while query formating for kpi : {str(e)}"
    )


def get_user_role_permission(role: str = None, team_id: str = None):
    try:
        base_stmnt = (
            select(
                Users.name,
                Roles.name.label("role_name"),
                Permissions.name.label("permission"),
                Permissions.type.label("type"),
                Permissions.action.label("action"),
                Team.name.label("team"))
            .join(UserRoleMap, UserRoleMap.user_id == Users.id)
            .join(Roles, Roles.id == UserRoleMap.role_id)
            .join(RolePermissionMap, RolePermissionMap.id == Roles.id)
            .join(Permissions, Permissions.id == RolePermissionMap.permission_id)
            .join(Team, Team.id == Users.team_id)
            .where(Team.is_deleted == False)
        )
        
        if role != "admin":
            base_stmnt = base_stmnt.where(Users.team_id == team_id)
            
        return base_stmnt

    except Exception as e:
        logger.error(f"error while query formating for kpi: {str(e)}\n{stack_trace}")
    raise HTTPException(
        status_code=500, detail=f"error while query formating for kpi : {str(e)}"
    )
