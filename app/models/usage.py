"""Usage tracking model for SaaS billing."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class UsageType(str, enum.Enum):
    """Usage type enumeration."""
    NL_TO_SQL = "nl_to_sql"
    API_CALL = "api_call"
    SCHEMA_SYNC = "schema_sync"


class UsageLog(Base):
    """Usage log model for tracking API usage and billing."""

    __tablename__ = "usage_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)

    # Usage details
    usage_type = Column(Enum(UsageType), nullable=False)
    resource_id = Column(String, nullable=True)  # Query ID, Schema ID, etc.
    quantity = Column(Integer, default=1)

    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationships
    workspace = relationship("Workspace", back_populates="usage_logs")

    def __repr__(self):
        return f"<UsageLog {self.usage_type} - {self.workspace_id}>"
