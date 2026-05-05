import os
import sys
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.blockchain.provider import get_provider, get_deployed_addresses
from app.blockchain.library_registry_client import LibraryRegistryClient
from app.blockchain.library_coin_client import LibraryCoinClient

def run_dashboard():
    load_dotenv()
    try:
        w3 = get_provider()
    except Exception as e:
        print(f"Connection error: {e}")
        return

    addresses = get_deployed_addresses()
    if not addresses.get("LibraryRegistry") or not addresses.get("LibraryCoin"):
        print("Contracts not deployed.")
        return

    registry = LibraryRegistryClient(w3, addresses["LibraryRegistry"])
    coin = LibraryCoinClient(w3, addresses["LibraryCoin"])

    total_books = registry.get_total_books()
    minted_coins = coin.get_total_supply()
    total_txs = registry.get_total_transactions()

    print("--- Admin Dashboard ---")
    print(f"Total Books: {total_books}")
    print(f"Total Library Coins Minted: {minted_coins}")
    print(f"Total Smart Contract Transactions: {total_txs}")
    
    # MANUAL BLOCK SCANNING (PDF REQUIREMENT)
    activity_count = {}
    
    registry_addr = addresses["LibraryRegistry"].lower()
    latest_block = w3.eth.block_number
    
    for i in range(latest_block + 1):
        block = w3.eth.get_block(i, full_transactions=True)
        for tx in block.transactions:
            # Check if transaction is interacting with LibraryRegistry
            if tx['to'] and tx['to'].lower() == registry_addr:
                user = tx['from']
                # Activity is defined as interactions with the registry
                activity_count[user] = activity_count.get(user, 0) + 1

    sorted_users = sorted(activity_count.items(), key=lambda x: x[1], reverse=True)
    
    print("\n--- Top 3 Active Users (Found via Block Scan) ---")
    if not sorted_users:
        print("No user activity found yet.")
    else:
        for i, (user, count) in enumerate(sorted_users[:3], 1):
            print(f"{i}. {user} - {count} total actions")

if __name__ == "__main__":
    run_dashboard()
