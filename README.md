# Secure Tracker

Tento projekt je nástroj pro sledování a kontrolu seed frází a zůstatků na různých EVM blockchainech (Ethereum, BSC, Polygon, Arbitrum, Optimism, Avalanche, Base).

## Požadavky

- Python 3.8 a novější.
- Závislosti: `web3` a `eth_account`.

Můžete je nainstalovat pomocí pip:
```bash
pip install web3 eth-account
```

## Jak spustit projekt

1. Otevřete terminál (příkazový řádek) a přejděte do složky s tímto projektem.
2. Spusťte hlavní backendový server pomocí Pythonu:
```bash
python web3_server.py
```
3. Server by se měl spustit a v konzoli uvidíte zprávu: `Serving Secure Tracker with Web3 on http://127.0.0.1:8001`
4. Nyní otevřete svůj webový prohlížeč (např. Chrome, Firefox, Edge) a do adresního řádku zadejte:
```
http://127.0.0.1:8001
```
5. Zobrazí se Vám uživatelské rozhraní aplikace, které pro svůj chod využívá PyScript a komunikuje s Vaším lokálním serverem.

## Jak to funguje

- Po spuštění serveru a otevření webového rozhraní můžete využívat skener a ověřování seed frází.
- Nalezené aktivní peněženky s historií transakcí nebo zůstatkem (tzv. "hits") se automaticky ukládají do lokálního souboru `hits.json` ve stejné složce jako projekt.
