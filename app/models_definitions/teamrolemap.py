from typing import List, Optional

from pydantic import BaseModel, Field, model_validator
from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String, Text, Float, func
from sqlalchemy.dialects.mssql import TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

class TeamRoleMap(Base):
    __tablename__ = 'team_role_map'
    
    id = Column(Integer, primary_key=True, index=True,  autoincrement=True)
    role_id = Column(Integer, nullable=False)
    team_id = Column(Integer, nullable=False)
    user_id = Column(Integer, nullable=False)
    updated_by = Column(Integer, nullable=False)
    updated_dt = Column(TIMESTAMP, server_default=func.now())
    joined_dt = Column(TIMESTAMP, server_default=func.now())
    is_deleted = Column(Boolean,  default= False)
    
