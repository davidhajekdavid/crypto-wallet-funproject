import hashlib
from js import JSON, Object, Uint32Array, crypto, document, fetch
from pyodide.ffi import create_proxy, to_js

EVENT_PROXIES = []

def element(selector):
    return document.querySelector(selector)

async def _start_scanner(event=None):
    options = to_js({"method": "POST"}, dict_converter=Object.fromEntries)
    await fetch("/api/start-scanner", options)

def start_scanner(event=None):
    import asyncio
    asyncio.ensure_future(_start_scanner(event))

async def _stop_scanner(event=None):
    options = to_js({"method": "POST"}, dict_converter=Object.fromEntries)
    await fetch("/api/stop-scanner", options)

def stop_scanner(event=None):
    import asyncio
    asyncio.ensure_future(_stop_scanner(event))

async def update_stats_loop():
    import asyncio
    while True:
        try:
            resp = await fetch("/api/scanner-stats")
            data = await resp.json()
            data_py = data.to_py()
            
            is_active = data_py.get("active", False)
            indicator = element("#scanner-status-indicator")
            
            if is_active:
                indicator.textContent = "SYSTEM ONLINE & SCANNING"
                indicator.classList.add("active")
                element("#start-scanner-button").disabled = True
                element("#stop-scanner-button").disabled = False
            else:
                indicator.textContent = "SYSTEM OFFLINE"
                indicator.classList.remove("active")
                element("#start-scanner-button").disabled = False
                element("#stop-scanner-button").disabled = True
            
            element("#stat-checked").textContent = str(data_py.get("checked", 0))
            element("#stat-speed").textContent = str(data_py.get("speed", 0))
            
            # Render Live Feed
            recent = data_py.get("recent", [])
            feed_el = element("#live-feed")
            if recent and is_active:
                feed_html = []
                for item in reversed(recent):
                    addr = item.get("address", "")
                    
                    if item.get("hit"):
                        feed_html.append(f'<div class="feed-item hit"><span>[HIT] {addr}</span><span>0x0</span></div>')
                    else:
                        feed_html.append(f'<div class="feed-item"><span>[CHK] {addr}</span><span class="address-hash">EMPTY</span></div>')
                feed_el.innerHTML = "".join(feed_html)
            elif not is_active and not recent:
                feed_el.innerHTML = '<div style="color: var(--muted); text-align: center; margin-top: 40px;">Waiting for scanner initialization...</div>'
            
            # Render Hits
            hits = data_py.get("hits", [])
            hits_el = element("#scanner-hits")
            if hits:
                lines = []
                for h in reversed(hits):
                    addr = h.get('address')
                    lines.append(f"TARGET ACQUIRED: {addr}\nSEED: {h.get('mnemonic')}\n{'-'*40}")
                hits_el.textContent = "\n".join(lines)
            else:
                hits_el.textContent = "No hits recorded in current session."
                
        except Exception as e:
            pass
        await asyncio.sleep(0.5)  # Fast updates for UI

import asyncio
asyncio.ensure_future(update_stats_loop())

def bind_events():
    start_scanner_btn = element("#start-scanner-button")
    stop_scanner_btn = element("#stop-scanner-button")
    
    start_scanner_proxy = create_proxy(start_scanner)
    stop_scanner_proxy = create_proxy(stop_scanner)

    EVENT_PROXIES.extend([start_scanner_proxy, stop_scanner_proxy])

    if start_scanner_btn:
        start_scanner_btn.addEventListener("click", start_scanner_proxy)
        start_scanner_btn.disabled = False
    if stop_scanner_btn:
        stop_scanner_btn.addEventListener("click", stop_scanner_proxy)

bind_events()
