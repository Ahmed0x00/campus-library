import os
import sys
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.blockchain.provider import get_provider, get_deployed_addresses
from app.blockchain.library_registry_client import LibraryRegistryClient

def generate_report():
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
    
    print("Scanning every block on the chain (Manual Scan)...")
    borrow_counts = {}
    
    # Get the topic for BookBorrowed event
    # event BookBorrowed(uint256 indexed bookId, address indexed user, uint256 timestamp);
    # The first topic is the hash of the event signature
    borrow_event_signature = w3.keccak(text="BookBorrowed(uint256,address,uint256)").hex()
    
    latest_block = w3.eth.block_number
    for i in range(latest_block + 1):
        block = w3.eth.get_block(i, full_transactions=True)
        for tx in block.transactions:
            receipt = w3.eth.get_transaction_receipt(tx.hash)
            for log in receipt.logs:
                if log.topics[0].hex() == borrow_event_signature:
                    # In this contract, bookId is indexed (topic[1])
                    book_id = int(log.topics[1].hex(), 16)
                    borrow_counts[book_id] = borrow_counts.get(book_id, 0) + 1

    sorted_books = sorted(borrow_counts.items(), key=lambda x: x[1], reverse=True)
    
    print("\n--- Most Borrowed Books Report ---")
    if not sorted_books:
        print("No books have been borrowed yet.")
        return
        
    print(f"{'Rank':<5} | {'Book ID':<10} | {'Title':<30} | {'Total Borrows'}")
    print("-" * 65)
    
    for i, (book_id, count) in enumerate(sorted_books, 1):
        try:
            book = registry.get_book(book_id)
            title = book[2] # Title is index 2
        except:
            title = "Unknown"
            
        print(f"{i:<5} | {book_id:<10} | {title[:30]:<30} | {count}")

if __name__ == "__main__":
    generate_report()
