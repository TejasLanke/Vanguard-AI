"""Persistent investigation session API."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.database.models import User
from app.database.session import get_db
from app.schemas.common import ApiResponse
from app.services.persistent_session import PersistentSessionService
from app.sessions.models import InvestigationSession, SessionRenameRequest, SessionSummary

router = APIRouter(tags=["sessions"])


def service(db: AsyncSession, user: User) -> PersistentSessionService:
    return PersistentSessionService(db, user.id)


@router.get("/session", response_model=ApiResponse[list[SessionSummary]])
async def list_sessions(
    request: Request, db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
) -> ApiResponse[list[SessionSummary]]:
    return ApiResponse.ok(data=await service(db, user).list(), request_id=request.state.request_id)


@router.get("/session/{session_id}", response_model=ApiResponse[InvestigationSession])
async def retrieve_session(
    session_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ApiResponse[InvestigationSession]:
    return ApiResponse.ok(
        data=await service(db, user).get(session_id), request_id=request.state.request_id
    )


@router.patch("/session/{session_id}", response_model=ApiResponse[SessionSummary])
async def rename_session(
    session_id: str,
    payload: SessionRenameRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ApiResponse[SessionSummary]:
    return ApiResponse.ok(
        data=await service(db, user).rename(session_id, payload.title),
        request_id=request.state.request_id,
    )


@router.delete("/session/{session_id}", response_model=ApiResponse[dict[str, str]])
async def delete_session(
    session_id: str,
    request: Request,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ApiResponse[dict[str, str]]:
    await service(db, user).delete(session_id)
    request.app.state.context_manager.forget(session_id)
    return ApiResponse.ok(
        data={"session_id": session_id, "status": "deleted"}, request_id=request.state.request_id
    )
