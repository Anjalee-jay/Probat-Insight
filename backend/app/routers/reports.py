from datetime import datetime
from typing import Optional

from bson import ObjectId
from fastapi import APIRouter, HTTPException, Query

from app.database import reports_collection
from app.schemas.reports import ReportCreate, ReportListResponse, ReportResponse, ReportUpdate

router = APIRouter(prefix="/reports", tags=["reports"])


ALLOWED_SORT_FIELDS = {"created_at", "updated_at", "report_date", "title", "player", "status"}


def _to_response(report: dict) -> ReportResponse:
    return ReportResponse(
        id=str(report["_id"]),
        title=report.get("title", ""),
        player=report.get("player"),
        report_type=report.get("report_type", "Summary"),
        status=report.get("status", "draft"),
        report_date=report.get("report_date").isoformat() if report.get("report_date") else None,
        analysis_id=report.get("analysis_id"),
        created_at=report["created_at"].isoformat(),
        updated_at=report["updated_at"].isoformat(),
    )


@router.get("/", response_model=ReportListResponse)
async def get_reports(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=200, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by status"),
    q: Optional[str] = Query(None, description="Search by title/player"),
    sort_by: str = Query("created_at", description="Sort field"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$", description="Sort order"),
):
    filter_query = {}

    if status:
        filter_query["status"] = status

    if q:
        filter_query["$or"] = [
            {"title": {"$regex": q, "$options": "i"}},
            {"player": {"$regex": q, "$options": "i"}},
        ]

    skip = (page - 1) * page_size
    sort_field = sort_by if sort_by in ALLOWED_SORT_FIELDS else "created_at"
    sort_direction = 1 if sort_order == "asc" else -1

    try:
        total = reports_collection.count_documents(filter_query)
        cursor = (
            reports_collection.find(filter_query)
            .sort([(sort_field, sort_direction)])
            .skip(skip)
            .limit(page_size)
        )

        reports = [_to_response(item) for item in list(cursor)]
        return ReportListResponse(reports=reports, total=total, page=page, page_size=page_size)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to fetch reports: {exc}")


@router.post("/", response_model=ReportResponse)
async def create_report(payload: ReportCreate):
    now = datetime.utcnow()
    report_doc = {
        "title": payload.title,
        "player": payload.player,
        "report_type": payload.report_type,
        "status": payload.status,
        "report_date": payload.report_date,
        "analysis_id": payload.analysis_id,
        "created_at": now,
        "updated_at": now,
    }

    try:
        result = reports_collection.insert_one(report_doc)
        report_doc["_id"] = result.inserted_id
        return _to_response(report_doc)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to create report: {exc}")


@router.put("/{report_id}", response_model=ReportResponse)
async def update_report(report_id: str, payload: ReportUpdate):
    if not ObjectId.is_valid(report_id):
        raise HTTPException(status_code=400, detail="Invalid report id")

    report_object_id = ObjectId(report_id)
    update_fields = {}

    if payload.title is not None:
        update_fields["title"] = payload.title
    if payload.player is not None:
        update_fields["player"] = payload.player
    if payload.report_type is not None:
        update_fields["report_type"] = payload.report_type
    if payload.status is not None:
        update_fields["status"] = payload.status
    if payload.report_date is not None:
        update_fields["report_date"] = payload.report_date
    if payload.analysis_id is not None:
        update_fields["analysis_id"] = payload.analysis_id

    if not update_fields:
        raise HTTPException(status_code=400, detail="No fields to update")

    update_fields["updated_at"] = datetime.utcnow()

    try:
        existing = reports_collection.find_one({"_id": report_object_id})
        if not existing:
            raise HTTPException(status_code=404, detail="Report not found")

        reports_collection.update_one({"_id": report_object_id}, {"$set": update_fields})
        updated = reports_collection.find_one({"_id": report_object_id})
        if not updated:
            raise HTTPException(status_code=404, detail="Report not found")

        return _to_response(updated)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to update report: {exc}")


@router.delete("/{report_id}")
async def delete_report(report_id: str):
    if not ObjectId.is_valid(report_id):
        raise HTTPException(status_code=400, detail="Invalid report id")

    try:
        result = reports_collection.delete_one({"_id": ObjectId(report_id)})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Report not found")
        return {"message": "Report deleted successfully", "report_id": report_id}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to delete report: {exc}")


@router.get("/stats/summary")
async def report_stats_summary():
    try:
        total = reports_collection.count_documents({})
        published = reports_collection.count_documents({"status": "published"})
        drafts = reports_collection.count_documents({"status": "draft"})
        archived = reports_collection.count_documents({"status": "archived"})
        return {
            "total_reports": total,
            "published": published,
            "drafts": drafts,
            "archived": archived,
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to fetch report stats: {exc}")
