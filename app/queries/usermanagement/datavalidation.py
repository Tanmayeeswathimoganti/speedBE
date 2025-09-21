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


def get_user_role_stmnt(role_id):
    try:
            return select(Roles).where(Roles.id == role_id)

    except Exception as e:
        logger.error(
            f"error while query formating for table get_user_role_stmnt(): {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for table get_user_role_stmnt() : {str(e)}",
    )

def get_permission_query():
    try:
            return select(Permissions.id, Permissions.permission_name, Permissions.description, Permissions.category, Permissions.status)

    except Exception as e:
        logger.error(
            f"error while query formating for all permission details: {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for all permission details : {str(e)}",
    )

def get_assigned_permission_query(role_id):
    try:
            return select(RolePermissionMap.permission_id).where(RolePermissionMap.role_id == role_id)

    except Exception as e:
        logger.error(
            f"error while query formating for assigned permission: {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for assigned permission: {str(e)}",
    )    
        
        
def get_user_details_query(user_name):
    try:
            return select(Users).where(Users.ldap_id == user_name)

    except Exception as e:
        logger.error(
            f"error while executing get_user_details_query(): {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while executing get_user_details_query(): {str(e)}",
    )
    
