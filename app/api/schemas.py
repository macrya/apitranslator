"""Database schema management API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.workspace import Workspace
from app.models.schema import DatabaseSchema
from app.schemas.schema import (
    DatabaseSchemaCreate,
    DatabaseSchemaUpdate,
    DatabaseSchemaResponse,
    SchemaIntrospectionResponse,
    TableSchema
)
from app.services.schema_analyzer import SchemaAnalyzer

router = APIRouter(prefix="/schemas", tags=["Schemas"])


async def get_user_workspace(user: User, db: AsyncSession) -> Workspace:
    """Get the workspace for the current user."""
    result = await db.execute(
        select(Workspace).where(Workspace.owner_id == user.id)
    )
    workspace = result.scalar_one_or_none()

    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workspace not found"
        )

    return workspace


@router.post("/", response_model=DatabaseSchemaResponse, status_code=status.HTTP_201_CREATED)
async def create_schema(
    schema_data: DatabaseSchemaCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create and connect a new database schema."""
    workspace = await get_user_workspace(current_user, db)

    # Test connection and introspect schema
    analyzer = SchemaAnalyzer()

    try:
        schema_metadata = await analyzer.introspect_schema(
            connection_string=schema_data.connection_string,
            database_type=schema_data.database_type
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to connect to database: {str(e)}"
        )

    # Create schema record
    db_schema = DatabaseSchema(
        workspace_id=workspace.id,
        name=schema_data.name,
        database_type=schema_data.database_type,
        connection_string=schema_data.connection_string,  # Should be encrypted in production
        schema_metadata=schema_metadata,
        tables=schema_metadata.get("table_names", []),
        last_synced_at=datetime.utcnow()
    )
    db.add(db_schema)
    await db.commit()
    await db.refresh(db_schema)

    return db_schema


@router.get("/", response_model=List[DatabaseSchemaResponse])
async def list_schemas(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all database schemas for the current workspace."""
    workspace = await get_user_workspace(current_user, db)

    result = await db.execute(
        select(DatabaseSchema)
        .where(DatabaseSchema.workspace_id == workspace.id)
        .order_by(DatabaseSchema.created_at.desc())
    )
    schemas = result.scalars().all()

    return schemas


@router.get("/{schema_id}", response_model=DatabaseSchemaResponse)
async def get_schema(
    schema_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific database schema."""
    workspace = await get_user_workspace(current_user, db)

    result = await db.execute(
        select(DatabaseSchema).where(
            and_(
                DatabaseSchema.id == schema_id,
                DatabaseSchema.workspace_id == workspace.id
            )
        )
    )
    schema = result.scalar_one_or_none()

    if not schema:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Schema not found"
        )

    return schema


@router.put("/{schema_id}", response_model=DatabaseSchemaResponse)
async def update_schema(
    schema_id: str,
    schema_update: DatabaseSchemaUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a database schema."""
    workspace = await get_user_workspace(current_user, db)

    result = await db.execute(
        select(DatabaseSchema).where(
            and_(
                DatabaseSchema.id == schema_id,
                DatabaseSchema.workspace_id == workspace.id
            )
        )
    )
    schema = result.scalar_one_or_none()

    if not schema:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Schema not found"
        )

    # Update fields
    if schema_update.name is not None:
        schema.name = schema_update.name
    if schema_update.is_active is not None:
        schema.is_active = schema_update.is_active

    await db.commit()
    await db.refresh(schema)

    return schema


@router.delete("/{schema_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_schema(
    schema_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a database schema."""
    workspace = await get_user_workspace(current_user, db)

    result = await db.execute(
        select(DatabaseSchema).where(
            and_(
                DatabaseSchema.id == schema_id,
                DatabaseSchema.workspace_id == workspace.id
            )
        )
    )
    schema = result.scalar_one_or_none()

    if not schema:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Schema not found"
        )

    await db.delete(schema)
    await db.commit()


@router.post("/{schema_id}/sync", response_model=SchemaIntrospectionResponse)
async def sync_schema(
    schema_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Re-introspect and sync a database schema."""
    workspace = await get_user_workspace(current_user, db)

    result = await db.execute(
        select(DatabaseSchema).where(
            and_(
                DatabaseSchema.id == schema_id,
                DatabaseSchema.workspace_id == workspace.id
            )
        )
    )
    schema = result.scalar_one_or_none()

    if not schema:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Schema not found"
        )

    # Re-introspect schema
    analyzer = SchemaAnalyzer()

    try:
        schema_metadata = await analyzer.introspect_schema(
            connection_string=schema.connection_string,
            database_type=schema.database_type
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to sync schema: {str(e)}"
        )

    # Update schema
    schema.schema_metadata = schema_metadata
    schema.tables = schema_metadata.get("table_names", [])
    schema.last_synced_at = datetime.utcnow()

    await db.commit()
    await db.refresh(schema)

    # Format response
    tables = []
    for table_name, table_info in schema_metadata.get("tables", {}).items():
        tables.append(TableSchema(
            name=table_name,
            columns=table_info.get("columns", []),
            primary_key=table_info.get("primary_keys", []),
            foreign_keys=table_info.get("foreign_keys", [])
        ))

    return SchemaIntrospectionResponse(
        schema_id=schema.id,
        database_type=schema.database_type,
        tables=tables,
        synced_at=schema.last_synced_at
    )
