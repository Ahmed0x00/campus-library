import getpass

def display_admin_menu(ctx):
    password = getpass.getpass("Enter Admin Password (admin123): ")
    if password != "admin123":
        print("Access Denied.")
        return

    registry = ctx["registry"]
    coin = ctx["coin"]
    admin_addr = ctx["admin_addr"]
    admin_pk = ctx["admin_pk"]

    if not registry or not coin:
        print("Contracts are not deployed. Please run deploy.py first.")
        return

    if not admin_addr:
        print("Please configure ADMIN_ADDRESS in .env")
        return

    while True:
        print("\n--- Admin Menu ---")
        print("1. Add Book")
        print("2. Update Book")
        print("3. Batch Add/Update Books")
        print("4. Mint Library Coin")
        print("5. Pause System")
        print("6. Resume System")
        print("7. Transfer Ownership")
        print("8. View System Dashboard")
        print("0. Back to Main Menu")
        
        choice = input("Enter choice: ").strip()
        
        if choice == '1':
            isbn = input("ISBN: ").strip()
            title = input("Title: ").strip()
            author = input("Author: ").strip()
            copies = input("Initial Copies: ").strip()
            if copies.isdigit():
                print("Adding book...")
                success, msg = registry.add_book(isbn, title, author, int(copies), admin_addr, admin_pk)
                if success:
                    print("Book added successfully!")
                else:
                    print(f"Failed: {msg}")
            else:
                print("Copies must be a number.")
                
        elif choice == '2':
            book_id = input("Book ID: ").strip()
            title = input("New Title: ").strip()
            author = input("New Author: ").strip()
            total_c = input("Total Copies: ").strip()
            avail_c = input("Available Copies: ").strip()
            active_str = input("Active? (y/n): ").strip().lower()
            
            if book_id.isdigit() and total_c.isdigit() and avail_c.isdigit():
                active = active_str == 'y'
                print("Updating book...")
                success, msg = registry.update_book(int(book_id), title, author, int(total_c), int(avail_c), active, admin_addr, admin_pk)
                if success:
                    print("Book updated successfully!")
                else:
                    print(f"Failed: {msg}")
            else:
                print("Invalid numerical inputs.")
                
        elif choice == '3':
            print("Batch adding 2 sample books...")
            ids = [0, 0] # 0 means new
            isbns = ["111-BATCH", "222-BATCH"]
            titles = ["Batch Book 1", "Batch Book 2"]
            authors = ["Batch Author 1", "Batch Author 2"]
            totals = [2, 3]
            avails = [2, 3]
            actives = [True, True]
            print("Sending batch transaction...")
            success, msg = registry.batch_add_update_books(ids, isbns, titles, authors, totals, avails, actives, admin_addr, admin_pk)
            if success:
                print("Batch operation successful!")
            else:
                print(f"Failed: {msg}")
                
        elif choice == '4':
            to_addr = input("Mint to Address: ").strip()
            amount = input("Amount: ").strip()
            if amount.isdigit() and to_addr:
                print("Minting...")
                success, msg = coin.mint(to_addr, int(amount), admin_addr, admin_pk)
                if success:
                    print("Minted successfully!")
                else:
                    print(f"Failed: {msg}")
            else:
                print("Invalid inputs.")
                
        elif choice == '5':
            print("Pausing...")
            success, msg = registry.pause(admin_addr, admin_pk)
            if success:
                print("System Paused.")
            else:
                print(f"Failed: {msg}")
                
        elif choice == '6':
            print("Resuming...")
            success, msg = registry.resume(admin_addr, admin_pk)
            if success:
                print("System Resumed.")
            else:
                print(f"Failed: {msg}")
                
        elif choice == '7':
            new_admin = input("New Admin Address: ").strip()
            if new_admin:
                print("Transferring ownership...")
                success, msg = registry.transfer_ownership(new_admin, admin_addr, admin_pk)
                if success:
                    print("Ownership transferred.")
                else:
                    print(f"Failed: {msg}")
                    
        elif choice == '8':
            try:
                books = registry.get_total_books()
                minted = coin.get_total_supply()
                txs = registry.get_total_transactions()
                print("\n--- System Dashboard ---")
                print(f"Total Library Books: {books}")
                print(f"Total Library Coins Minted: {minted}")
                print(f"Total Contract Transactions: {txs}")
                print("(Note: Top 3 active addresses report is available via the external scanner script)")
            except Exception as e:
                print(f"Error fetching dashboard: {e}")
                
        elif choice == '0':
            break
        else:
            print("Invalid choice.")
