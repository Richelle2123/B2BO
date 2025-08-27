from fastapi import APIRouter
from pydantic import BaseModel
from .model import MODEL

router = APIRouter(prefix="/ai", tags=["ai"])

class AIScoreReq(BaseModel):
    amount: float
    supplier_risk: float = 0.5
    items_count: int = 1
    historic_disputes: int = 0
    time_delta_days: int = 5

@router.post("/score")
def score(req: AIScoreReq):
    features = [
        req.amount / 10000.0,
        req.supplier_risk,
        req.items_count / 100.0,
        req.historic_disputes / 10.0,
        req.time_delta_days / 365.0,
        0.12, 0.05, 0.33
    ]
    s = MODEL.predict_score(features)
    return {"score": s, "model_auc": MODEL.auc}
