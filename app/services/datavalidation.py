from collections import defaultdict
from gc import get_count
from typing import Optional
from fastapi import APIRouter, HTTPException, Header, Query, status, Request
from app.logging.logger import logger
from app.logging.local_logging import stack_trace
from app.repositories.datavalidation import add_new_role, get_assigned_data, get_permission, get_role_details, get_user_information



async def check_role(role_id):
    try:
        result = await get_role_details(role_id)

        return result.scalar_one_or_none()
    except Exception as e:
        logger.error(
            f"Error with checking role check_role(): {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail="Error with checking role check_role()"
        )

async def get_all_permission():
    try:
        result = await get_permission()
        all_permission = [
            {
                "id":row.id,
                "permissionName":row.permission_name,
                "category":row.category,
                "description":row.description,
                "status":row.status
            }
            for row in result.fetchall()
        ]
        
        return all_permission
    except Exception as e:
        logger.error(
            f"Error with get_all_permission(): {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail="Error with get_all_permission()"
        )
        
async def get_assigned_permission(role_id):
    try:
        result = await get_assigned_data(role_id)
        assigned_permission = [row[0] for row in result.fetchall() ]
        
        return assigned_permission
    except Exception as e:
        logger.error(
            f"Error with get_assigned_permission(): {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail="Error with get_assigned_permission()"
        )
        
async def get_user_details(user_name):
    try:
        result = await get_user_information(user_name)
        
        
        return result.scalar_one_or_none()
    except Exception as e:
        logger.error(
            f"Error with get_user_details(): {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail="Error with get_user_details()"
        )
        
async def add_role(role_name, description, status, id):
    try:
        result = await add_new_role(role_name, description, status, id)
        
        return result
    except Exception as e:
        logger.error(
            f"Error with add_role(): {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=409, detail=f"role already exists"
        )
    
    