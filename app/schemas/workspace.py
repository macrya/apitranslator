"""Workspace schemas."""
from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime
from app.models.user import SubscriptionTier


class WorkspaceCreate(BaseModel):
    """Request schema for creating a workspace."""
    name: str
    slug: str


class WorkspaceUpdate(BaseModel):
    """Request schema for updating a workspace."""
    name: Optional[str] = None
    subscription_tier: Optional[SubscriptionTier] = None


class WorkspaceResponse(BaseModel):
    """Response schema for workspace."""
    id: UUID
    name: str
    slug: str
    subscription_tier: SubscriptionTier
    queries_this_month: int
    query_limit: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UsageResponse(BaseModel):
    """Response schema for usage statistics."""
    workspace_id: UUID
    subscription_tier: SubscriptionTier
    queries_this_month: int
    query_limit: int
    remaining_queries: int
    percentage_used: float
