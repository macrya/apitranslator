"""Natural Language to SQL translator API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_, extract
from typing import List
from datetime import datetime, timedelta
from uuid import UUID

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.workspace import Workspace
from app.models.schema import DatabaseSchema
from app.models.query import Query
from app.models.usage import UsageLog, UsageType
from app.schemas.translator import NLToSQLRequest, NLToSQLResponse, QueryHistory
from app.services.nl_to_sql import NLToSQLService

router = APIRouter(prefix="/translate", tags=["Translation"])


async def check_query_quota(user: User, db: AsyncSession) -> Workspace:
    """Check if user's workspace has remaining query quota."""
    # Get user's workspace
    result = await db.execute(
        select(Workspace).where(Workspace.owner_id == user.id)
    )
    workspace = result.scalar_one_or_none()

    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )

    if not workspace.has_query_quota:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Query quota exceeded. Current plan allows {workspace.query_limit} queries per month."
        )

    return workspace


@router.post("/nl-to-sql", response_model=NLToSQLResponse)
async def translate_nl_to_sql(
    request: NLToSQLRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Translate natural language query to SQL."""
    # Check quota
    workspace = await check_query_quota(current_user, db)

    # Get schema
    result = await db.execute(
        select(DatabaseSchema).where(
            and_(
                DatabaseSchema.id == request.schema_id,
                DatabaseSchema.workspace_id == workspace.id,
                DatabaseSchema.is_active == True
            )
        )
    )
    schema = result.scalar_one_or_none()

    if not schema:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Schema not found or not accessible"
        )

    # Translate using NL-to-SQL service
    translator = NLToSQLService()

    try:
        sql_query, explanation = await translator.translate(
            natural_language=request.query,
            schema_metadata=schema.schema_metadata or {},
            database_type=schema.database_type.value
        )

        # Validate SQL
        is_valid = await translator.validate_sql(sql_query, schema.database_type.value)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Generated SQL contains unsafe operations"
            )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Translation failed: {str(e)}"
        )

    # Save query
    query = Query(
        user_id=current_user.id,
        schema_id=schema.id,
        natural_language=request.query,
        sql_query=sql_query
    )
    db.add(query)

    # Update workspace query count
    workspace.queries_this_month += 1

    # Log usage
    usage_log = UsageLog(
        workspace_id=workspace.id,
        usage_type=UsageType.NL_TO_SQL,
        resource_id=str(query.id)
    )
    db.add(usage_log)

    await db.commit()
    await db.refresh(query)

    return NLToSQLResponse(
        query_id=query.id,
        natural_language=request.query,
        sql_query=sql_query,
        explanation=explanation,
        executed=False,
        created_at=query.created_at
    )


@router.get("/history", response_model=List[QueryHistory])
async def get_query_history(
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get query translation history for the current user."""
    result = await db.execute(
        select(Query)
        .where(Query.user_id == current_user.id)
        .order_by(Query.created_at.desc())
        .limit(limit)
    )
    queries = result.scalars().all()

    return queries


@router.get("/stats")
async def get_translation_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get translation statistics for the current user."""
    # Get workspace
    result = await db.execute(
        select(Workspace).where(Workspace.owner_id == current_user.id)
    )
    workspace = result.scalar_one_or_none()

    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )

    # Total queries
    total_result = await db.execute(
        select(func.count(Query.id)).where(Query.user_id == current_user.id)
    )
    total_queries = total_result.scalar()

    # Queries this month
    current_month = datetime.utcnow().month
    current_year = datetime.utcnow().year

    monthly_result = await db.execute(
        select(func.count(Query.id)).where(
            and_(
                Query.user_id == current_user.id,
                extract('month', Query.created_at) == current_month,
                extract('year', Query.created_at) == current_year
            )
        )
    )
    queries_this_month = monthly_result.scalar()

    # Queries today
    today = datetime.utcnow().date()
    today_result = await db.execute(
        select(func.count(Query.id)).where(
            and_(
                Query.user_id == current_user.id,
                func.date(Query.created_at) == today
            )
        )
    )
    queries_today = today_result.scalar()

    return {
        "total_queries": total_queries,
        "queries_this_month": queries_this_month,
        "queries_today": queries_today,
        "query_limit": workspace.query_limit,
        "remaining_queries": workspace.query_limit - queries_this_month,
        "subscription_tier": workspace.subscription_tier
    }
