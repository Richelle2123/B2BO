from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from datetime import datetime
from .deps import get_current_user
from .ipfs.client import add_file
from .ai.model import MODEL
from .fabric.client import fabric_create_invoice
from .eth.web3_client import record_on_chain
from .storage import (
    po_insert, invoice_insert, invoice_find_one,
    invoice_update_one, invoices_list, alert_insert, alerts_list
)
from .models import InvoiceUploadResp, POCreateResp, PushEthReq

api = APIRouter(prefix="/api")

@api.post("/po/upload", response_model=POCreateResp, tags=["po"])
async def upload_po(
    title: str = Form(..., description="PO title"),
    amount: float = Form(..., description="PO amount"),
    file: UploadFile = File(..., description="PO document"),
    user=Depends(get_current_user)
):
    if user["role"] not in ("buyer","admin"):
        raise HTTPException(status_code=403, detail="Only buyers/admins can upload POs")

    content = await file.read()
    cid = await add_file(file.filename, content)
    po_id = await po_insert({
        "title": title, "amount": amount, "file_cid": cid,
        "created_at": datetime.utcnow(), "owner": user["address"]
    })
    return {"id": po_id, "cid": cid}

@api.post("/invoice/upload", response_model=InvoiceUploadResp, tags=["invoice"])
async def upload_invoice(
    po_id: str = Form(..., description="Related PO id"),
    amount: float = Form(..., description="Invoice amount"),
    supplier_address: str = Form(..., description="Supplier wallet/address"),
    file: UploadFile = File(..., description="Invoice PDF/Doc"),
    user=Depends(get_current_user)
):
    if user["role"] not in ("supplier","admin"):
        raise HTTPException(status_code=403, detail="Only suppliers/admins can upload invoices")

    content = await file.read()
    cid = await add_file(file.filename, content)

    # ---- AI score (no __wrapped__) ----
    features = [
        amount / 10000.0,
        0.5,          # supplier_risk
        1 / 100.0,    # items_count
        0 / 10.0,     # historic_disputes
        5 / 365.0,    # time_delta_days
        0.12, 0.05, 0.33
    ]
    ai_score = float(MODEL.predict_score(features))
    ai_flag = ai_score >= 0.7

    inv_id = await invoice_insert({
        "po_id": po_id, "amount": amount, "file_cid": cid,
        "supplier_address": supplier_address, "created_at": datetime.utcnow(),
        "ai_score": ai_score, "ai_flag": ai_flag,
        "fabric_tx_id": None, "eth_tx_hash": None
    })

    if not ai_flag:
        try:
            fabric_tx = await fabric_create_invoice(inv_id, po_id, amount, supplier_address)
            await invoice_update_one({"id": inv_id}, {"$set": {"fabric_tx_id": fabric_tx}})
        except Exception as e:
            await alert_insert({"invoice_id": inv_id, "type": "FABRIC_ERROR", "message": str(e), "created_at": datetime.utcnow()})
    else:
        await alert_insert({"invoice_id": inv_id, "type": "AI_FLAG", "score": ai_score, "created_at": datetime.utcnow()})

    return {"id": inv_id, "cid": cid, "ai_score": ai_score, "ai_flag": ai_flag}

@api.post("/invoice/push-ethereum", tags=["invoice"])
async def push_ethereum(req: PushEthReq, user=Depends(get_current_user)):
    if user["role"] not in ("buyer","admin"):
        raise HTTPException(status_code=403, detail="Only buyers/admins can push to Ethereum")
    inv = await invoice_find_one({"id": req.invoice_id})
    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")
    if inv.get("ai_flag"):
        raise HTTPException(status_code=400, detail="Invoice flagged by AI; cannot push")
    tx_hash = record_on_chain(inv["file_cid"], inv["supplier_address"], int(inv["amount"] * 100))
    await invoice_update_one({"id": req.invoice_id}, {"$set": {"eth_tx_hash": tx_hash}})
    return {"tx_hash": tx_hash}

@api.get("/invoices", tags=["invoice"])
async def list_invoices(user=Depends(get_current_user)):
    return await invoices_list(50)

@api.get("/alerts", tags=["alerts"])
async def list_alerts(user=Depends(get_current_user)):
    return await alerts_list(50)
