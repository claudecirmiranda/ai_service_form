from pydantic import BaseModel

class CategoryCreate(BaseModel):
    name: str
    description: str | None = None
    sla_hours: int = 24
    approval_levels: int = 1

class CategoryOut(BaseModel):
    id: str
    name: str
    description: str | None
    sla_hours: int
    approval_levels: int
