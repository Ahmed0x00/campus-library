import os
import sys
import time
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.blockchain.provider import get_provider, get_deployed_addresses
from app.blockchain.library_registry_client import LibraryRegistryClient

def test_ownership_transfer():
    load_dotenv()
    try:
        w3 = get_provider()
    except Exception as e:
        print(f"Connection error: {e}")
        return

    addresses = get_deployed_addresses()
    registry_addr = addresses.get("LibraryRegistry")
    if not registry_addr:
        print("Contract not deployed.")
        return

    registry = LibraryRegistryClient(w3, registry_addr)
    
    # Setup accounts from Ganache
    if len(w3.eth.accounts) < 2:
        print("Need at least 2 Ganache accounts to run this test.")
        return
        
    old_admin = w3.eth.accounts[0]
    new_admin = w3.eth.accounts[2] # Pick a different account

    print(f"Current Admin: {registry.get_admin()}")
    print(f"Old Admin Address: {old_admin}")
    print(f"New Admin Address: {new_admin}")
    
    # 1. Do an admin action as original admin
    print("\n1) Testing admin action with original admin...")
    try:
        tx_hash = registry.contract.functions.pause().transact({'from': old_admin})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        
        # Resume immediately
        tx_hash2 = registry.contract.functions.resume().transact({'from': old_admin})
        w3.eth.wait_for_transaction_receipt(tx_hash2)
        print("   -> Success: Action worked for original admin.")
    except Exception as e:
        print(f"   -> Failed: {e}")
        return

    # 2. Transfer ownership to second account
    print("\n2) Transferring ownership to new admin...")
    try:
        tx_hash = registry.contract.functions.transferOwnership(new_admin).transact({'from': old_admin})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        print(f"   -> Success: Ownership transferred. Current Admin is now: {registry.get_admin()}")
    except Exception as e:
        print(f"   -> Failed: {e}")
        return

    # 3. Confirm same action fails from original admin
    print("\n3) Confirming action now fails from original admin...")
    try:
        tx_hash = registry.contract.functions.pause().transact({'from': old_admin})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        print("   -> ERROR: Action succeeded when it should have failed!")
    except Exception as e:
        print(f"   -> Success: Action failed for original admin as expected. (Error: {e})")

    # 4. Succeeds from new admin
    print("\n4) Confirming action succeeds from new admin...")
    try:
        tx_hash = registry.contract.functions.pause().transact({'from': new_admin})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        
        # Cleanup: Resume and transfer back
        tx_hash2 = registry.contract.functions.resume().transact({'from': new_admin})
        w3.eth.wait_for_transaction_receipt(tx_hash2)
        
        tx_hash3 = registry.contract.functions.transferOwnership(old_admin).transact({'from': new_admin})
        w3.eth.wait_for_transaction_receipt(tx_hash3)
        
        print("   -> Success: Action worked for new admin. (Ownership transferred back to original for safety).")
    except Exception as e:
        print(f"   -> Failed: Action failed for new admin! Error: {e}")

if __name__ == "__main__":
    test_ownership_transfer()
