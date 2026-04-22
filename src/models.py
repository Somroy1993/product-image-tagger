"""Pydantic models for request/response validation."""
from pydantic import BaseModel
from typing import Optional

class ExtractionRequest(BaseModel):
    """Request model for product attribute extraction."""
    domain: str = "Generic"

class ProductAttributes(BaseModel):
    """Product attribute response."""
    category: str
    subcategory: str
    primary_color: str
    secondary_colors: str
    pattern: Optional[str] = ""
    texture: Optional[str] = ""
    material: str
    style_tags: str
    description: str
    seo_keywords: str
    filename: str
    domain: str
