from typing import Optional
from fastapi import APIRouter, HTTPException, Header, Query, status, Request
from sqlalchemy import select
from app.logging.logger import logger
from app.logging.local_logging import stack_trace
from app.models_definitions.roles import Roles
from app.queries.usermanagement.datavalidation import get_assigned_permission_query, get_permission_query, get_user_details_query, get_user_role_stmnt
from app.queries.usermanagement.permission import get_count_distribution_query, get_count_query, get_permission_distribution_query, get_permission_role_query, get_role_details_query
from app.queries.usermanagement.users import get_user_role, get_user_role_permission
from app.database import Session




async def get_role_details(role_id):
    async with Session() as session:
        try:
            stmnt_user_role =  get_user_role_stmnt(role_id)
            result_stmnt_user_role = await session.execute(stmnt_user_role)
            return result_stmnt_user_role
        except Exception as e:
                logger.error(f"error while fetching current user role: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching current user role : {str(e)}")
    



async def get_permission():
    async with Session() as session:
        try:
            stmnt =  get_permission_query()
            result_stmnt = await session.execute(stmnt)
            return result_stmnt
        except Exception as e:
                logger.error(f"error while fetching current user role: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching current user role : {str(e)}")
    
async def get_assigned_data(role_id):
    async with Session() as session:
        try:
            stmnt =  get_assigned_permission_query(role_id)
            result_stmnt = await session.execute(stmnt)
            return result_stmnt
        except Exception as e:
                logger.error(f"error while fetching current user role: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching current user role : {str(e)}")
    
async def get_user_information(user_name):
    async with Session() as session:
        try:
            stmnt =  get_user_details_query(user_name)
            result_stmnt = await session.execute(stmnt)
            return result_stmnt
        except Exception as e:
                logger.error(f"error while fetching current user role: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching current user role : {str(e)}")
    
async def add_new_role(role_name, description, status, id):
    async with Session() as session:
        try:
            new_role = Roles(role_name =role_name, description = description, status = status, updated_by = id, is_deleted = False)
            session.add(new_role)
            session.flush()
            
            result = await session.execute(select(Roles).filter(Roles.role_name == role_name))
            await session.commit()
            role = result.scalars().first()
            return role.id
        except Exception as e:
                logger.error(f"error while fetching current user role: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching current user role : {str(e)}")
    