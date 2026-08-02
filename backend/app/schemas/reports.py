from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ReportCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    player: Optional[str] = Field(default=None, max_length=100)
    report_type: str = Field(default="Summary", max_length=50)
    status: str = Field(default="draft", pattern="^(published|draft|archived)$")
    report_date: Optional[datetime] = None
    analysis_id: Optional[str] = Field(default=None, max_length=50)


class ReportUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    player: Optional[str] = Field(default=None, max_length=100)
    report_type: Optional[str] = Field(default=None, max_length=50)
    status: Optional[str] = Field(default=None, pattern="^(published|draft|archived)$")
    report_date: Optional[datetime] = None
    analysis_id: Optional[str] = Field(default=None, max_length=50)


class ReportResponse(BaseModel):
    id: str
    title: str
    player: Optional[str]
    report_type: str
    status: str
    report_date: Optional[str]
    analysis_id: Optional[str]
    created_at: str
    updated_at: str


class ReportListResponse(BaseModel):
    reports: List[ReportResponse]
    total: int
    page: int
    page_size: int
