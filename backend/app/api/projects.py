"""Project API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional, List
from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.project import Project

router = APIRouter(prefix="/projects", tags=["projects"])


class ProjectCreate(BaseModel):
    """Project creation schema."""
    name: str
    description: Optional[str] = None


class ProjectUpdate(BaseModel):
    """Project update schema."""
    name: Optional[str] = None
    description: Optional[str] = None
    function_space: Optional[dict] = None
    screen_map: Optional[dict] = None
    handoff: Optional[dict] = None
    architecture: Optional[dict] = None
    design_system: Optional[dict] = None
    export_config: Optional[dict] = None
    status: Optional[str] = None
    current_phase: Optional[str] = None
    github_repo: Optional[str] = None
    github_url: Optional[str] = None


class ProjectResponse(BaseModel):
    """Project response schema."""
    id: int
    name: str
    description: Optional[str]
    status: str
    current_phase: str
    function_space: Optional[dict]
    screen_map: Optional[dict]
    handoff: Optional[dict]
    architecture: Optional[dict]
    design_system: Optional[dict]
    export_config: Optional[dict]
    github_repo: Optional[str]
    github_url: Optional[str]
    created_at: str
    updated_at: str

    class Config:
        from_attributes = True


@router.get("", response_model=List[ProjectResponse])
async def list_projects(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all projects for current user."""
    result = await db.execute(
        select(Project).where(Project.owner_id == current_user.id).order_by(Project.updated_at.desc())
    )
    projects = result.scalars().all()
    return [ProjectResponse(
        id=p.id,
        name=p.name,
        description=p.description,
        status=p.status,
        current_phase=p.current_phase,
        function_space=p.function_space,
        screen_map=p.screen_map,
        handoff=p.handoff,
        architecture=p.architecture,
        design_system=p.design_system,
        export_config=p.export_config,
        github_repo=p.github_repo,
        github_url=p.github_url,
        created_at=p.created_at.isoformat() if p.created_at else "",
        updated_at=p.updated_at.isoformat() if p.updated_at else ""
    ) for p in projects]


@router.post("", response_model=ProjectResponse)
async def create_project(
    project_data: ProjectCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new project."""
    project = Project(
        name=project_data.name,
        description=project_data.description,
        owner_id=current_user.id
    )
    db.add(project)
    await db.commit()
    await db.refresh(project)

    return ProjectResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        status=project.status,
        current_phase=project.current_phase,
        function_space=project.function_space,
        screen_map=project.screen_map,
        handoff=project.handoff,
        architecture=project.architecture,
        design_system=project.design_system,
        export_config=project.export_config,
        github_repo=project.github_repo,
        github_url=project.github_url,
        created_at=project.created_at.isoformat() if project.created_at else "",
        updated_at=project.updated_at.isoformat() if project.updated_at else ""
    )


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a project by ID."""
    result = await db.execute(
        select(Project).where(Project.id == project_id, Project.owner_id == current_user.id)
    )
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    return ProjectResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        status=project.status,
        current_phase=project.current_phase,
        function_space=project.function_space,
        screen_map=project.screen_map,
        handoff=project.handoff,
        architecture=project.architecture,
        design_system=project.design_system,
        export_config=project.export_config,
        github_repo=project.github_repo,
        github_url=project.github_url,
        created_at=project.created_at.isoformat() if project.created_at else "",
        updated_at=project.updated_at.isoformat() if project.updated_at else ""
    )


@router.patch("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a project."""
    result = await db.execute(
        select(Project).where(Project.id == project_id, Project.owner_id == current_user.id)
    )
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    update_data = project_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(project, field, value)

    await db.commit()
    await db.refresh(project)

    return ProjectResponse(
        id=project.id,
        name=project.name,
        description=project.description,
        status=project.status,
        current_phase=project.current_phase,
        function_space=project.function_space,
        screen_map=project.screen_map,
        handoff=project.handoff,
        architecture=project.architecture,
        design_system=project.design_system,
        export_config=project.export_config,
        github_repo=project.github_repo,
        github_url=project.github_url,
        created_at=project.created_at.isoformat() if project.created_at else "",
        updated_at=project.updated_at.isoformat() if project.updated_at else ""
    )


@router.delete("/{project_id}")
async def delete_project(
    project_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a project."""
    result = await db.execute(
        select(Project).where(Project.id == project_id, Project.owner_id == current_user.id)
    )
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    await db.delete(project)
    await db.commit()

    return {"message": "Project deleted"}
