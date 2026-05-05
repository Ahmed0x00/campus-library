import os
import json
from dotenv import load_dotenv
from web3 import Web3

load_dotenv()

def get_provider():
    url = os.getenv("GANACHE_URL", "http://127.0.0.1:8545")
    w3 = Web3(Web3.HTTPProvider(url))
    if not w3.is_connected():
        raise ConnectionError("Failed to connect to the blockchain provider at " + url)
    return w3

def get_deployed_addresses():
    filepath = os.path.join(os.path.dirname(__file__), "..", "..", "exports", "deployed_addresses.json")
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            return json.load(f)
    return {"LibraryRegistry": None, "LibraryCoin": None}
