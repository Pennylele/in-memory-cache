from pydantic import BaseModel, Field
from typing import Optional, Any, Dict

# ==============================================================================
# INPUT PAYLOADS (Request Contracts)
# ==============================================================================

class CacheSetRequest(BaseModel):
    """The payload structure required to inject an item into the cache store."""
    value: Any = Field(description="The data payload to be stored in memory")
    ttl_seconds: Optional[float] = Field(
        None, 
        ge=0, 
        description="Optional time-to-live lifespan constraint in seconds"
    )


# ==============================================================================
# OUTPUT SCHEMAS (Response Contracts)
# ==============================================================================

class CacheGetResponse(BaseModel):
    """The formal contract returned upon a successful cache hit."""
    key: str
    value: Any


class ActionStatusResponse(BaseModel):
    """A standardized confirmation structure for mutations like deletes or sets."""
    status: str = Field(examples=["success"])
    key: str


class CacheStatsResponse(BaseModel):
    """A highly readable schema reflecting operational engine health metrics."""
    current_size: int
    max_capacity: int
    total_hits: int
    total_misses: int
    hit_rate_percentage: float