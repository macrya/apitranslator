"""Natural Language to SQL translator schemas."""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from uuid import UUID
from datetime import datetime


class NLToSQLRequest(BaseModel):
    """Request schema for NL-to-SQL translation."""
    query: str = Field(..., description="Natural language query")
    schema_id: UUID = Field(..., description="Database schema ID to use for translation")
    execute: bool = Field(default=False, description="Whether to execute the query")
    limit: Optional[int] = Field(default=100, description="Result limit for executed queries")


class NLToSQLResponse(BaseModel):
    """Response schema for NL-to-SQL translation."""
    query_id: UUID
    natural_language: str
    sql_query: str
    explanation: Optional[str] = None
    executed: bool = False
    results: Optional[List[Dict[str, Any]]] = None
    row_count: Optional[int] = None
    execution_time: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


class QueryHistory(BaseModel):
    """Schema for query history."""
    id: UUID
    natural_language: str
    sql_query: str
    execution_time: Optional[float]
    row_count: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True
