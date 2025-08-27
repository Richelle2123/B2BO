import os
from dotenv import load_dotenv
load_dotenv()

def _bool(x: str | None, default=False):
    if x is None: return default
    return x.strip().lower() in ("1","true","yes","y","on")

class Settings:
    DEMO_MODE = _bool(os.getenv("DEMO_MODE","1"), True)
    MONGO_URI = os.getenv("MONGO_URI", "").strip()
    MONGO_DB = os.getenv("MONGO_DB", "b2b_fraud_demo")
    JWT_SECRET = os.getenv("JWT_SECRET", "devsecret")
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173")

    IPFS_API_URL = os.getenv("IPFS_API_URL", "http://localhost:5001")
    IPFS_GATEWAY_URL = os.getenv("IPFS_GATEWAY_URL", "http://localhost:8080")

    FABRIC_GATEWAY_BASE = os.getenv("FABRIC_GATEWAY_BASE", "http://localhost:7059")

    ETH_HTTP = os.getenv("ETH_HTTP", "http://127.0.0.1:8545")
    ETH_CHAIN_ID = int(os.getenv("ETH_CHAIN_ID", "31337"))
    WALLET_PRIVATE_KEY = os.getenv("WALLET_PRIVATE_KEY", "")
    INVOICE_REGISTRY_ADDRESS = os.getenv("INVOICE_REGISTRY_ADDRESS", "")

settings = Settings()
