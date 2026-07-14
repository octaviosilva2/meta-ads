from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from ..meta import get_backend

router = APIRouter(tags=["campaigns"])


class StatusUpdate(BaseModel):
    status: str


@router.get("/campaigns")
async def list_campaigns():
    return await get_backend().list_campaigns()


@router.get("/campaigns/{campaign_id}/insights")
async def campaign_insights(campaign_id: str, days: int = Query(default=28, ge=1, le=28)):
    try:
        return await get_backend().campaign_insights(campaign_id, days)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.patch("/campaigns/{campaign_id}/status")
async def update_status(campaign_id: str, body: StatusUpdate):
    try:
        return await get_backend().update_campaign_status(campaign_id, body.status)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.get("/account/insights")
async def account_insights(days: int = Query(default=28, ge=1, le=28)):
    return await get_backend().account_insights(days)


@router.get("/ads")
async def list_ads(campaign_id: str | None = None):
    return await get_backend().list_ads(campaign_id)
