import os

def display_normal_menu(ctx):
    registry = ctx["registry"]
    coin = ctx["coin"]
    user_addr = ctx["user_addr"]
    user_pk = ctx["user_pk"]
    w3 = ctx["w3"]

    if not registry or not coin:
        print("Contracts are not deployed. Please run deploy.py first.")
        return

    if not user_addr:
        print("Please configure NORMAL_USER_ADDRESS in .env")
        return

    while True:
        try:
            is_registered = registry.is_registered(user_addr)
            if is_registered:
                name = registry.get_user_profile(user_addr)
                print(f"\n--- Normal User Menu (Welcome, {name}) ---")
            else:
                print("\n--- Normal User Menu (Unregistered) ---")
                print(">>> PROMPT: You are not registered. You must register to borrow books.")
                choice_reg = input("Would you like to register now? (y/n): ").strip().lower()
                if choice_reg == 'y':
                    name = input("Enter your display name: ").strip()
                    if name:
                        print("Registering...")
                        success, msg = registry.register_user(name, user_addr, user_pk)
                        if success:
                            print("Registered successfully!")
                            is_registered = True
                            name = registry.get_user_profile(user_addr)
                            print(f"Welcome, {name}!")
                        else:
                            print(f"Failed: {msg}")
                    else:
                        print("Name cannot be empty.")
        except Exception as e:
            print(f"Error connecting to blockchain: {e}")
            break

        print("1. Register Profile")
        print("2. List Books")
        print("3. Borrow Book")
        print("4. Return Book")
        print("5. View Personal Activity History")
        print("6. Check Balances (Coin & ETH)")
        print("0. Back to Main Menu")
        
        choice = input("Enter choice: ").strip()
        
        if choice == '1':
            if is_registered:
                print("You are already registered!")
                continue
            name = input("Enter your display name: ").strip()
            if name:
                print("Registering...")
                success, msg = registry.register_user(name, user_addr, user_pk)
                if success:
                    print("Registered successfully!")
                else:
                    print(f"Failed: {msg}")
            else:
                print("Name cannot be empty.")
        
        elif choice == '2':
            total_books = registry.get_total_books()
            print(f"\n--- Book Catalog ({total_books} total) ---")
            for i in range(1, total_books + 1):
                try:
                    book = registry.get_book(i)
                    status = "Active" if book[6] else "Inactive"
                    print(f"ID: {book[0]} | Title: {book[2]} | Author: {book[3]} | Available: {book[5]}/{book[4]} | Status: {status}")
                except Exception as e:
                    pass
        
        elif choice == '3':
            book_id = input("Enter Book ID to borrow: ").strip()
            if book_id.isdigit():
                print("Borrowing...")
                success, msg = registry.borrow_book(int(book_id), user_addr, user_pk)
                if success:
                    print("Book borrowed successfully!")
                else:
                    print(f"Failed: {msg}")
            else:
                print("Invalid Book ID.")
                
        elif choice == '4':
            book_id = input("Enter Book ID to return: ").strip()
            if book_id.isdigit():
                print("Returning...")
                success, msg = registry.return_book(int(book_id), user_addr, user_pk)
                if success:
                    print("Book returned successfully!")
                else:
                    print(f"Failed: {msg}")
            else:
                print("Invalid Book ID.")
                
        elif choice == '5':
            addr = input("Enter address to view history (leave empty for yours): ").strip()
            if not addr:
                addr = user_addr
            
            target_addr = w3.to_checksum_address(addr)
            print(f"\n--- Personal Activity History for {target_addr} ---")
            print("Scanning every block on the chain manually... (PDF Requirement)")
            
            try:
                events = []
                # Event signatures
                borrow_sig = w3.keccak(text="BookBorrowed(uint256,address,uint256)").hex()
                return_sig = w3.keccak(text="BookReturned(uint256,address,uint256)").hex()
                transfer_sig = w3.keccak(text="Transfer(address,address,uint256)").hex()

                latest_block = w3.eth.block_number
                for i in range(latest_block + 1):
                    block = w3.eth.get_block(i, full_transactions=True)
                    for tx in block.transactions:
                        receipt = w3.eth.get_transaction_receipt(tx.hash)
                        for log in receipt.logs:
                            topic0 = log.topics[0].hex()
                            
                            # Check Borrow (topic[2] is user address indexed)
                            if topic0 == borrow_sig:
                                user_in_log = w3.to_checksum_address("0x" + log.topics[2].hex()[-40:])
                                if user_in_log == target_addr:
                                    book_id = int(log.topics[1].hex(), 16)
                                    events.append((log.blockNumber, f"Borrowed Library Book (ID: {book_id})", ""))
                            
                            # Check Return (topic[2] is user address indexed)
                            elif topic0 == return_sig:
                                user_in_log = w3.to_checksum_address("0x" + log.topics[2].hex()[-40:])
                                if user_in_log == target_addr:
                                    book_id = int(log.topics[1].hex(), 16)
                                    events.append((log.blockNumber, f"Returned Library Book (ID: {book_id})", ""))
                            
                            # Check Transfer (topic[2] is 'to' address indexed)
                            elif topic0 == transfer_sig:
                                to_addr = w3.to_checksum_address("0x" + log.topics[2].hex()[-40:])
                                from_addr = w3.to_checksum_address("0x" + log.topics[1].hex()[-40:])
                                
                                if to_addr == target_addr:
                                    value = int(log.data.hex(), 16)
                                    if from_addr == "0x0000000000000000000000000000000000000000":
                                        events.append((log.blockNumber, "Received Minted Coins", value))
                                    else:
                                        events.append((log.blockNumber, "Received Coins", value))

                events.sort(key=lambda x: x[0])
                
                print(f"{'Block':<10} | {'Action':<35} | {'Value/Details'}")
                print("-" * 70)
                for e in events:
                    val = str(e[2]) if e[2] != "" else ""
                    print(f"{e[0]:<10} | {e[1]:<35} | {val}")
                    
                if not events:
                    print("No actions found for this address.")
            except Exception as e:
                print(f"Error scanning history: {e}")
                
        elif choice == '6':
            addr = input("Enter address (leave empty for yours): ").strip()
            if not addr:
                addr = user_addr
            try:
                lib_bal = coin.get_balance(addr)
                eth_bal = w3.eth.get_balance(addr)
                print(f"\nBalances for {addr}:")
                print(f"Library Coin (LIB): {lib_bal}")
                print(f"Ethereum (ETH): {w3.from_wei(eth_bal, 'ether')} ETH")
            except Exception as e:
                print(f"Error fetching balances: {e}")
                
        elif choice == '0':
            break
        else:
            print("Invalid choice.")
