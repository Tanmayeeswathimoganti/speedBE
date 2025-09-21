from typing import List, Optional

from pydantic import BaseModel, Field, model_validator
from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String, Text, Float, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

class UserTeamRoleMap(Base):
    __tablename__ = 'user_team_role_map'
    
    id = Column(Integer, primary_key=True, index=True,  autoincrement=True)
    role_id = Column(Integer, nullable=False)
    team_id = Column(Integer, nullable=False)
    
    
