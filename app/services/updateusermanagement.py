from collections import defaultdict
from gc import get_count
from typing import Optional
from fastapi import APIRouter, HTTPException, Header, Query, status, Request
from app.logging.logger import logger
from app.logging.local_logging import stack_trace
from app.repositories.datavalidation import get_assigned_data, get_permission, get_role_details
from app.repositories.updateusermanagement import delete_role_details, insert_role_details, mark_role_deleted, update_role_details




async def update_role(role_name, description,status, role_id):
    try:
        result = await update_role_details(role_name, description,status, role_id)

        return result
    except Exception as e:
        logger.error(
            f"Error with retrieving update_role(): {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail="Error with retrieving update_role()"
        )
        

async def delete_old_role_mapping(role_id):
    try:
        result = await delete_role_details(role_id)

        return result
    except Exception as e:
        logger.error(
            f"Error with delete_old_role_mapping(): {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail="Error with delete_old_role_mapping()"
        )
        
async def insert_roles_data(insert_data)    :
    try:
        result = await insert_role_details(insert_data)

        return result
    except Exception as e:
        logger.error(
            f"Error with retrieving insert_roles_data(): {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail="Error with retrieving insert_roles_data()"
        )
        
        
async def delete_role(role_id):
    try:
        result = await mark_role_deleted(role_id)

        return result
    except Exception as e:
        logger.error(
            f"Error with retrieving insert_roles_data(): {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail="Error with retrieving insert_roles_data()"
        )        
        