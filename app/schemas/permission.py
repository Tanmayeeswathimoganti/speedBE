from pydantic import BaseModel
from typing import List, Optional

class PermissionDetail(BaseModel):
    id:int
    name: str
    description: Optional[str]
    category: Optional[str]
    role_count: int
    team_count: int
    user_count: int
    
    class Config:
        orm_mode = True

class PaginatedPermissions(BaseModel):
    total: int
    page: int
    limit: int
    data: List[PermissionDetail]