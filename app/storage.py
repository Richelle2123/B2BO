from __future__ import annotations
import uuid, datetime
from typing import Any, Dict, List, Optional
from .config import settings

# Try Mongo only if URI provided
_USE_MONGO = bool(settings.MONGO_URI)

if _USE_MONGO:
    from motor.motor_asyncio import AsyncIOMotorClient
    _client = AsyncIOMotorClient(settings.MONGO_URI)
    _db = _client[settings.MONGO_DB]
    users = _db['users']
    pos = _db['purchase_orders']
    invoices = _db['invoices']
    alerts = _db['alerts']

    # Simple pass-through helpers
    async def user_upsert(address: str, role: str):
        await users.update_one({"address": address}, {"$set": {"address": address, "role": role}}, upsert=True)

    async def user_get(address: str):
        return await users.find_one({"address": address})

    async def po_insert(doc: Dict[str, Any]) -> str:
        res = await pos.insert_one(doc)
        return str(res.inserted_id)

    async def invoice_insert(doc: Dict[str, Any]) -> str:
        res = await invoices.insert_one(doc)
        return str(res.inserted_id)

    async def invoice_find_one(filter: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        return await invoices.find_one(filter)

    async def invoice_update_one(filter: Dict[str, Any], update: Dict[str, Any]):
        await invoices.update_one(filter, update)

    async def invoices_list(limit: int = 50) -> List[Dict[str, Any]]:
        out = []
        cursor = invoices.find().sort("created_at", -1).limit(limit)
        async for i in cursor:
            i["id"] = str(i["_id"])
            del i["_id"]
            out.append(i)
        return out

    async def alert_insert(doc: Dict[str, Any]):
        await alerts.insert_one(doc)

    async def alerts_list(limit: int = 50) -> List[Dict[str, Any]]:
        out = []
        cursor = alerts.find().sort("created_at", -1).limit(limit)
        async for a in cursor:
            a["id"] = str(a["_id"])
            del a["_id"]
            out.append(a)
        return out

else:
    # In-memory fallback for demos
    _users: Dict[str, Dict[str, Any]] = {}
    _pos: Dict[str, Dict[str, Any]] = {}
    _invoices: Dict[str, Dict[str, Any]] = {}
    _alerts: Dict[str, Dict[str, Any]] = {}

    async def user_upsert(address: str, role: str):
        _users[address] = {"address": address, "role": role}

    async def user_get(address: str):
        return _users.get(address)

    async def po_insert(doc: Dict[str, Any]) -> str:
        _id = str(uuid.uuid4())
        doc["id"] = _id
        _pos[_id] = doc
        return _id

    async def invoice_insert(doc: Dict[str, Any]) -> str:
        _id = str(uuid.uuid4())
        doc["id"] = _id
        _invoices[_id] = doc
        return _id

    async def invoice_find_one(filter: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if "id" in filter:
            return _invoices.get(filter["id"])
        # rudimentary filter
        for inv in _invoices.values():
            ok = True
            for k, v in filter.items():
                if inv.get(k) != v:
                    ok = False; break
            if ok: return inv
        return None

    async def invoice_update_one(filter: Dict[str, Any], update: Dict[str, Any]):
        inv = await invoice_find_one(filter)
        if inv:
            if "$set" in update:
                inv.update(update["$set"])

    async def invoices_list(limit: int = 50) -> List[Dict[str, Any]]:
        out = list(_invoices.values())
        out.sort(key=lambda x: x.get("created_at"), reverse=True)
        return out[:limit]

    async def alert_insert(doc: Dict[str, Any]):
        _alerts[str(uuid.uuid4())] = doc

    async def alerts_list(limit: int = 50) -> List[Dict[str, Any]]:
        out = list(_alerts.values())
        out.sort(key=lambda x: x.get("created_at"), reverse=True)
        return out[:limit]
