from typing import List, Optional, Literal

from pydantic import BaseModel, Field, model_validator, EmailStr
from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String, Text, Float, func, TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import declarative_base
from ..models_definitions.team import Team
from sqlalchemy.orm import relationship


Base = declarative_base()


class Users(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    ldap_id = Column(String, nullable=False)
    is_test_user = Column(Boolean,default=False)
    is_active = Column(Boolean,default=True)
    last_login = Column(DateTime, server_default=func.now(),nullable=True)
    filters = Column(JSONB)
    first_name = Column(String)
    last_name = Column(String)
    email = Column(String, unique=True)
    description = Column(Text)
    created_dt = Column(TIMESTAMP, server_default=func.now())
    updated_dt = Column(TIMESTAMP, server_default=func.now())
    updated_by = Column(Integer, nullable=False)
    is_online = Column(Boolean, default=False)
    acc_type = Column(String(30))
    password = Column(Text)
    phone = Column(String(50))
    employee_id = Column(String(50))

class TeamRole(BaseModel):
    teamId: int
    roleIds: List[int]
    
class CreateUserRequest(BaseModel):
    firstName: Optional[str] = Field(None, description="First name of the user")
    lastName: Optional[str] = Field(None, description="Last name of the user")
    userAlias: str = Field(..., description="Unique alias (ldap_id) for the user")
    email: Optional[EmailStr] = Field(None, description="Verizon email address of the user")
    password: Optional[str] = Field(None, description="Password for the user")
    phoneNumber: Optional[str] = Field(None, description="Phone number of the user")
    employeeId: Optional[str] = Field(None, description="Employee ID of the user")
    description: Optional[str] = Field(None, description="Description about the user")
    status: Optional[Literal["active", "inactive"]] = Field(None, description="User status")
    teamRoleMapping: Optional[List[TeamRole]] = Field(
        None,
        description="List of team IDs and role IDs to assign"
    )


class UpdateUserRequest(BaseModel):
    id: int = Field(..., description="User ID to be updated")
    firstName: Optional[str] = Field(None, description="First name of the user")
    lastName: Optional[str] = Field(None, description="Last name of the user")
    userAlias: Optional[str] = Field(None, description="Unique alias (ldap_id) for the user")
    email: Optional[EmailStr] = Field(None, description="Verizon email address of the user")
    password: Optional[str] = Field(None, description="Password for the user")
    phoneNumber: Optional[str] = Field(None, description="Phone number of the user")
    employeeId: Optional[str] = Field(None, description="Employee ID of the user")
    description: Optional[str] = Field(None, description="Description about the user")
    status: Optional[Literal["active", "inactive"]] = Field(None, description="User status")
    teamRoleMapping: Optional[List[TeamRole]] = Field(
        None,
        description="List of team IDs and role IDs to assign"
    )



class DeleteUsersRequest(BaseModel):
    userIds: List[int] = Field(..., description="List of user IDs to delete")

