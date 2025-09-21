from typing import List, Optional

from pydantic import BaseModel, Field, model_validator
from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String, Text, Float, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from app.models_definitions.users import Users
from app.models_definitions.permission import Permissions
from app.models_definitions.roles import Roles

Base = declarative_base()

class RolePermissionMap(Base):
    __tablename__ = 'user_role_permission_map'
    
    id = Column(Integer, primary_key=True, index=True,  autoincrement=True)
    role_id = Column(Integer,ForeignKey(Roles.id), nullable=False)
    permission_id = Column(Integer,ForeignKey(Permissions.id), nullable=False)
    updated_by = Column(Integer, ForeignKey(Users.id, ondelete="SET NULL", onupdate="CASCADE"))
    updated_dt = Column(DateTime, server_default=func.now(), nullable=True)
    
class RoleUpdateRequest(BaseModel):
    roleId: int
    name:str
    status: str 
    description:str
    permissionsAssigned: List[int]
    
class RoleCreateRequest(BaseModel):
    name:str
    status: str 
    description:str
    permissionsAssigned: List[int]
    