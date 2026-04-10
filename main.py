# HNG TASK 0
# A Genderize API 

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime, timezone
import httpx
from typing import Optional

app = FastAPI()

# CORS: allow all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/classify")
async def classify_name(
    name: Optional[str] = Query(None, description="Name to classify")
):
    # Validation
    if name is None:
        raise HTTPException(
            status_code=400, 
            detail={"status": "error", "message": "Missing name parameter"}
        )
    if name == "":
        raise HTTPException(
            status_code=400,
            detail={"status": "error", "message": "Name parameter cannot be empty"}
        )
    if not isinstance(name, str):
        raise HTTPException(
            status_code=422,
            detail={"status": "error", "message": "Name must be a string"}
        )

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(
                "https://api.genderize.io",
                params={"name": name}
            )
            response.raise_for_status()
            data = response.json()

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=503,
            detail={"status": "error", "message": "External API timeout"}
        )
    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=502,
            detail={"status": "error", "message": "Upstream service error"}
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail={"status": "error", "message": "Internal server error"}
        )

    gender = data.get("gender")
    probability = data.get("probability")
    count = data.get("count")

    # Edge case: no prediction
    if gender is None or count == 0:
        return {
            "status": "error",
            "message": "No prediction available for the provided name"
        }

    # Process response
    sample_size = count
    is_confident = probability >= 0.7 and sample_size >= 100
    processed_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    return {
        "status": "success",
        "data": {
            "name": name,
            "gender": gender,
            "probability": probability,
            "sample_size": sample_size,
            "is_confident": is_confident,
            "processed_at": processed_at
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

