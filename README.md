# Crypto Wallet Fun Project

My fun project. Just to be safe, I want to mention that it is intended for educational purposes only. I would also be happy to explain in more detail how it works if needed.

## Requirements

* Python 3.8 or newer.
* Dependencies: `web3` and `eth_account`.

You can install them using pip:

```bash
pip install web3 eth-account
```

## How to Run the Project

1. Open your terminal (command prompt) and navigate to the folder containing this project.
2. Start the main backend server using Python:

```bash
python web3_server.py
```

3. The server should start, and you should see the following message in the console: `Serving Secure Tracker with Web3 on http://127.0.0.1:8001`
4. Now open your web browser (e.g., Chrome, Firefox, Edge) and enter the following address into the address bar:

```
http://127.0.0.1:8001
```

5. The application's user interface will appear. It uses PyScript to operate and communicates with your local server.

## How It Works

* After starting the server and opening the web interface, you can use the scanner and seed phrase verification features.
* Any active wallets found with transaction history or a balance (so-called "hits") are automatically saved to a local file named `hits.json` in the same folder as the project.
