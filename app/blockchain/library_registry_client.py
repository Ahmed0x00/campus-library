import json
import os
from .tx_sender import send_transaction

class LibraryRegistryClient:
    def __init__(self, w3, contract_address):
        self.w3 = w3
        self.contract_address = contract_address
        
        abis_dir = os.path.join(os.path.dirname(__file__), "..", "..", "abis")
        with open(os.path.join(abis_dir, "LibraryRegistry.json"), "r") as f:
            data = json.load(f)
            self.abi = data["abi"]
            
        self.contract = self.w3.eth.contract(address=contract_address, abi=self.abi)

    # --- Read operations (Views) ---

    def get_admin(self):
        return self.contract.functions.getAdmin().call()

    def is_paused(self):
        return self.contract.functions.paused().call()

    def get_total_books(self):
        return self.contract.functions.totalBooks().call()

    def get_total_borrows(self):
        return self.contract.functions.totalBorrows().call()

    def get_total_returns(self):
        return self.contract.functions.totalReturns().call()

    def get_total_transactions(self):
        return self.contract.functions.totalTransactions().call()

    def is_registered(self, address):
        return self.contract.functions.hasRegistered(address).call()

    def get_user_profile(self, address):
        return self.contract.functions.userProfiles(address).call()

    def get_book(self, book_id):
        return self.contract.functions.books(book_id).call()

    def get_user_borrow_count(self, user_address, book_id):
        return self.contract.functions.userBookBorrowCount(user_address, book_id).call()

    # --- Write operations ---

    def register_user(self, name, from_address, private_key=None):
        return send_transaction(self.w3, self.contract.functions.registerUser(name), from_address, private_key)

    def add_book(self, isbn, title, author, copies, from_address, private_key=None):
        return send_transaction(self.w3, self.contract.functions.addBook(isbn, title, author, copies), from_address, private_key)

    def update_book(self, book_id, title, author, total_copies, available_copies, active, from_address, private_key=None):
        return send_transaction(
            self.w3, 
            self.contract.functions.updateBook(book_id, title, author, total_copies, available_copies, active), 
            from_address, 
            private_key
        )

    def batch_add_update_books(self, ids, isbns, titles, authors, total_copies, available_copies, actives, from_address, private_key=None):
        return send_transaction(
            self.w3, 
            self.contract.functions.batchAddOrUpdateBooks(ids, isbns, titles, authors, total_copies, available_copies, actives), 
            from_address, 
            private_key
        )

    def borrow_book(self, book_id, from_address, private_key=None):
        return send_transaction(self.w3, self.contract.functions.borrowBook(book_id), from_address, private_key)

    def return_book(self, book_id, from_address, private_key=None):
        return send_transaction(self.w3, self.contract.functions.returnBook(book_id), from_address, private_key)

    def pause(self, from_address, private_key=None):
        return send_transaction(self.w3, self.contract.functions.pause(), from_address, private_key)

    def resume(self, from_address, private_key=None):
        return send_transaction(self.w3, self.contract.functions.resume(), from_address, private_key)

    def transfer_ownership(self, new_admin, from_address, private_key=None):
        return send_transaction(self.w3, self.contract.functions.transferOwnership(new_admin), from_address, private_key)
