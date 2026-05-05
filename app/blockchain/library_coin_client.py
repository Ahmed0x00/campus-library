import json
import os
from .tx_sender import send_transaction

class LibraryCoinClient:
    def __init__(self, w3, contract_address):
        self.w3 = w3
        self.contract_address = contract_address
        
        abis_dir = os.path.join(os.path.dirname(__file__), "..", "..", "abis")
        with open(os.path.join(abis_dir, "LibraryCoin.json"), "r") as f:
            data = json.load(f)
            self.abi = data["abi"]
            
        self.contract = self.w3.eth.contract(address=contract_address, abi=self.abi)

    # --- Read operations (Views) ---

    def get_name(self):
        return self.contract.functions.name().call()

    def get_symbol(self):
        return self.contract.functions.symbol().call()

    def get_total_supply(self):
        return self.contract.functions.totalSupply().call()

    def get_balance(self, address):
        return self.contract.functions.balanceOf(address).call()

    # --- Write operations ---

    def mint(self, to_address, amount, from_address, private_key=None):
        return send_transaction(self.w3, self.contract.functions.mint(to_address, amount), from_address, private_key)

    def transfer(self, to_address, amount, from_address, private_key=None):
        return send_transaction(self.w3, self.contract.functions.transfer(to_address, amount), from_address, private_key)
