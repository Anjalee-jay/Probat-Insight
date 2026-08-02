from datetime import datetime
from typing import Optional

from bson import ObjectId
from fastapi import APIRouter, HTTPException, Query

from app.database import analysis_collection
from app.schemas.analysis import AnalysisCreate, AnalysisListResponse, AnalysisResponse, AnalysisUpdate

router = APIRouter(prefix="/analysis", tags=["analysis-crud"])


_RECOGNIZED_STROKES = ["", "unknown", "none", "-", "not detected"]
_COMPLETED_QUERY = {
    "$or": [
        {"status": "completed"},
        {"stroke": {"$exists": True, "$nin": _RECOGNIZED_STROKES}},
    ]
}


def _find_analysis_document(analysis_id: str) -> Optional[dict]:
    if ObjectId.is_valid(analysis_id):
        try:
            result = analysis_collection.find_one({"_id": ObjectId(analysis_id)})
            if result:
                return result
        except Exception:
            pass

    return analysis_collection.find_one({"image_id": analysis_id})


def _analysis_to_response(analysis: dict) -> AnalysisResponse:
    analysis["id"] = str(analysis["_id"])
    del analysis["_id"]
    if analysis.get("analyzed_at"):
        analysis["analyzed_at"] = analysis["analyzed_at"].isoformat()
    analysis["created_at"] = analysis["created_at"].isoformat()
    return AnalysisResponse(**analysis)


@router.get("/", response_model=AnalysisListResponse)
async def get_analyses(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by status"),
    player: Optional[str] = Query(None, description="Filter by player name"),
    stroke: Optional[str] = Query(None, description="Filter by detected stroke"),
    grade: Optional[str] = Query(None, description="Filter by grade"),
    sort_by: str = Query("created_at", description="Sort field"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$", description="Sort order"),
):
    filter_query = {}
    if status:
        filter_query["status"] = status
    if player:
        filter_query["player"] = {"$regex": player, "$options": "i"}
    if stroke:
        filter_query["stroke"] = {"$regex": stroke, "$options": "i"}
    if grade:
        filter_query["grade"] = grade

    skip = (page - 1) * page_size
    sort_direction = 1 if sort_order == "asc" else -1

    try:
        total = analysis_collection.count_documents(filter_query)
        cursor = analysis_collection.find(filter_query).sort([(sort_by, sort_direction)]).skip(skip).limit(page_size)
        analyses = [_analysis_to_response(analysis) for analysis in list(cursor)]
        return AnalysisListResponse(analyses=analyses, total=total, page=page, page_size=page_size)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to fetch analyses: {exc}")


@router.post("/", response_model=AnalysisResponse)
async def create_analysis(analysis_data: AnalysisCreate):
    try:
        analysis_doc = {
            "image_id": analysis_data.image_id,
            "player": analysis_data.player,
            "filename": analysis_data.filename,
            "status": analysis_data.status,
            "scores": analysis_data.scores.model_dump() if analysis_data.scores else None,
            "features": analysis_data.features,
            "tips": analysis_data.tips,
            "grade": analysis_data.grade,
            "stroke": analysis_data.stroke,
            "stroke_confidence": analysis_data.stroke_confidence,
            "model_used": analysis_data.model_used,
            "error": analysis_data.error,
            "handedness": analysis_data.handedness,
            "analyzed_at": analysis_data.analyzed_at or datetime.utcnow(),
            "created_at": datetime.utcnow(),
        }
        result = analysis_collection.insert_one(analysis_doc)
        analysis_doc["_id"] = result.inserted_id
        return _analysis_to_response(analysis_doc)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to create analysis: {exc}")


@router.put("/{analysis_id}", response_model=AnalysisResponse)
async def update_analysis(analysis_id: str, update_data: AnalysisUpdate):
    try:
        update_doc = {"$set": {}}

        if update_data.status is not None:
            update_doc["$set"]["status"] = update_data.status
        if update_data.scores is not None:
            update_doc["$set"]["scores"] = update_data.scores.model_dump()
        if update_data.features is not None:
            update_doc["$set"]["features"] = update_data.features
        if update_data.tips is not None:
            update_doc["$set"]["tips"] = update_data.tips
        if update_data.grade is not None:
            update_doc["$set"]["grade"] = update_data.grade
        if update_data.stroke is not None:
            update_doc["$set"]["stroke"] = update_data.stroke
        if update_data.stroke_confidence is not None:
            update_doc["$set"]["stroke_confidence"] = update_data.stroke_confidence
        if update_data.model_used is not None:
            update_doc["$set"]["model_used"] = update_data.model_used
        if update_data.error is not None:
            update_doc["$set"]["error"] = update_data.error

        if update_data.status == "completed":
            update_doc["$set"]["analyzed_at"] = datetime.utcnow()

        if not update_doc["$set"]:
            raise HTTPException(status_code=400, detail="No fields to update")

        analysis = _find_analysis_document(analysis_id)
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")

        analysis_collection.update_one({"_id": analysis["_id"]}, update_doc)
        updated_analysis = analysis_collection.find_one({"_id": analysis["_id"]})
        if not updated_analysis:
            raise HTTPException(status_code=404, detail="Analysis not found after update")

        return _analysis_to_response(updated_analysis)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to update analysis: {exc}")


@router.delete("/{analysis_id}")
async def delete_analysis(analysis_id: str):
    try:
        analysis = _find_analysis_document(analysis_id)
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")

        result = analysis_collection.delete_one({"_id": analysis["_id"]})
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Analysis not found")

        return {"message": "Analysis deleted successfully", "analysis_id": analysis_id}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to delete analysis: {exc}")


@router.get("/stats/summary")
async def get_analysis_stats():
    try:
        total = analysis_collection.count_documents({})
        completed = analysis_collection.count_documents(_COMPLETED_QUERY)
        processing = analysis_collection.count_documents({"status": "processing"})
        failed = analysis_collection.count_documents({"status": "failed"})

        return {
            "total_analyses": total,
            "completed": completed,
            "processing": processing,
            "failed": failed,
            "completion_rate": round((completed / total * 100) if total > 0 else 0, 2),
        }
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to fetch stats: {exc}")
