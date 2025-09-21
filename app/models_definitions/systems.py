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


class Systems(Base):
    __tablename__ = "systems"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    system_name = Column(String, nullable=False)
   