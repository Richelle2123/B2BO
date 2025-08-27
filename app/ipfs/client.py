import httpx, hashlib
from app.config import settings

async def add_file(name: str, content: bytes) -> str:
    if settings.DEMO_MODE:
        # Make a deterministic fake CID (sha256) for demo
        return hashlib.sha256(content).hexdigest()[:46]
    url = f"{settings.IPFS_API_URL}/api/v0/add"
    files = {'file': (name, content)}
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, files=files)
        r.raise_for_status()
        return r.json()['Hash']
