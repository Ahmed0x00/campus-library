import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.menu.normal_menu import display_normal_menu
from app.menu.admin_menu import display_admin_menu
from app.blockchain.provider import get_provider, get_deployed_addresses
from app.blockchain.library_registry_client import LibraryRegistryClient
from app.blockchain.library_coin_client import LibraryCoinClient
from dotenv import load_dotenv

def init_context():
    load_dotenv()
    try:
        w3 = get_provider()
    except Exception as e:
        print(e)
        return None

    addresses = get_deployed_addresses()
    registry = None
    coin = None
    if addresses.get("LibraryRegistry"):
        registry = LibraryRegistryClient(w3, addresses["LibraryRegistry"])
    if addresses.get("LibraryCoin"):
        coin = LibraryCoinClient(w3, addresses["LibraryCoin"])
        
    return {
        "w3": w3,
        "registry": registry,
        "coin": coin,
        "admin_addr": os.getenv("ADMIN_ADDRESS"),
        "admin_pk": os.getenv("ADMIN_PRIVATE_KEY"),
        "user_addr": os.getenv("NORMAL_USER_ADDRESS"),
        "user_pk": os.getenv("NORMAL_USER_PRIVATE_KEY")
    }

def main():
    ctx = init_context()
    if not ctx:
        return
        
    while True:
        print("\n" + "="*50)
        print("   Campus Library Book Registry - Main Menu")
        print("="*50)
        print("1. Normal User Menu")
        print("2. Admin Menu (Hidden)")
        print("3. Exit")
        
        choice = input("\nEnter choice: ").strip()
        
        if choice == '1':
            display_normal_menu(ctx)
        elif choice == '2':
            display_admin_menu(ctx)
        elif choice == '3':
            print("Exiting...")
            break
        else:
            print("Invalid choice, please try again.")

if __name__ == "__main__":
    main()
