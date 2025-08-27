from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime

Role = Literal["buyer", "supplier", "auditor", "admin"]

class LoginDemoReq(BaseModel):
    address: str = Field(description="Wallet address-like identifier")
    desired_role: Role = "buyer"

class LoginReq(BaseModel):
    address: str
    signature: str
    nonce: str
    desired_role: Role = "buyer"

class POCreateResp(BaseModel):
    id: str
    cid: str

class InvoiceUploadResp(BaseModel):
    id: str
    cid: str
    ai_score: float
    ai_flag: bool

class PushEthReq(BaseModel):
    invoice_id: str
