from typing import Optional
from fastapi import APIRouter, HTTPException, Header, Query, status, Request
from app.logging.logger import logger
from app.logging.local_logging import stack_trace
from app.queries.usermanagement.datavalidation import get_assigned_permission_query, get_permission_query, get_user_role_stmnt
from app.queries.usermanagement.permission import get_count_distribution_query, get_count_query, get_permission_distribution_query, get_permission_role_query, get_role_details_query
from app.queries.usermanagement.updateusermanagement import get_role_delete_stmnt, get_role_insert_stmnt, get_role_soft_delete_stmnt, get_role_update_stmnt
from app.queries.usermanagement.users import get_user_role, get_user_role_permission
from app.database import Session




async def update_role_details(role_name, description, status,  role_id):
    async with Session() as session:
        try:
            stmnt_user_role =  get_role_update_stmnt(role_name, description, status, role_id)
            result_stmnt_user_role = await session.execute(stmnt_user_role)
            await session.commit()
            return result_stmnt_user_role
        except Exception as e:
                logger.error(f"error while fetching current user role: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching current user role : {str(e)}")
    


async def delete_role_details(role_id):
    async with Session() as session:
        try:
            stmnt_user_role =  get_role_delete_stmnt(role_id)
            result_stmnt_user_role = await session.execute(stmnt_user_role)
            await session.commit()
            return result_stmnt_user_role
        except Exception as e:
                logger.error(f"error while fetching current user role: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching current user role : {str(e)}")

async def insert_role_details(insert_data):
    async with Session() as session:
        try:
            stmnt_user_role =  get_role_insert_stmnt(insert_data)
            result_stmnt_user_role = await session.execute(stmnt_user_role)
            await session.commit()
            return result_stmnt_user_role
        except Exception as e:
                logger.error(f"error while fetching current user role: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching current user role : {str(e)}")
    
async def mark_role_deleted(role_id):
    async with Session() as session:
        try:
            stmnt_user_role =  get_role_soft_delete_stmnt(role_id)
            result_stmnt_user_role = await session.execute(stmnt_user_role)
            await session.commit()
            return result_stmnt_user_role
        except Exception as e:
                logger.error(f"error while fetching current user role: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching current user role : {str(e)}")
    
        
    