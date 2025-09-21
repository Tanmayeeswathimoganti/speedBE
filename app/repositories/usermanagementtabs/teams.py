from typing import Optional
from fastapi import APIRouter, HTTPException, Header, Query, status, Request
from sqlalchemy import select
from app.logging.logger import logger
from app.logging.local_logging import stack_trace
from app.models_definitions.roles import Roles
from app.queries.usermanagement.datavalidation import get_assigned_permission_query, get_permission_query, get_user_details_query, get_user_role_stmnt
from app.queries.usermanagement.permission import get_count_distribution_query, get_count_query, get_permission_distribution_query, get_permission_role_query, get_role_details_query
from app.queries.usermanagement.teams import get__role_info_by_permission_query, get_system_access_query, get_team_members_query, get_team_roles_query, get_teams_query, get_updater_query
from app.queries.usermanagement.users import get_user_role, get_user_role_permission
from app.database import Session





async def get_all_teams_data(skip,page_size):
    async with Session() as session:
        try:
            stmnt =  get_teams_query(skip,page_size)
            result_stmnt = await session.execute(stmnt)
            return result_stmnt
        except Exception as e:
                logger.error(f"error while fetching table count for get_all_teams_data({skip},{page_size}): {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching table count for get_all_teams_data({skip},{page_size}) : {str(e)}")
    
async def get_all_teams_members(teams):
    async with Session() as session:
        try:
            stmnt =  get_team_members_query(teams)
            result_stmnt = await session.execute(stmnt)
            return result_stmnt
        except Exception as e:
                logger.error(f"error while fetching table count for get_all_teams_members({teams}): {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching table count for get_all_teams_members({teams}) : {str(e)}")
    
async def get_team_roles_data(teams):
    async with Session() as session:
        try:
            stmnt =  get_team_roles_query(teams)
            result_stmnt = await session.execute(stmnt)
            return result_stmnt
        except Exception as e:
                logger.error(f"error while fetching table count for get_team_roles_data({teams}): {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching table count for get_team_roles_data({teams}) : {str(e)}")
    

async def get_role_info_by_permission_data(teams):
    async with Session() as session:
        try:
            stmnt =  get__role_info_by_permission_query(teams)
            result_stmnt = await session.execute(stmnt)
            return result_stmnt
        except Exception as e:
                logger.error(f"error while fetching table count for get_role_info_by_permission_data({teams}): {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching table count for get_role_info_by_permission_data({teams}) : {str(e)}")
    
    
async def get_system_access_data(teams):
    async with Session() as session:
        try:
            stmnt =  get_system_access_query(teams)
            result_stmnt = await session.execute(stmnt)
            return result_stmnt
        except Exception as e:
                logger.error(f"error while fetching table count for get_system_access_data({teams}): {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching table count for get_system_access_data({teams}) : {str(e)}")
    
    
async def get_updater_data(updater_id):
    async with Session() as session:
        try:
            stmnt =  get_updater_query(updater_id)
            result_stmnt = await session.execute(stmnt)
            return result_stmnt
        except Exception as e:
                logger.error(f"error while fetching table count for get_updater_data({updater_id}): {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=400, detail=f"error while fetching table count for get_updater_data({updater_id}) : {str(e)}")
    