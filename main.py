from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, Any
from engine import LRUCacheEngine
from models import ActionStatusResponse, CacheGetResponse, CacheStatsResponse, CacheSetRequest

app = FastAPI(title="Infrastructure Cache Server")

# Initialize the global engine instance (Our thread-safe singleton)
cache_engine = LRUCacheEngine(capacity=1000)


# Endpoints
@app.post("/api/cache/{key}", response_model=ActionStatusResponse)
async def set_cache(key: str, entry: CacheSetRequest):
    cache_engine.set(key, entry.value, entry.ttl_seconds)
    return ActionStatusResponse(status="success", key=key)

@app.get("/api/cache/{key}", response_model=CacheGetResponse)
async def get_cache(key: str):
    value = cache_engine.get(key)
    if value is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Key missing or expired")
    return CacheGetResponse(key=key, value=value)

@app.delete("/api/cache/{key}")
async def delete_cache(key: str):
    if not cache_engine.delete(key):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Key not found")
    return ActionStatusResponse(status="deleted", key=key)

@app.get("/api/stats", response_model=CacheStatsResponse)
async def get_stats():
    return cache_engine.get_stats()
