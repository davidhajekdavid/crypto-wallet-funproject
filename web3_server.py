import json
import mimetypes
from concurrent.futures import ThreadPoolExecutor, as_completed
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from eth_account import Account
from web3 import Web3

Account.enable_unaudited_hdwallet_features()


HOST = "127.0.0.1"
PORT = 8001
ROOT = Path(__file__).resolve().parent

# balanceOf(address) function selector
BALANCE_OF = "0x70a08231"

CHAINS = [
    {
        "name": "Ethereum",
        "rpcs": [
            "https://ethereum-rpc.publicnode.com",
            "https://rpc.ankr.com/eth",
            "https://1rpc.io/eth",
            "https://eth.llamarpc.com",
            "https://cloudflare-eth.com"
        ],
        "native": "ETH",
        "tokens": [
            {"symbol": "USDT",  "address": "0xdAC17F958D2ee523a2206206994597C13D831ec7", "decimals": 6},
            {"symbol": "USDC",  "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", "decimals": 6},
            {"symbol": "DAI",   "address": "0x6B175474E89094C44Da98b954EedeAC495271d0F", "decimals": 18},
            {"symbol": "WBTC",  "address": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599", "decimals": 8},
            {"symbol": "WETH",  "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2", "decimals": 18},
            {"symbol": "LINK",  "address": "0x514910771AF9Ca656af840dff83E8264EcF986CA", "decimals": 18},
            {"symbol": "UNI",   "address": "0x1f9840a85d5aF5bf1D1762F925BDADdC4201F984", "decimals": 18},
            {"symbol": "SHIB",  "address": "0x95aD61b0a150d79219dCF64E1E6Cc01f0B64C4cE", "decimals": 18},
            {"symbol": "PEPE",  "address": "0x6982508145454Ce325dDbE47a25d4ec3d2311933", "decimals": 18},
        ],
    },
    {
        "name": "BSC",
        "rpcs": [
            "https://bsc-rpc.publicnode.com",
            "https://rpc.ankr.com/bsc",
            "https://1rpc.io/bnb",
            "https://binance.llamarpc.com",
            "https://bsc-dataseed1.binance.org"
        ],
        "native": "BNB",
        "tokens": [
            {"symbol": "USDT",  "address": "0x55d398326f99059fF775485246999027B3197955", "decimals": 18},
            {"symbol": "USDC",  "address": "0x8AC76a51cc950d9822D68b83fE1Ad97B32Cd580d", "decimals": 18},
            {"symbol": "BUSD",  "address": "0xe9e7CEA3DedcA5984780Bafc599bD69ADd087D56", "decimals": 18},
        ],
    },
    {
        "name": "Polygon",
        "rpcs": [
            "https://polygon-bor-rpc.publicnode.com",
            "https://rpc.ankr.com/polygon",
            "https://1rpc.io/matic",
            "https://polygon.llamarpc.com"
        ],
        "native": "POL",
        "tokens": [
            {"symbol": "USDT",  "address": "0xc2132D05D31c914a87C6611C10748AEb04B58e8F", "decimals": 6},
            {"symbol": "USDC",  "address": "0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359", "decimals": 6},
            {"symbol": "WETH",  "address": "0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619", "decimals": 18},
        ],
    },
    {
        "name": "Arbitrum",
        "rpcs": [
            "https://arbitrum-one-rpc.publicnode.com",
            "https://rpc.ankr.com/arbitrum",
            "https://1rpc.io/arb"
        ],
        "native": "ETH",
        "tokens": [
            {"symbol": "USDT",  "address": "0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9", "decimals": 6},
            {"symbol": "USDC",  "address": "0xaf88d065e77c8cC2239327C5EDb3A432268e5831", "decimals": 6},
            {"symbol": "ARB",   "address": "0x912CE59144191C1204E64559FE8253a0e49E6548", "decimals": 18},
        ],
    },
    {
        "name": "Optimism",
        "rpcs": [
            "https://optimism-rpc.publicnode.com",
            "https://rpc.ankr.com/optimism",
            "https://1rpc.io/op"
        ],
        "native": "ETH",
        "tokens": [
            {"symbol": "USDT",  "address": "0x94b008aA00579c1307B0EF2c499aD98a8ce58e58", "decimals": 6},
            {"symbol": "USDC",  "address": "0x0b2C639c533813f4Aa9D7837CAf62653d097Ff85", "decimals": 6},
            {"symbol": "OP",    "address": "0x4200000000000000000000000000000000000042", "decimals": 18},
        ],
    },
    {
        "name": "Avalanche",
        "rpcs": [
            "https://avalanche-c-chain-rpc.publicnode.com",
            "https://rpc.ankr.com/avalanche",
            "https://1rpc.io/avax/c"
        ],
        "native": "AVAX",
        "tokens": [
            {"symbol": "USDT",  "address": "0x9702230A8Ea53601f5cD2dc00fDBc13d4dF4A8c7", "decimals": 6},
            {"symbol": "USDC",  "address": "0xB97EF9Ef8734C71904D8002F8b6Bc66Dd9c48a6E", "decimals": 6},
        ],
    },
    {
        "name": "Base",
        "rpcs": [
            "https://base-rpc.publicnode.com",
            "https://1rpc.io/base"
        ],
        "native": "ETH",
        "tokens": [
            {"symbol": "USDC",  "address": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913", "decimals": 6},
        ],
    },
]

import random
# Pre-build Web3 instances for each chain (using primary node for the static w3 fallback)
_chain_providers = {}
for _chain in CHAINS:
    # Use the first RPC as the fallback web3 provider for the chain
    _chain_providers[_chain["name"]] = Web3(
        Web3.HTTPProvider(_chain["rpcs"][0], request_kwargs={"timeout": 15})
    )

# Keep primary Ethereum provider for legacy endpoints
w3 = _chain_providers["Ethereum"]


def _build_balance_of_data(wallet_address):
    """Build calldata for ERC-20 balanceOf(address)."""
    raw = wallet_address.lower().replace("0x", "")
    return BALANCE_OF + raw.zfill(64)


def _check_chain(chain_cfg, address):
    """Check native + token balances on a single chain. Returns a dict."""
    chain_name = chain_cfg["name"]
    provider = _chain_providers[chain_name]
    result = {"chain": chain_name, "native": chain_cfg["native"], "tokens": []}

    try:
        wei = provider.eth.get_balance(address)
        result["nativeBalance"] = str(provider.from_wei(wei, "ether"))
        result["nativeWei"] = str(wei)
    except Exception as e:
        result["nativeBalance"] = "error"
        result["nativeError"] = str(e)

    call_data = _build_balance_of_data(address)
    for token in chain_cfg.get("tokens", []):
        tok_result = {"symbol": token["symbol"], "contract": token["address"]}
        try:
            raw = provider.eth.call({"to": token["address"], "data": call_data})
            raw_balance = int(raw.hex(), 16)
            human = raw_balance / (10 ** token["decimals"])
            tok_result["balance"] = str(human)
            tok_result["rawBalance"] = str(raw_balance)
        except Exception as e:
            tok_result["balance"] = "error"
            tok_result["error"] = str(e)
        result["tokens"].append(tok_result)

    return result


def _check_nonce(chain_cfg, address):
    """Fast check: just get transaction count (nonce) for an address using raw HTTP to avoid Web3 overhead."""
    import urllib.request
    import json
    import time
    import random
    
    chain_name = chain_cfg["name"]
    rpc_urls = chain_cfg["rpcs"]
    
    max_retries = 3
    for attempt in range(max_retries):
        rpc_url = random.choice(rpc_urls)
        try:
            req = urllib.request.Request(
                rpc_url,
                data=json.dumps({
                    "jsonrpc": "2.0",
                    "method": "eth_getTransactionCount",
                    "params": [address, "latest"],
                    "id": 1
                }).encode(),
                headers={"Content-Type": "application/json", "User-Agent": "SecureTracker/1.0"}
            )
            # Fast timeout so dead nodes fail instantly
            resp = urllib.request.urlopen(req, timeout=1.5)
            data = json.loads(resp.read().decode())
            
            # Web3 nonce returns as hex string like "0x1a"
            if "error" in data:
                raise Exception(f"RPC Error: {data['error']}")
                
            nonce_hex = data.get("result", "0x0")
            nonce = int(nonce_hex, 16)
            
            return {"chain": chain_name, "nonce": nonce}
        except Exception as e:
            if attempt == max_retries - 1:
                return {"chain": chain_name, "nonce": 0, "error": str(e)}
            # Only backoff if it's a 429 Too Many Requests, otherwise retry instantly
            if "429" in str(e):
                time.sleep(1 * (attempt + 1))


def json_response(handler, status, payload):
    body = json.dumps(payload, indent=2).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Access-Control-Allow-Origin", "*")
    handler.send_header("Access-Control-Allow-Headers", "Content-Type")
    handler.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
    handler.end_headers()
    handler.wfile.write(body)


def read_json(handler):
    length = int(handler.headers.get("Content-Length", "0"))
    if length == 0:
        return {}
    return json.loads(handler.rfile.read(length).decode("utf-8"))


def normalize_address(address):
    if not address or not Web3.is_address(address):
        raise ValueError("Expected a valid Ethereum address.")
    return Web3.to_checksum_address(address)


import time
import threading
from collections import deque

# Global Scanner State
scanner_active = False
scanner_thread = None
scanner_stats = {
    "checked": 0,
    "active_found": 0,
    "start_time": 0,
    "hits": [],
    "recent_checks": deque(maxlen=50)
}

def save_hit(hit_data):
    """Save a hit to the local hits.json file."""
    hits_file = ROOT / "hits.json"
    existing = []
    if hits_file.exists():
        try:
            with open(hits_file, "r") as f:
                existing = json.load(f)
        except Exception:
            pass
    existing.append(hit_data)
    with open(hits_file, "w") as f:
        json.dump(existing, f, indent=2)

def _scanner_worker():
    """Generates a random mnemonic and does a fast check. Returns hit data if active."""
    acct, mnemonic = Account.create_with_mnemonic()
    address = acct.address
    
    # Phase 1: Fast Nonce Check (Sequential per worker to avoid thread explosion)
    nonce_results = {}
    for chain in CHAINS:
        res = _check_nonce(chain, address)
        nonce_results[res["chain"]] = res["nonce"]
            
    total_nonce = sum(nonce_results.values())
    if total_nonce == 0:
        return {"hit": False, "address": address, "data": None}  # No activity
        
    # Phase 2: Full balance check
    active_chains = [c for c in CHAINS if nonce_results.get(c["name"], 0) > 0]
    chain_results = []
    for chain in active_chains:
        try:
            res = _check_chain(chain, address)
            res["nonce"] = nonce_results.get(res["chain"], 0)
            chain_results.append(res)
        except Exception:
            pass
                
    hit_data = {
        "mnemonic": mnemonic,
        "address": address,
        "totalNonce": total_nonce,
        "chains": chain_results,
        "timestamp": time.time()
    }
    return {"hit": True, "address": address, "data": hit_data}

def scanner_loop():
    """Infinite loop that dispatches workers."""
    global scanner_stats, scanner_active
    
    workers = 200
    
    # Use specified workers for high throughput
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = set()
        
        # Initial batch
        for _ in range(workers):
            futures.add(pool.submit(_scanner_worker))
            
        from concurrent.futures import wait, FIRST_COMPLETED
        while scanner_active:
            # Wait for at least one future to complete
            done, not_done = wait(futures, return_when=FIRST_COMPLETED, timeout=0.1)
            futures = not_done
            
            for future in done:
                try:
                    scanner_stats["checked"] += 1
                    result = future.result()
                    
                    if result:
                        address = result["address"]
                        is_hit = result["hit"]
                        
                        # Add to recent feed
                        scanner_stats["recent_checks"].append({
                            "address": address,
                            "hit": is_hit
                        })
                        
                        if is_hit:
                            hit_data = result["data"]
                            scanner_stats["active_found"] += 1
                            scanner_stats["hits"].append(hit_data)
                            save_hit(hit_data)
                except Exception as e:
                    pass
                # Submit a new job to keep the pool full
                if scanner_active:
                    futures.add(pool.submit(_scanner_worker))

class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        parsed = urlparse(path)
        clean_path = parsed.path.lstrip("/") or "index.html"
        return str(ROOT / clean_path)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()

    def do_GET(self):
        global scanner_active, scanner_stats
        parsed = urlparse(self.path)

        if parsed.path == "/api/scanner-stats":
            elapsed = time.time() - scanner_stats.get("start_time", time.time())
            speed = 0
            if elapsed > 0 and scanner_active:
                speed = scanner_stats["checked"] / elapsed
            
            payload = {
                "active": scanner_active,
                "checked": scanner_stats["checked"],
                "activeFound": scanner_stats["active_found"],
                "speed": round(speed, 2),
                "hits": scanner_stats["hits"],
                "recent": list(scanner_stats["recent_checks"])
            }
            json_response(self, 200, payload)
            return

        if parsed.path == "/api/status":

            try:
                connected = w3.is_connected()
                chain_id = w3.eth.chain_id if connected else None
                json_response(
                    self,
                    200,
                    {
                        "connected": connected,
                        "chainId": chain_id,
                        "rpcUrl": RPC_URL,
                    },
                )
            except Exception as error:
                json_response(self, 500, {"error": str(error), "rpcUrl": RPC_URL})
            return

        if parsed.path == "/api/latest-block":
            try:
                block = w3.eth.get_block("latest")
                json_response(
                    self,
                    200,
                    {
                        "number": block.number,
                        "hash": block.hash.hex(),
                        "timestamp": block.timestamp,
                        "transactionCount": len(block.transactions),
                    },
                )
            except Exception as error:
                json_response(self, 500, {"error": str(error)})
            return

        super().do_GET()

    def do_POST(self):
        global scanner_active, scanner_thread, scanner_stats
        parsed = urlparse(self.path)
        print(f"[POST] {parsed.path}")

        if parsed.path == "/api/start-scanner":
            if not scanner_active:
                scanner_active = True
                scanner_stats["start_time"] = time.time()
                scanner_thread = threading.Thread(target=scanner_loop, daemon=True)
                scanner_thread.start()
            json_response(self, 200, {"status": "started"})
            return

        if parsed.path == "/api/stop-scanner":
            scanner_active = False
            json_response(self, 200, {"status": "stopped"})
            return

        try:
            payload = read_json(self)

            if parsed.path == "/api/balance":
                address = normalize_address(payload.get("address"))
                wei = w3.eth.get_balance(address)
                json_response(
                    self,
                    200,
                    {
                        "address": address,
                        "wei": str(wei),
                        "eth": str(w3.from_wei(wei, "ether")),
                    },
                )
                return

            if parsed.path == "/api/read-contract":
                to_address = normalize_address(payload.get("to"))
                call_data = payload.get("data", "")
                if not isinstance(call_data, str) or not call_data.startswith("0x"):
                    raise ValueError("Call data must be a 0x-prefixed hex string.")
                result = w3.eth.call({"to": to_address, "data": call_data})
                json_response(self, 200, {"result": result.hex()})
                return

            if parsed.path == "/api/send-signed-transaction":
                raw_tx = payload.get("rawTransaction", "")
                if not isinstance(raw_tx, str) or not raw_tx.startswith("0x"):
                    raise ValueError("Raw transaction must be a 0x-prefixed signed transaction.")
                tx_hash = w3.eth.send_raw_transaction(raw_tx)
                json_response(self, 200, {"transactionHash": tx_hash.hex()})
                return

            if parsed.path == "/api/check-mnemonic":
                mnemonic = payload.get("mnemonic", "").strip()
                if not mnemonic:
                    raise ValueError("Mnemonic phrase is required.")
                words = mnemonic.split()
                if len(words) != 12:
                    raise ValueError(f"Expected 12 words, got {len(words)}.")

                acct = Account.from_mnemonic(mnemonic)
                address = acct.address

                # Phase 1: fast nonce check on all chains
                nonce_results = {}
                with ThreadPoolExecutor(max_workers=len(CHAINS)) as pool:
                    futures = {
                        pool.submit(_check_nonce, chain, address): chain["name"]
                        for chain in CHAINS
                    }
                    for future in as_completed(futures):
                        result = future.result()
                        nonce_results[result["chain"]] = result["nonce"]

                active_chains = [
                    c for c in CHAINS if nonce_results.get(c["name"], 0) > 0
                ]
                total_nonce = sum(nonce_results.values())

                # If no activity anywhere, return early
                if total_nonce == 0:
                    chain_order = {c["name"]: i for i, c in enumerate(CHAINS)}
                    nonce_summary = [
                        {"chain": c["name"], "native": c["native"], "nonce": 0}
                        for c in CHAINS
                    ]
                    json_response(
                        self,
                        200,
                        {
                            "address": address,
                            "active": False,
                            "totalNonce": 0,
                            "nonces": nonce_summary,
                            "chains": [],
                        },
                    )
                    return

                # Phase 2: full balance scan only on active chains
                chain_results = []
                with ThreadPoolExecutor(max_workers=len(active_chains)) as pool:
                    futures = {
                        pool.submit(_check_chain, chain, address): chain["name"]
                        for chain in active_chains
                    }
                    for future in as_completed(futures):
                        try:
                            chain_results.append(future.result())
                        except Exception as e:
                            chain_results.append({
                                "chain": futures[future],
                                "error": str(e),
                            })

                chain_order = {c["name"]: i for i, c in enumerate(CHAINS)}
                chain_results.sort(key=lambda r: chain_order.get(r["chain"], 99))

                # Add nonce info to each result
                for cr in chain_results:
                    cr["nonce"] = nonce_results.get(cr["chain"], 0)

                json_response(
                    self,
                    200,
                    {
                        "address": address,
                        "active": True,
                        "totalNonce": total_nonce,
                        "activeChains": [c["name"] for c in active_chains],
                        "chains": chain_results,
                    },
                )
                return

            json_response(self, 404, {"error": "Unknown API endpoint."})
        except Exception as error:
            json_response(self, 400, {"error": str(error)})


if __name__ == "__main__":
    mimetypes.add_type("text/javascript", ".js")
    ThreadingHTTPServer.allow_reuse_address = True
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"Serving Secure Tracker with Web3 on http://{HOST}:{PORT}")
    print(f"Chains: {', '.join(c['name'] for c in CHAINS)}")
    server.serve_forever()
