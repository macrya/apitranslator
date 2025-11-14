"""Query model for storing translated queries."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, JSON, Text, Float
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.database import Base


class Query(Base):
    """Query model for storing NL-to-SQL translations."""

    __tablename__ = "queries"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    schema_id = Column(UUID(as_uuid=True), ForeignKey("database_schemas.id"), nullable=False)

    # Query data
    natural_language = Column(Text, nullable=False)
    sql_query = Column(Text, nullable=False)
    execution_time = Column(Float, nullable=True)  # Milliseconds

    # Results
    result_data = Column(JSON, nullable=True)
    row_count = Column(Float, nullable=True)

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="queries")
    schema = relationship("DatabaseSchema", back_populates="queries")

    def __repr__(self):
        return f"<Query {self.id}>"
