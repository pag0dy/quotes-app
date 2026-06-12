from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class QuoteIn(BaseModel):
    text: str = Field(..., min_length=1, description="Texto de la cita")
    author: Optional[str] = Field(None, description="Autor de la cita")
    source_title: Optional[str] = Field(None, description="Título del libro, artículo, etc.")
    tags: list[str] = Field(default=[], description="Lista de tags temáticos")


class TagOut(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class QuoteOut(BaseModel):
    id: int
    text: str
    author: Optional[str]
    source_title: Optional[str]
    tags: list[TagOut]
    created_at: datetime

    class Config:
        from_attributes = True
        