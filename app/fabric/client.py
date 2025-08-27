import httpx, uuid
from ..config import settings

async def fabric_create_invoice(invoice_id: str, po_id: str, amount: float, supplier: str) -> str:
    if settings.DEMO_MODE:
        return "FABRIC_TX_DEMO_" + uuid.uuid4().hex[:16]
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(f"{settings.FABRIC_GATEWAY_BASE}/invoices", json={
            "invoiceId": invoice_id, "poId": po_id, "amount": amount, "supplier": supplier
        })
        r.raise_for_status()
        return r.json().get("txId","")
