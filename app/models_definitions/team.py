from typing import List, Literal, Optional

from pydantic import BaseModel, Field, constr, model_validator
from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String, Text, Float, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import declarative_base



Base = declarative_base()


class Team(Base):
    __tablename__ = 'user_team'

    id = Column(Integer, primary_key=True, index=True,  autoincrement=True)
    team_name = Column(String, nullable=False)
    is_deleted = Column(Boolean, default=False)
    status = Column(String, default='active')
    is_active = Column(Boolean)
    description = Column(Text)
    updated_by = Column(Integer)
    updated_dt = Column(DateTime, server_default=func.now(),nullable=True)
    
class TeamCreateRequest(BaseModel):
    name: str = ""
    description: str =""
    status: Literal["active","inactive"]
    roleIds: List[int] = Field(default_factory=list)
    
class TeamUpdateRequest(BaseModel):
    teamId: int
    name: str = ""
    description: str = ""
    status: Literal["active", "inactive"]
    roleIds: List[int] = Field(default_factory=list)

class TeamDeleteRequest(BaseModel):
    teamIds: List[int]
    is_active: bool = Column(Boolean, default=True)
