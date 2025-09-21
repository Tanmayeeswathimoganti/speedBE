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

from app.models_definitions.roles import Roles

Base = declarative_base()


class Permissions(Base):
    __tablename__ = "user_permissions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    permission_name = Column(String)
    updated_dt = Column(DateTime, server_default=func.now())
    category = Column(String)
    status = Column(String)
    description = Column(Text)
    is_deleted = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    risk_level = Column(Boolean, default=True)

   
