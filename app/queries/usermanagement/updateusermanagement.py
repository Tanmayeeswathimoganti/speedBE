import traceback
from datetime import datetime, timezone
from fastapi import HTTPException
from app.logging.logger import logger
from sqlalchemy import delete, func, insert, join, select, update


from app.models_definitions.permission import Permissions
from app.models_definitions.rolePermissionMap import RolePermissionMap
from app.models_definitions.roles import Roles
from app.models_definitions.team import Team
from app.models_definitions.teamrolemap import TeamRoleMap
from app.models_definitions.userRoleMap import UserRoleMap
from app.models_definitions.users import Users
from app.models_definitions.userteamRoleMap import UserTeamRoleMap


stack_trace = traceback.format_exc()


def get_role_update_stmnt(role_name, description, status, role_id):
    try:
            return update(Roles).where(Roles.id == role_id).values(role_name = role_name, description = description,status = status, is_deleted= False,updated_dt = datetime.now(timezone.utc).replace(tzinfo=None))

    except Exception as e:
        logger.error(
            f"error while query formating for get_role_update_stmnt(): {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for get_role_update_stmnt() : {str(e)}",
    )
    
    
def get_role_delete_stmnt(role_id):
    try:
            return delete(RolePermissionMap).where(RolePermissionMap.role_id == role_id)

    except Exception as e:
        logger.error(
            f"error while query formating for get_role_delete_stmnt(): {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for get_role_delete_stmnt() : {str(e)}",
    )

def get_role_insert_stmnt(insert_data):
    try:
            return (insert(RolePermissionMap).values(insert_data))

    except Exception as e:
        logger.error(
            f"error while query formating for get_role_delete_stmnt(): {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for get_role_delete_stmnt() : {str(e)}",
    )    
    
def get_role_soft_delete_stmnt(role_id):
    try:
            return update(Roles).where(Roles.id.in_(role_id)).values(is_deleted = True, is_active = False)

    except Exception as e:
        logger.error(
            f"error while query formating for get_role_delete_stmnt(): {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for for get_role_delete_stmnt() : {str(e)}",
    )  