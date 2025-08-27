# backend-demo/app/eth/web3_client.py
from ..config import settings
import uuid

def record_on_chain(ipfs_cid: str, supplier: str, amount: int) -> str:
    # In demo mode, return a fake tx hash and avoid importing web3 entirely.
    if settings.DEMO_MODE:
        return "0x" + uuid.uuid4().hex * 2  # 64 hex chars

    # Only import web3 if we really need it (non-demo).
    from web3 import Web3
    from eth_account import Account

    w3 = Web3(Web3.HTTPProvider(settings.ETH_HTTP))
    assert settings.INVOICE_REGISTRY_ADDRESS, "Set INVOICE_REGISTRY_ADDRESS"
    acct = Account.from_key(settings.WALLET_PRIVATE_KEY)

    abi = [{
      "inputs":[
        {"internalType":"bytes32","name":"cidHash","type":"bytes32"},
        {"internalType":"address","name":"supplier","type":"address"},
        {"internalType":"uint256","name":"amount","type":"uint256"}],
      "name":"recordInvoice",
      "outputs":[{"internalType":"uint256","name":"id","type":"uint256"}],
      "stateMutability":"nonpayable","type":"function"
    }]
    contract = w3.eth.contract(address=Web3.to_checksum_address(settings.INVOICE_REGISTRY_ADDRESS), abi=abi)
    cid_hash = w3.keccak(text=ipfs_cid)
    tx = contract.functions.recordInvoice(cid_hash, Web3.to_checksum_address(supplier), amount).build_transaction({
        "from": acct.address,
        "nonce": w3.eth.get_transaction_count(acct.address),
        "chainId": settings.ETH_CHAIN_ID
    })
    signed = acct.sign_transaction(tx)
    tx_hash = w3.eth.send_raw_transaction(signed.rawTransaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    return receipt.transactionHash.hex()
