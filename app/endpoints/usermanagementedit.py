from collections import defaultdict
from typing import Optional
from fastapi import APIRouter, Body, HTTPException, Header, Query, status, Request
from sqlalchemy import select
from app.database import Session
from app.logging.logger import logger
from app.logging.local_logging import stack_trace

from app.dependencies import check_authorization
from app.models_definitions.rolePermissionMap import RoleCreateRequest, RoleUpdateRequest
from app.models_definitions.roles import RoleDeleteRequest, Roles
from app.models_definitions.users import Users
from app.schemas.permission import PaginatedPermissions
from app.services.datavalidation import add_role, check_role, get_all_permission, get_assigned_permission, get_user_details
from app.services.updateusermanagement import delete_old_role_mapping, delete_role, insert_roles_data, update_role




router = APIRouter()


@router.get("/roles/{id}")
async def get_role_details(
        id: int,
        authorization: str = Header(None)
):
    try:
        user_name = await check_authorization(authorization)
        if user_name:
            role = await check_role(id)
            
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")
        
        permission = await get_all_permission()  
        assigned_permission = await get_assigned_permission(id)
        filtered_permissions = [
            perm for perm in permission if perm["id"] in assigned_permission
        ]
        async with Session() as session:
            updater_stmt = select(Users.id, Users.ldap_id).where(Users.id == role.updated_by)
            updater_res = await session.execute(updater_stmt)
            updater_name = updater_res.first()               
        return {"data": {
            "roles" : [{
         "roleId":id,
         "roleName": role.role_name,
         "description": role.description,
         "status": role.status,
         "updatedAt": role.updated_dt,
         "updatedBy": updater_name.ldap_id,
         "rolePermissionsAssied": assigned_permission,
         "rolePermissions": filtered_permissions
        }]
        }}
    
    
    
    except Exception as e:
        logger.error(f"Error while retrieving users: {str(e)} \n {stack_trace}")
        raise HTTPException(status_code=e.status_code, detail=e.detail)
    
@router.put("/roles")
async def update_role_permissions(
        payload: RoleUpdateRequest,
        authorization: str = Header(None)
):
    try:
        user_name = await check_authorization(authorization)
        user_id = await get_user_details(user_name)
        if user_name:
            role = await check_role(payload.roleId)
            
        if not role:
            raise HTTPException(status_code=404, detail="Role not found")
        
        
        async with Session() as session:
                role_q = await session.execute(
                        select(Roles).where(Roles.id == payload.roleId)
                    )
                roles = role_q.scalar_one_or_none()
                roles.roles_name = payload.name
                roles.description = payload.description
                roles.status = payload.status
                roles.updated_by = user_id.id
                await session.commit()
        await delete_old_role_mapping(payload.roleId)
        
        insert_data = [
            {
                "role_id":payload.roleId,
                "permission_id": pid
            }
            for pid in payload.permissionsAssigned
        ]
        
        await insert_roles_data(insert_data)
            
        return {"data": payload,"roleId": payload.roleId}
    except Exception as e:
        logger.error(f"Error while retrieving users: {str(e)} \n {stack_trace}")
        raise HTTPException(status_code=e.status_code, detail=e.detail)
    
@router.post("/roles")
async def create_role_permissions(
        payload: RoleCreateRequest,
        authorization: str = Header(None)
):
    try:
        user_name = await check_authorization(authorization)
            
        if not user_name:
            raise HTTPException(status_code=404, detail="User Not found")
        
        user_id = await get_user_details(user_name)
        
        
        
        new_role_id = await add_role(payload.name, payload.description,payload.status, user_id.id)
        
        if payload.permissionsAssigned:
            inserts_data = [
                {
                    "role_id":new_role_id,
                    "permission_id": pid
                }
                for pid in payload.permissionsAssigned
            ]
            await insert_roles_data(inserts_data)    
        
        return {
            "message":"Role created",
            "role_id":new_role_id,
            "details":payload
        }
    except Exception as e:
        logger.error(f"Error while retrieving users: {str(e)} \n {stack_trace}")
        raise HTTPException(status_code=e.status_code, detail=e.detail)
    
       
@router.delete("/roles")
async def update_role_permissions(
        roleIds: RoleDeleteRequest,
        authorization: str = Header(None)
):
    try:
        user_name = await check_authorization(authorization)
        if user_name:
            await delete_role(roleIds.roleIds)
        
           
        return {'message':'success'}
    except Exception as e:
        logger.error(f"Error while retrieving users: {str(e)} \n {stack_trace}")
        raise HTTPException(status_code=e.status_code, detail=e.detail)
  