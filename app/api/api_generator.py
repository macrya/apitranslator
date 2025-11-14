"""API generator routes for creating dynamic REST APIs."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.workspace import Workspace
from app.models.schema import DatabaseSchema
from app.schemas.api_generator import APIGenerationRequest, APIGenerationResponse
from app.services.api_generator import APIGeneratorService

router = APIRouter(prefix="/api-generator", tags=["API Generator"])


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


@router.post("/generate", response_model=APIGenerationResponse)
async def generate_api(
    request: APIGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate REST API endpoints for a database schema."""
    workspace = await get_user_workspace(current_user, db)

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

    if not schema.schema_metadata:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Schema metadata not available. Please sync the schema first."
        )

    # Generate API specifications
    generator = APIGeneratorService()

    try:
        api_specs = generator.generate_crud_endpoints(
            schema_id=schema.id,
            workspace_id=workspace.id,
            schema_metadata=schema.schema_metadata,
            tables=request.tables
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate API: {str(e)}"
        )

    # Update schema with API info
    base_path = request.base_path or api_specs["base_path"]
    schema.api_generated = True
    schema.api_base_path = base_path

    await db.commit()

    # Prepare endpoint list
    endpoint_list = []
    for endpoint in api_specs["endpoints"]:
        endpoint_list.append(f"{endpoint['method']} {endpoint['path']}")

    return APIGenerationResponse(
        schema_id=schema.id,
        api_base_path=base_path,
        generated_endpoints=endpoint_list,
        tables=api_specs["tables"],
        message=f"Successfully generated {api_specs['total_endpoints']} endpoints for {len(api_specs['tables'])} tables"
    )


@router.get("/{schema_id}/openapi")
async def get_openapi_spec(
    schema_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get OpenAPI specification for generated APIs."""
    workspace = await get_user_workspace(current_user, db)

    # Get schema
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

    if not schema.api_generated:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="API not generated for this schema. Please generate API first."
        )

    # Generate OpenAPI spec
    generator = APIGeneratorService()

    api_specs = generator.generate_crud_endpoints(
        schema_id=schema.id,
        workspace_id=workspace.id,
        schema_metadata=schema.schema_metadata or {}
    )

    openapi_spec = generator.generate_openapi_spec(
        schema_id=schema.id,
        workspace_id=workspace.id,
        schema_metadata=schema.schema_metadata or {},
        api_specs=api_specs
    )

    return openapi_spec


@router.get("/{schema_id}/endpoints")
async def list_generated_endpoints(
    schema_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List all generated endpoints for a schema."""
    workspace = await get_user_workspace(current_user, db)

    # Get schema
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

    if not schema.api_generated:
        return {
            "schema_id": schema.id,
            "api_generated": False,
            "message": "No API has been generated for this schema yet"
        }

    # Get endpoint specs
    generator = APIGeneratorService()

    api_specs = generator.generate_crud_endpoints(
        schema_id=schema.id,
        workspace_id=workspace.id,
        schema_metadata=schema.schema_metadata or {}
    )

    return {
        "schema_id": schema.id,
        "api_generated": True,
        "base_path": schema.api_base_path,
        "total_endpoints": api_specs["total_endpoints"],
        "tables": api_specs["tables"],
        "endpoint_specs": api_specs["endpoint_specs"]
    }
