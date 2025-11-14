"""API generator schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from uuid import UUID


class APIGenerationRequest(BaseModel):
    """Request schema for API generation."""
    schema_id: UUID = Field(..., description="Database schema ID")
    tables: Optional[List[str]] = Field(default=None, description="Specific tables to generate APIs for (None = all)")
    base_path: Optional[str] = Field(default=None, description="Custom base path for APIs")


class APIGenerationResponse(BaseModel):
    """Response schema for API generation."""
    schema_id: UUID
    api_base_path: str
    generated_endpoints: List[str]
    tables: List[str]
    message: str


class DynamicEndpointInfo(BaseModel):
    """Information about a dynamically generated endpoint."""
    table_name: str
    endpoints: List[Dict[str, str]]
    example_requests: Dict[str, Any]
