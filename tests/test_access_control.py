import os
import sys
from web3 import Web3
import pytest

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.blockchain.provider import get_provider, get_deployed_addresses
from app.blockchain.library_registry_client import LibraryRegistryClient

def test_normal_user_cannot_add_book():
    """
    Test that proves a Normal User gets an error if they try to do an Admin job (like adding a book).
    """
    w3 = get_provider()
    addresses = get_deployed_addresses()
    registry_addr = addresses.get("LibraryRegistry")
    
    if not registry_addr:
        pytest.skip("Contracts not deployed.")
        
    registry = LibraryRegistryClient(w3, registry_addr)
    
    # We will try to send the transaction from Ganache account 1 (assuming account 0 is admin)
    normal_user = w3.eth.accounts[1]
    
    # In ganache, unlocked accounts don't need pk for transact. We use transact directly via w3 to test failure.
    # We will build the tx and expect it to revert.
    with pytest.raises(Exception) as excinfo:
        tx_hash = registry.contract.functions.addBook("TEST-123", "Test Title", "Author", 5).transact({'from': normal_user})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        
    assert "Not authorized" in str(excinfo.value) or "revert" in str(excinfo.value).lower(), f"Expected revert error, got {excinfo.value}"
    print("\nPASS: Normal user was correctly blocked from adding a book.")

if __name__ == "__main__":
    pytest.main(["-s", __file__])
