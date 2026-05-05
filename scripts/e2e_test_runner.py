import os
import sys
import time
import logging
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.blockchain.provider import get_provider, get_deployed_addresses
from app.blockchain.library_registry_client import LibraryRegistryClient
from app.blockchain.library_coin_client import LibraryCoinClient

# Set up logging
log_dir = os.path.join(os.path.dirname(__file__), "..", "exports", "reports")
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, "e2e_test_log.txt")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler(sys.stdout)
    ]
)

def run_e2e_tests():
    load_dotenv()
    logging.info("Starting End-to-End (E2E) Test Suite for Campus Library Book Registry...")
    
    try:
        w3 = get_provider()
        logging.info("Connected to Web3 provider successfully.")
    except Exception as e:
        logging.error(f"Connection error: {e}")
        return

    addresses = get_deployed_addresses()
    registry_addr = addresses.get("LibraryRegistry")
    coin_addr = addresses.get("LibraryCoin")
    
    if not registry_addr or not coin_addr:
        logging.error("Contracts not deployed. Please run deploy.py first.")
        return

    registry = LibraryRegistryClient(w3, registry_addr)
    coin = LibraryCoinClient(w3, coin_addr)
    
    if len(w3.eth.accounts) < 4:
        logging.error("Need at least 4 Ganache unlocked accounts to run full E2E tests.")
        return

    admin = w3.eth.accounts[0]
    user1 = w3.eth.accounts[1]
    user2 = w3.eth.accounts[2]
    new_admin = w3.eth.accounts[3]

    logging.info(f"Roles Assigned -> Admin: {admin}, User1: {user1}, User2: {user2}")

    # Helper function to check success
    def check(success, msg, action_name):
        if success:
            logging.info(f"SUCCESS: {action_name} | Details/Tx: {msg.transactionHash.hex() if hasattr(msg, 'transactionHash') else msg}")
        else:
            logging.error(f"FAILED: {action_name} | Error: {msg}")
        return success

    # --- 1. Admin Actions ---
    logging.info("\n--- Phase 1: Admin Actions ---")
    
    success, msg = registry.add_book("E2E-123", "E2E Test Book", "Test Author", 5, from_address=admin)
    check(success, msg, "Admin adds a single book")

    # Assuming the book was added, it should be the latest totalBooks
    total_books = registry.get_total_books()
    
    success, msg = registry.update_book(total_books, "E2E Test Book Updated", "Test Author", 10, 10, True, from_address=admin)
    check(success, msg, f"Admin updates book ID {total_books}")

    success, msg = registry.batch_add_update_books(
        [0, 0], ["E2E-B1", "E2E-B2"], ["Batch 1", "Batch 2"], ["Auth1", "Auth2"], [2, 2], [2, 2], [True, True],
        from_address=admin
    )
    check(success, msg, "Admin batch adds 2 books")

    success, msg = coin.mint(user1, w3.to_wei(100, 'ether'), from_address=admin)
    check(success, msg, "Admin mints 100 Library Coin to User1")


    # --- 2. Security Test ---
    logging.info("\n--- Phase 2: Security Proofs ---")
    logging.info("Attempting to add a book from Normal User1...")
    success, msg = registry.add_book("HACK-1", "Hacked Book", "Hacker", 1, from_address=user1)
    if not success and ("Not authorized" in str(msg) or "revert" in str(msg).lower()):
        logging.info("PASS: Normal user correctly blocked from adding a book. Revert caught.")
    else:
        logging.error("FAIL: Normal user was able to add a book or got unexpected error: " + str(msg))


    # --- 3. Normal User Actions ---
    logging.info("\n--- Phase 3: Normal User Actions ---")
    
    if not registry.is_registered(user1):
        success, msg = registry.register_user("Alice (User1)", from_address=user1)
        check(success, msg, "User1 registers profile")
    else:
        logging.info("User1 is already registered.")

    if not registry.is_registered(user2):
        success, msg = registry.register_user("Bob (User2)", from_address=user2)
        check(success, msg, "User2 registers profile")
    else:
        logging.info("User2 is already registered.")

    # Borrow the book we just added
    success, msg = registry.borrow_book(total_books, from_address=user1)
    check(success, msg, f"User1 borrows book ID {total_books}")

    success, msg = registry.return_book(total_books, from_address=user1)
    check(success, msg, f"User1 returns book ID {total_books}")

    success, msg = coin.transfer(user2, w3.to_wei(10, 'ether'), from_address=user1)
    check(success, msg, "User1 transfers 10 Library Coins to User2")


    # --- 4. Pause & Emergency Stop ---
    logging.info("\n--- Phase 4: Emergency Stop (Pause/Resume) ---")
    
    success, msg = registry.pause(from_address=admin)
    check(success, msg, "Admin pauses the system")

    logging.info("Attempting to borrow while paused...")
    success, msg = registry.borrow_book(total_books, from_address=user1)
    if not success and ("paused" in str(msg).lower() or "revert" in str(msg).lower()):
        logging.info("PASS: User1 blocked from borrowing while system is paused.")
    else:
        logging.error("FAIL: User1 could borrow while paused, or unexpected error.")

    success, msg = registry.resume(from_address=admin)
    check(success, msg, "Admin resumes the system")


    # --- 5. Ownership Transfer Sequence ---
    logging.info("\n--- Phase 5: Admin Ownership Transfer ---")
    
    success, msg = registry.transfer_ownership(new_admin, from_address=admin)
    check(success, msg, f"Old Admin transfers ownership to {new_admin}")

    logging.info("Old Admin attempts to pause system...")
    success, msg = registry.pause(from_address=admin)
    if not success and ("Not authorized" in str(msg) or "revert" in str(msg).lower()):
        logging.info("PASS: Old Admin correctly blocked from pausing system.")
    else:
        logging.error("FAIL: Old Admin could still pause system!")

    success, msg = registry.pause(from_address=new_admin)
    check(success, msg, "New Admin successfully pauses system")
    
    success, msg = registry.resume(from_address=new_admin)
    check(success, msg, "New Admin successfully resumes system")

    # Transfer back to keep Ganache state reusable easily
    success, msg = registry.transfer_ownership(admin, from_address=new_admin)
    check(success, msg, "New Admin transfers ownership back to original Admin for safety")

    logging.info("\n--- End-to-End Test Suite Completed Successfully! ---")
    logging.info(f"Full log exported to: {log_file}")

if __name__ == "__main__":
    run_e2e_tests()
