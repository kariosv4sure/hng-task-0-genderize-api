# Genderize API — HNG Stage 0

A simple API that takes a name and guesses the gender using Genderize.io. Built with FastAPI. Deployed on Railway.

## Endpoint

GET /api/classify?name={name}

## Example

Request: GET /api/classify?name=john

Response:
{
  "status": "success",
  "data": {
    "name": "john",
    "gender": "male",
    "probability": 0.99,
    "sample_size": 1234,
    "is_confident": true,
    "processed_at": "2026-04-10T14:30:00Z"
  }
}

## Error Responses

Missing name or empty name returns 400 with message "Missing name parameter" or "Name parameter cannot be empty". If name is not a string, returns 422 with message "Name must be a string". When Genderize returns no prediction (gender null or count zero), returns 200 with status error and message "No prediction available for the provided name". External API timeout returns 503, API error returns 502, and any other failure returns 500.

## Confidence Logic

is_confident is true only when probability is greater than or equal to 0.7 AND sample_size is greater than or equal to 100. Both conditions must pass. If either fails, is_confident is false.

## Local Setup

pip install -r requirements.txt
uvicorn main:app --reload

## Stack

Python with FastAPI, Uvicorn, and HTTPX.

## Deployment

Deployed on Railway. Build command is pip install -r requirements.txt. Start command is uvicorn main:app --host 0.0.0.0 --port $PORT.

Collins | Backend Dev
