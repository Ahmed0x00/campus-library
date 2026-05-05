import os
import sys
import csv
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.blockchain.provider import get_provider, get_deployed_addresses
from app.blockchain.library_coin_client import LibraryCoinClient

def export_snapshot():
    load_dotenv()
    try:
        w3 = get_provider()
    except Exception as e:
        print(f"Connection error: {e}")
        return

    addresses = get_deployed_addresses()
    coin_addr = addresses.get("LibraryCoin")
    if not coin_addr:
        print("Contract not deployed.")
        return

    coin = LibraryCoinClient(w3, coin_addr)
    
    print("Gathering unique addresses from blockchain...")
    
    # Simple strategy: scan blocks for transactions to find addresses.
    # Alternatively, get addresses from the node.
    unique_addresses = set()
    
    # Add ganache default accounts
    try:
        for acc in w3.eth.accounts:
            unique_addresses.add(acc)
    except:
        pass
        
    # Also add addresses from env
    env_admin = os.getenv("ADMIN_ADDRESS")
    env_user = os.getenv("NORMAL_USER_ADDRESS")
    if env_admin: unique_addresses.add(env_admin)
    if env_user: unique_addresses.add(env_user)

    # Note: Scanning every single block for all addresses on a real chain is very slow.
    # Since this is local ganache, we can scan all blocks or just rely on accounts list.
    latest_block = w3.eth.block_number
    for i in range(latest_block + 1):
        try:
            block = w3.eth.get_block(i, full_transactions=True)
            for tx in block.transactions:
                if tx['from']: unique_addresses.add(tx['from'])
                if tx['to']: unique_addresses.add(tx['to'])
        except Exception:
            continue

    csv_path = os.path.join(os.path.dirname(__file__), "..", "exports", "reports", "balance_snapshot.csv")
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    
    print(f"Exporting balances for {len(unique_addresses)} accounts...")
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Account Address", "Library Coin Balance", "ETH Balance"])
        
        for addr in unique_addresses:
            # Skip empty addresses
            if not addr or addr == "0x0000000000000000000000000000000000000000":
                continue
                
            try:
                # Convert to checksum address
                chk_addr = w3.to_checksum_address(addr)
                lib_bal = coin.get_balance(chk_addr)
                eth_bal = w3.from_wei(w3.eth.get_balance(chk_addr), "ether")
                writer.writerow([chk_addr, lib_bal, eth_bal])
            except Exception as e:
                print(f"Error fetching balance for {addr}: {e}")

    print(f"Snapshot successfully saved to {csv_path}")

if __name__ == "__main__":
    export_snapshot()
