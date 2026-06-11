import urllib.request, json, time

t = time.time()
req = urllib.request.Request(
    "http://127.0.0.1:8001/api/check-mnemonic",
    data=json.dumps({"mnemonic": "abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about"}).encode(),
    headers={"Content-Type": "application/json"},
)
try:
    resp = urllib.request.urlopen(req)
    d = json.loads(resp.read())
    elapsed = time.time() - t
    print(f"Time: {elapsed:.2f}s")
    print(f"Active: {d['active']}")
    print(f"Total nonce: {d['totalNonce']}")
    print(f"Balance chains scanned: {len(d['chains'])}")
except urllib.error.HTTPError as e:
    print(f"Error {e.code}: {e.read().decode()}")
