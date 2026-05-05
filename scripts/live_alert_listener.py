import os
import sys
import time
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.blockchain.provider import get_provider, get_deployed_addresses
from app.blockchain.library_registry_client import LibraryRegistryClient

def listen_for_events():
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
    print("Listening for book borrow/return events... (Press Ctrl+C to stop)")

    latest_block = w3.eth.block_number

    while True:
        try:
            current_block = w3.eth.block_number
            if current_block > latest_block:
                # Check blocks from latest_block + 1 to current_block
                borrow_filter = registry.contract.events.BookBorrowed.create_filter(fromBlock=latest_block + 1, toBlock=current_block)
                return_filter = registry.contract.events.BookReturned.create_filter(fromBlock=latest_block + 1, toBlock=current_block)
                
                borrows = borrow_filter.get_all_entries()
                returns = return_filter.get_all_entries()
                
                for _ in borrows:
                    print("ALERT: A book was just borrowed or returned!")
                for _ in returns:
                    print("ALERT: A book was just borrowed or returned!")
                    
                latest_block = current_block
                
            time.sleep(2)
        except KeyboardInterrupt:
            print("\nStopped listening.")
            break
        except Exception as e:
            print(f"Error while polling: {e}")
            time.sleep(2)

if __name__ == "__main__":
    listen_for_events()
