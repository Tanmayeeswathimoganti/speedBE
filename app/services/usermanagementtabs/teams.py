from collections import defaultdict
from gc import get_count
from typing import Optional
from fastapi import APIRouter, HTTPException, Header, Query, status, Request
from app.logging.logger import logger
from app.logging.local_logging import stack_trace
from app.repositories.datavalidation import add_new_role, get_assigned_data, get_permission, get_role_details, get_user_information
from app.repositories.usermanagementtabs.teams import get_all_teams_data, get_all_teams_members, get_role_info_by_permission_data, get_system_access_data, get_team_roles_data, get_updater_data



async def get_all_teams_info(skip,page_size):
    try:
        result = await get_all_teams_data(skip,page_size)
        teams = result.scalars().all()

        return teams
    except Exception as e:
        logger.error(
            f"Error with retrieving count of get_all_teams_info({skip},{page_size})) : {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail=f"Error with retrieving count of get_all_teams_info({skip},{page_size}))"
        )
        

async def get_team_members_count(teams):
    try:
        result = await get_all_teams_members(teams)
        team_members_count = dict(result.fetchall())

        return team_members_count
    except Exception as e:
        logger.error(
            f"Error with retrieving count of get_team_members_count({teams}) : {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail=f"Error with retrieving count of get_team_members_count({teams})"
        )
        
async def get_team_roles(teams):
    try:
        result = await get_team_roles_data(teams)
        team_roles = result.fetchall()

        return team_roles
    except Exception as e:
        logger.error(
            f"Error with retrieving count of get_team_roles({teams}) : {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail=f"Error with retrieving count of get_team_roles({teams})"
        )
        
        
async def get_role_info_by_permission(teams):
    try:
        result = await get_role_info_by_permission_data(teams)
        perm_map = defaultdict(list)
        for role_id, permission_name in result.fetchall():
            perm_map[role_id].append(permission_name)

        return perm_map
    except Exception as e:
        logger.error(
            f"Error with retrieving count of get_role_info_by_permission({teams}) : {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail=f"Error with retrieving count of get_role_info_by_permission({teams})"
        )
        
async def get_system_access_info(teams):
    try:
        result = await get_system_access_data(teams)
        system_map = defaultdict(list)
        for team_id, system_name, system_data_type in result.fetchall():
            system_map[team_id].append({
            "system_name": system_name,
            "system_data_type": system_data_type
            })

        
        return system_map
    except Exception as e:
        logger.error(
            f"Error with retrieving count of get_system_access_info({teams}) : {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail=f"Error with retrieving count of get_system_access_info({teams})"
        )
        
        
async def get_updater_map(updater_id):
    try:
        result = await get_updater_data(updater_id)
        updater_map = dict(result.fetchall())
       
        return updater_map
    except Exception as e:
        logger.error(
            f"Error with retrieving count of get_updater_map({updater_id}): {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=403, detail=f"Error with retrieving count of get_updater_map({updater_id})"
        )
        

        