"""Module API routes for M0, M1, M2."""
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional
from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.project import Project
from app.modules.m0.discovery import m0_discovery
from app.modules.m1.codegen import m1_codegen
from app.modules.m2.ux_export import m2_ux_export

router = APIRouter(prefix="/modules", tags=["modules"])


class DiscoveryRequest(BaseModel):
    """M0 Discovery request."""
    project_id: int
    description: str


class CodeGenRequest(BaseModel):
    """M1 Code generation request."""
    project_id: int


class UXRequest(BaseModel):
    """M2 UX design request."""
    project_id: int


class ExportRequest(BaseModel):
    """M2 Export request."""
    project_id: int
    platforms: list[str] = ["web"]


@router.post("/m0/discovery")
async def run_discovery(
    request: DiscoveryRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Run M0 Discovery on a project."""
    # Get project
    result = await db.execute(
        select(Project).where(Project.id == request.project_id, Project.owner_id == current_user.id)
    )
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    # Run discovery
    discovery_result = await m0_discovery.run_discovery(request.description)

    # Update project
    project.function_space = {"raw": discovery_result.get("raw_normalize", "")}
    project.screen_map = {"raw": discovery_result.get("raw_screens", "")}
    project.handoff = {"raw": discovery_result.get("raw_infer", "")}
    project.status = "discovery"
    project.current_phase = "m0"

    await db.commit()

    return {
        "status": "ok",
        "phases": discovery_result.get("phases", []),
        "errors": discovery_result.get("errors", []),
        "project_id": project.id
    }


@router.post("/m1/codegen")
async def run_codegen(
    request: CodeGenRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Run M1 Code Generation on a project."""
    # Get project
    result = await db.execute(
        select(Project).where(Project.id == request.project_id, Project.owner_id == current_user.id)
    )
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    if not project.function_space:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Run M0 Discovery first"
        )

    # Run code generation
    codegen_result = await m1_codegen.run_codegen(
        function_space=project.function_space or {},
        screen_map=project.screen_map or {},
        handoff=project.handoff or {}
    )

    # Update project
    project.architecture = {"raw": codegen_result.get("architecture", "")}
    project.status = "codegen"
    project.current_phase = "m1"

    await db.commit()

    return {
        "status": "ok",
        "phases": codegen_result.get("phases", []),
        "errors": codegen_result.get("errors", []),
        "architecture": codegen_result.get("architecture", ""),
        "generated_code": codegen_result.get("generated_code", "")[:5000],
        "project_id": project.id
    }


@router.post("/m2/ux")
async def run_ux_design(
    request: UXRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Run M2 UX Design on a project."""
    # Get project
    result = await db.execute(
        select(Project).where(Project.id == request.project_id, Project.owner_id == current_user.id)
    )
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    if not project.screen_map:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Run M0 Discovery first"
        )

    # Run UX design
    ux_result = await m2_ux_export.run_ux_design(project.screen_map or {})

    # Update project
    project.design_system = {
        "raw": ux_result.get("design_system", ""),
        "components": ux_result.get("components", "")
    }
    project.status = "ux"
    project.current_phase = "m2"

    await db.commit()

    return {
        "status": "ok",
        "phases": ux_result.get("phases", []),
        "errors": ux_result.get("errors", []),
        "design_system": ux_result.get("design_system", ""),
        "components": ux_result.get("components", "")[:5000],
        "project_id": project.id
    }


@router.post("/m2/export")
async def run_export(
    request: ExportRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Run M2 Export on a project."""
    # Get project
    result = await db.execute(
        select(Project).where(Project.id == request.project_id, Project.owner_id == current_user.id)
    )
    project = result.scalar_one_or_none()

    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")

    # Run export
    export_result = await m2_ux_export.run_export({
        "function_space": project.function_space,
        "screen_map": project.screen_map,
        "architecture": project.architecture,
        "design_system": project.design_system,
        "platforms": request.platforms
    })

    # Update project
    project.export_config = {
        "platforms": request.platforms,
        "config": export_result.get("export_config", "")
    }
    project.status = "exported"

    await db.commit()

    return {
        "status": "ok",
        "phases": export_result.get("phases", []),
        "errors": export_result.get("errors", []),
        "export_config": export_result.get("export_config", ""),
        "project_id": project.id
    }
