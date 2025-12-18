from typing import Optional, Literal

from pydantic import BaseModel


class DateRange(BaseModel):
    from_: Optional[str] = None
    to: Optional[str] = None

    class Config:
        fields = {"from_": "from"}


class Filters(BaseModel):
    creator_id: Optional[str] = None
    min_value: Optional[int] = None


class QuerySchema(BaseModel):
    table: Literal["videos", "video_snapshots"]
    metric: Literal["videos", "views", "likes", "comments", "reports"]
    aggregation: Literal["count", "sum", "count_distinct"]
    use_delta: bool
    filters: Filters
    date_range: Optional[DateRange]
