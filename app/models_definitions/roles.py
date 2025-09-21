from typing import List, Optional

from pydantic import BaseModel, Field, model_validator
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    Float,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

from app.models_definitions.users import Users


Base = declarative_base()


class Roles(Base):
    __tablename__ = "user_roles"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    role_name = Column(String, nullable=False)
    description = Column(Text)
    is_deleted = Column(Boolean,  default= False)
    status = Column(String)
    is_active = Column(Boolean, default=True)
    updated_dt = Column(DateTime, server_default=func.now(), nullable=True)
    updated_by = Column(
        Integer,
        ForeignKey(Users.id, ondelete="SET NULL", onupdate="CASCADE"),
        nullable=True,
    )
    
class RoleDeleteRequest(BaseModel):
    roleIds: List[int]
    

