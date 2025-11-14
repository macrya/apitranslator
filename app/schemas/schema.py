"""Database schema schemas."""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from uuid import UUID
from datetime import datetime
from app.models.schema import DatabaseType


class DatabaseSchemaCreate(BaseModel):
    """Request schema for creating a database schema."""
    name: str = Field(..., description="Schema name")
    database_type: DatabaseType = Field(default=DatabaseType.POSTGRESQL)
    connection_string: str = Field(..., description="Database connection string")


class DatabaseSchemaUpdate(BaseModel):
    """Request schema for updating a database schema."""
    name: Optional[str] = None
    is_active: Optional[bool] = None


class DatabaseSchemaResponse(BaseModel):
    """Response schema for database schema."""
    id: UUID
    name: str
    database_type: DatabaseType
    workspace_id: UUID
    tables: Optional[List[str]] = None
    api_generated: bool
    api_base_path: Optional[str] = None
    is_active: bool
    last_synced_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class TableSchema(BaseModel):
    """Schema for table metadata."""
    name: str
    columns: List[Dict[str, Any]]
    primary_key: Optional[List[str]] = None
    foreign_keys: Optional[List[Dict[str, Any]]] = None


class SchemaIntrospectionResponse(BaseModel):
    """Response schema for schema introspection."""
    schema_id: UUID
    database_type: DatabaseType
    tables: List[TableSchema]
    synced_at: datetime
