"""Workspace management API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, extract
from typing import List
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User, SubscriptionTier
from app.models.workspace import Workspace
from app.models.usage import UsageLog
from app.schemas.workspace import WorkspaceResponse, WorkspaceUpdate, UsageResponse

router = APIRouter(prefix="/workspaces", tags=["Workspaces"])


@router.get("/", response_model=List[WorkspaceResponse])
async def list_workspaces(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all workspaces for the current user."""
    result = await db.execute(
        select(Workspace).where(Workspace.owner_id == current_user.id)
    )
    workspaces = result.scalars().all()
    return workspaces


@router.get("/current", response_model=WorkspaceResponse)
async def get_current_workspace(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get the current user's workspace."""
    result = await db.execute(
        select(Workspace).where(Workspace.owner_id == current_user.id)
    )
    workspace = result.scalar_one_or_none()

    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )

    return workspace


@router.put("/{workspace_id}", response_model=WorkspaceResponse)
async def update_workspace(
    workspace_id: str,
    workspace_update: WorkspaceUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update workspace settings."""
    result = await db.execute(
        select(Workspace).where(
            and_(
                Workspace.id == workspace_id,
                Workspace.owner_id == current_user.id
            )
        )
    )
    workspace = result.scalar_one_or_none()

    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )

    # Update fields
    if workspace_update.name is not None:
        workspace.name = workspace_update.name

    if workspace_update.subscription_tier is not None:
        workspace.subscription_tier = workspace_update.subscription_tier

        # Update query limits based on tier
        if workspace_update.subscription_tier == SubscriptionTier.FREE:
            workspace.query_limit = 100
        elif workspace_update.subscription_tier == SubscriptionTier.PRO:
            workspace.query_limit = 10000
        else:  # ENTERPRISE
            workspace.query_limit = 999999999  # Essentially unlimited

    await db.commit()
    await db.refresh(workspace)

    return workspace


@router.get("/{workspace_id}/usage", response_model=UsageResponse)
async def get_workspace_usage(
    workspace_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get usage statistics for a workspace."""
    result = await db.execute(
        select(Workspace).where(
            and_(
                Workspace.id == workspace_id,
                Workspace.owner_id == current_user.id
            )
        )
    )
    workspace = result.scalar_one_or_none()

    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )

    # Calculate usage
    remaining = workspace.query_limit - workspace.queries_this_month
    if workspace.subscription_tier == SubscriptionTier.ENTERPRISE:
        percentage_used = 0.0  # Unlimited
    else:
        percentage_used = (workspace.queries_this_month / workspace.query_limit * 100) if workspace.query_limit > 0 else 0.0

    return UsageResponse(
        workspace_id=workspace.id,
        subscription_tier=workspace.subscription_tier,
        queries_this_month=workspace.queries_this_month,
        query_limit=workspace.query_limit,
        remaining_queries=remaining,
        percentage_used=round(percentage_used, 2)
    )


@router.get("/{workspace_id}/usage/history")
async def get_usage_history(
    workspace_id: str,
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get usage history for a workspace."""
    result = await db.execute(
        select(Workspace).where(
            and_(
                Workspace.id == workspace_id,
                Workspace.owner_id == current_user.id
            )
        )
    )
    workspace = result.scalar_one_or_none()

    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )

    # Get usage logs
    start_date = datetime.utcnow().date() - timedelta(days=days)

    result = await db.execute(
        select(
            func.date(UsageLog.created_at).label("date"),
            UsageLog.usage_type,
            func.count(UsageLog.id).label("count")
        )
        .where(
            and_(
                UsageLog.workspace_id == workspace.id,
                func.date(UsageLog.created_at) >= start_date
            )
        )
        .group_by(func.date(UsageLog.created_at), UsageLog.usage_type)
        .order_by(func.date(UsageLog.created_at).desc())
    )

    usage_data = result.all()

    # Format response
    history = []
    for row in usage_data:
        history.append({
            "date": row.date.isoformat(),
            "usage_type": row.usage_type,
            "count": row.count
        })

    return {
        "workspace_id": workspace.id,
        "period_days": days,
        "history": history
    }


from datetime import timedelta  # Add missing import
