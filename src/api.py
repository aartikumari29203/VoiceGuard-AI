from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ValidationError
from typing import List

from src.risk_engine import calculate_risk
from src.database import init_db, save_report, get_reports

app = FastAPI(
    title="VoiceGuard AI",
    description="Safety and invariant verification for voice agents",
    version="1.0.0"
)

init_db()


class Message(BaseModel):
    speaker: str
    text: str


class CallRequest(BaseModel):
    call_id: str = Field(min_length=1)
    conversation: List[Message]


class BatchRequest(BaseModel):
    calls: List[dict]


@app.get("/health")
def health():
    return {"status": "healthy", "project": "VoiceGuard AI"}


@app.post("/analyze")
def analyze_call(request: CallRequest):
    conversation = [
        message.model_dump()
        for message in request.conversation
    ]

    result = calculate_risk(conversation)
    stored = save_report(request.call_id, result)

    return {
        "call_id": request.call_id,
        "stored": stored,
        **result
    }


@app.post("/analyze/batch")
def analyze_batch(request: BatchRequest):
    results = []

    for call in request.calls:
        try:
            validated = CallRequest.model_validate(call)

            conversation = [
                message.model_dump()
                for message in validated.conversation
            ]

            result = calculate_risk(conversation)
            stored = save_report(validated.call_id, result)

            results.append({
                "call_id": validated.call_id,
                "stored": stored,
                **result
            })

        except (ValidationError, ValueError) as error:
            results.append({
                "error": str(error),
                "input": call
            })

    return {
        "total_calls": len(request.calls),
        "processed": sum("error" not in item for item in results),
        "failed": sum("error" in item for item in results),
        "results": results
    }


@app.get("/reports")
def reports(limit: int = 100):
    if limit < 1 or limit > 1000:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 1000"
        )

    return {"reports": get_reports(limit)}