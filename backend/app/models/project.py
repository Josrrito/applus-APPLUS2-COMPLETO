"""Project model."""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.core.database import Base


class Project(Base):
    """Project model - represents a user's app project."""
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # M0 Discovery outputs
    function_space = Column(JSON, nullable=True)
    screen_map = Column(JSON, nullable=True)
    handoff = Column(JSON, nullable=True)

    # M1 Code Generation
    architecture = Column(JSON, nullable=True)
    generated_code_path = Column(String(500), nullable=True)

    # M2 UX/Export
    design_system = Column(JSON, nullable=True)
    export_config = Column(JSON, nullable=True)

    # Status
    status = Column(String(50), default="draft")  # draft, discovery, codegen, ux, exported
    current_phase = Column(String(50), default="m0")  # m0, m1, m2

    # GitHub
    github_repo = Column(String(255), nullable=True)
    github_url = Column(String(500), nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    owner = relationship("User", back_populates="projects")
