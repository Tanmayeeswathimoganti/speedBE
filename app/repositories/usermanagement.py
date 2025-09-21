from typing import Optional
from fastapi import APIRouter, HTTPException, Header, Query, status, Request
from app.logging.logger import logger
from app.logging.local_logging import stack_trace
from app.queries.usermanagement.permission import get_count_distribution_query, get_count_query, get_permission_distribution_query, get_permission_role_query, get_role_details_query
from app.queries.usermanagement.users import get_user_role, get_user_role_permission
from app.database import Session




async def get_current_user_role(user_name):
    async with Session() as session:
        try:
            stmnt_user_role =  get_user_role(user_name)
            result_stmnt_user_role = await session.execute(stmnt_user_role)
            return result_stmnt_user_role
        except Exception as e:
                logger.error(f"error while fetching current user role: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching current user role : {str(e)}")
    

async def get__role_and_permission(role, team_id):
    async with Session() as session:
        try:
            stmnt_user_role =  get_user_role_permission(role, team_id)
            result_stmnt_user_role = await session.execute(stmnt_user_role)
            return result_stmnt_user_role
        except Exception as e:
                logger.error(f"error while fetching roles and permissions: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching roles and permissions : {str(e)}")
    
async def get_table_count(table_name, userId):
    async with Session() as session:
        try:
            stmnt_table_count =  get_count_query(table_name, userId)
            result_stmnt_table_count = await session.execute(stmnt_table_count)
            return result_stmnt_table_count
        except Exception as e:
                logger.error(f"error while fetching table count for get_table_count({table_name}): {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching table count for get_table_count({table_name}) : {str(e)}")
    
    
async def get_permission_distribution_count( skip,page_size, role, permissionId):
    async with Session() as session:
        try:
            role_counts =  get_count_distribution_query('role')
            team_counts =  get_count_distribution_query('team')
            user_counts =  get_count_distribution_query('user')
            stmnt_table_count =  get_permission_distribution_query(role_counts,team_counts, user_counts, skip,page_size, role, permissionId)
            result_stmnt_table_count = await session.execute(stmnt_table_count)
            return result_stmnt_table_count.mappings().all()
        except Exception as e:
                logger.error(f"error while fetching table count for permissions: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching table count for permissions : {str(e)}")
    
async def get_role_details(skip, page_size, role, userId):
     async with Session() as session:
        try:
            stmnt_table_count =  get_role_details_query(skip,page_size, role, userId)
            result_stmnt_table_count = await session.execute(stmnt_table_count)
            return result_stmnt_table_count.mappings().all()
        except Exception as e:
                logger.error(f"error while fetching table count for permissions: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching table count for permissions : {str(e)}")

async def get_permission_role_mapping(role_ids):
    async with Session() as session:
        try:
            stmnt_table_count =  get_permission_role_query(role_ids)
            result_stmnt_table_count = await session.execute(stmnt_table_count)
            return result_stmnt_table_count.mappings().all()
        except Exception as e:
                logger.error(f"error while fetching table count for permissions: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching table count for permissions : {str(e)}")