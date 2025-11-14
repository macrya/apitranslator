"""Database schema model."""
import uuid
from datetime import datetime
from sqlalchemy import Boolean, Column, String, DateTime, ForeignKey, JSON, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from app.core.database import Base


class DatabaseType(str, enum.Enum):
    """Supported database types."""
    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    SQLITE = "sqlite"


class DatabaseSchema(Base):
    """Database schema model for storing connected database information."""

    __tablename__ = "database_schemas"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=False)

    # Schema info
    name = Column(String, nullable=False)
    database_type = Column(Enum(DatabaseType), default=DatabaseType.POSTGRESQL)
    connection_string = Column(String, nullable=False)  # Encrypted in production

    # Schema metadata (introspected from database)
    schema_metadata = Column(JSON, nullable=True)
    tables = Column(JSON, nullable=True)  # List of table names and structures

    # API Generation
    api_generated = Column(Boolean, default=False)
    api_base_path = Column(String, nullable=True)

    # Status
    is_active = Column(Boolean, default=True)
    last_synced_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    workspace = relationship("Workspace", back_populates="schemas")
    queries = relationship("Query", back_populates="schema")

    def __repr__(self):
        return f"<DatabaseSchema {self.name}>"
