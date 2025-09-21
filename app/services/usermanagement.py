from collections import defaultdict
from gc import get_count
from typing import Optional
from fastapi import APIRouter, HTTPException, Header, Query, status, Request
from app.logging.logger import logger
from app.logging.local_logging import stack_trace
from app.repositories.usermanagement import (
    get__role_and_permission,
    get_current_user_role,
    get_permission_distribution_count,
    get_permission_role_mapping,
    get_role_details,
    get_table_count,
)


async def check_role(user_name):
    try:
        result = await get_current_user_role(user_name)
        user_role = result.scalars().all()
    
        return user_role
    except Exception as e:
        logger.error(
            f"Error with retrieving current user role: {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail="Error with retrieving current user role"
        )


async def get_user_roles_permissions(role, team_id):
    try:
        result = await get__role_and_permission(role, team_id)
        user_role = result.fetchall()

        return 3
    except Exception as e:
        logger.error(
            f"Error with retrieving user roles and permission: {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail="Error with retrieving user roles and permission"
        )

async def get_total_count(tableName, userId = 0):
    try:
        result = await get_table_count(tableName, userId)
        user_role = result.scalar()

        return user_role
    except Exception as e:
        logger.error(
            f"Error with retrieving count of get_total_count({tableName}) : {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail=f"Error with retrieving count of get_total_count({tableName})"
        )

async def get_permission_details( skip, page_size, role = "", permissionId = []):
    try:
        result = await get_permission_distribution_count(skip, page_size, role, permissionId)

        return result
    except Exception as e:
        logger.error(
            f"Error with retrieving count of permission: {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail="Error with retrieving count of permission"
        )

async def get_roles(skip, page_size, role = "", userId = 0):
    try:
        result = await get_role_details(skip, page_size, role, userId)

        return result
    except Exception as e:
        logger.error(
            f"Error with retrieving get_roles(): {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail="Error with retrieving get_roles()"
        )
        
async def get_permission_names(role_ids):
    try:
        result = await get_permission_role_mapping(role_ids)

        return result
    except Exception as e:
        logger.error(
            f"Error with get_permission_names(): {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail="Error with get_permission_names()"
        )
           
        
