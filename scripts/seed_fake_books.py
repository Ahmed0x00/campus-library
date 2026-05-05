import os
import sys
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.blockchain.provider import get_provider, get_deployed_addresses
from app.blockchain.library_registry_client import LibraryRegistryClient

def seed_books():
    load_dotenv()
    try:
        w3 = get_provider()
    except Exception as e:
        print(e)
        return

    admin_address = os.getenv("ADMIN_ADDRESS")
    if not admin_address:
        admin_address = w3.eth.accounts[0]
        
    admin_pk = os.getenv("ADMIN_PRIVATE_KEY")

    addresses = get_deployed_addresses()
    registry_address = addresses.get("LibraryRegistry")
    
    if not registry_address:
        print("Error: LibraryRegistry address not found. Did you run deploy.py?")
        return

    registry = LibraryRegistryClient(w3, registry_address)

    books_to_add = [
        {"isbn": "978-0131103627", "title": "The C Programming Language", "author": "Brian W. Kernighan", "copies": 5},
        {"isbn": "978-0201835953", "title": "The Mythical Man-Month", "author": "Frederick P. Brooks Jr.", "copies": 3},
        {"isbn": "978-0132350884", "title": "Clean Code", "author": "Robert C. Martin", "copies": 10},
        {"isbn": "978-0201616224", "title": "The Pragmatic Programmer", "author": "Andrew Hunt", "copies": 7}
    ]

    print(f"Seeding {len(books_to_add)} fake books to the registry...")
    
    for b in books_to_add:
        print(f"Adding '{b['title']}'...")
        success, receipt_or_err = registry.add_book(
            isbn=b["isbn"],
            title=b["title"],
            author=b["author"],
            copies=b["copies"],
            from_address=admin_address,
            private_key=admin_pk
        )
        if success:
            print(f"  -> Success! Tx Hash: {receipt_or_err.transactionHash.hex()}")
        else:
            print(f"  -> Failed: {receipt_or_err}")

    print("Seeding completed.")

if __name__ == "__main__":
    seed_books()
