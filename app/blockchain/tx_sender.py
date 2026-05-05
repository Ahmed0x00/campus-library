import os
from web3.exceptions import ContractLogicError

def send_transaction(w3, contract_function, from_address, private_key=None, value=0):
    try:
        if private_key:
            nonce = w3.eth.get_transaction_count(from_address)
            tx = contract_function.build_transaction({
                'from': from_address,
                'chainId': w3.eth.chain_id,
                'gas': 3000000,
                'gasPrice': w3.eth.gas_price,
                'nonce': nonce,
                'value': value
            })
            signed_tx = w3.eth.account.sign_transaction(tx, private_key=private_key)
            tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        else:
            # Fallback for unlocked accounts in testing
            tx_hash = contract_function.transact({"from": from_address, "value": value})
            
        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
        
        if receipt.status == 1:
            return True, receipt
        else:
            return False, "Transaction reverted."
            
    except ContractLogicError as e:
        return False, str(e)
    except Exception as e:
        return False, f"Unexpected error: {str(e)}"
