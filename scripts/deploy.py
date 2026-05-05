import os
import sys
import json
import time
import subprocess
from web3 import Web3

# Add project root to sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PROJECT_ROOT)

def create_env_file():
    env_path = os.path.join(PROJECT_ROOT, ".env")
    # Deterministic keys for ganache
    admin_pk = "0x4f3edf983ac636a65a842ce7c78d9aa706d3b113bce9c46f30d7d21715b23b1d"
    admin_addr = "0x90F8bf6A479f320ead074411a4B0e7944Ea8c9C1"
    
    user_pk = "0x6cbed15c793ce57650b9877cf6fa156fbef513c4e6134f022a85b1ffdd59b2a1"
    user_addr = "0xFFcf8FDEE72ac11b5c542428B35EEF5769C409f0"
    
    env_content = f"""GANACHE_URL=http://127.0.0.1:8545
ADMIN_PRIVATE_KEY={admin_pk}
ADMIN_ADDRESS={admin_addr}
NORMAL_USER_PRIVATE_KEY={user_pk}
NORMAL_USER_ADDRESS={user_addr}
"""
    with open(env_path, "w") as f:
        f.write(env_content)
    print("Created .env file automatically with deterministic Ganache keys.")

def ensure_ganache_running():
    w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))
    if w3.is_connected():
        print("Ganache is already running.")
        return w3

    print("Ganache is not running. Starting Ganache in the background automatically...")
    log_file_path = os.path.join(PROJECT_ROOT, "ganache_bg.log")
    
    # Properly detach the process so it doesn't crash when deploy.py exits
    try:
        if os.name == 'nt':
            # Windows
            subprocess.Popen(f'npx ganache --deterministic --port 8545 > "{log_file_path}" 2>&1', shell=True)
        else:
            # Linux/Mac
            os.system(f'nohup npx ganache --deterministic --port 8545 > "{log_file_path}" 2>&1 < /dev/null &')
    except Exception as e:
        print(f"Error starting Ganache: {e}")
        sys.exit(1)
        
    print("Waiting for Ganache to initialize...")
    for _ in range(15):
        time.sleep(1)
        if w3.is_connected():
            print("Ganache successfully started in the background!")
            return w3
            
    print(f"Failed to start Ganache. Check logs at {log_file_path}")
    sys.exit(1)

def deploy():
    # 1. Setup Env and start Ganache
    create_env_file()
    w3 = ensure_ganache_running()
    
    # Reload env variables after creating the file
    from dotenv import load_dotenv
    load_dotenv(override=True)
    
    admin_address = os.getenv("ADMIN_ADDRESS")
    admin_pk = os.getenv("ADMIN_PRIVATE_KEY")
    
    if not admin_address or not admin_pk:
        print("Error: ADMIN_ADDRESS or ADMIN_PRIVATE_KEY missing from .env")
        sys.exit(1)

    print(f"Deploying with Admin Address: {admin_address}")
    
    abis_dir = os.path.join(PROJECT_ROOT, "abis")
    exports_dir = os.path.join(PROJECT_ROOT, "exports")
    os.makedirs(exports_dir, exist_ok=True)

    deployed_addresses = {}

    # Deploy LibraryCoin
    with open(os.path.join(abis_dir, "LibraryCoin.json"), "r") as f:
        coin_data = json.load(f)
        
    print("Deploying LibraryCoin...")
    coin_contract = w3.eth.contract(abi=coin_data["abi"], bytecode=coin_data["bytecode"])
    tx = coin_contract.constructor().build_transaction({
        'from': admin_address,
        'nonce': w3.eth.get_transaction_count(admin_address),
        'gas': 3000000,
        'gasPrice': w3.eth.gas_price
    })
    
    signed_tx = w3.eth.account.sign_transaction(tx, private_key=admin_pk)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    deployed_addresses["LibraryCoin"] = receipt.contractAddress
    print(f"LibraryCoin deployed at: {receipt.contractAddress}")

    # Deploy LibraryRegistry
    with open(os.path.join(abis_dir, "LibraryRegistry.json"), "r") as f:
        registry_data = json.load(f)
        
    print("Deploying LibraryRegistry...")
    registry_contract = w3.eth.contract(abi=registry_data["abi"], bytecode=registry_data["bytecode"])
    tx2 = registry_contract.constructor().build_transaction({
        'from': admin_address,
        'nonce': w3.eth.get_transaction_count(admin_address),
        'gas': 4000000,
        'gasPrice': w3.eth.gas_price
    })
    
    signed_tx2 = w3.eth.account.sign_transaction(tx2, private_key=admin_pk)
    tx_hash2 = w3.eth.send_raw_transaction(signed_tx2.raw_transaction)
    receipt2 = w3.eth.wait_for_transaction_receipt(tx_hash2)
    deployed_addresses["LibraryRegistry"] = receipt2.contractAddress
    print(f"LibraryRegistry deployed at: {receipt2.contractAddress}")

    # Save addresses
    with open(os.path.join(exports_dir, "deployed_addresses.json"), "w") as f:
        json.dump(deployed_addresses, f, indent=4)
        
    print("Deployment completed successfully and addresses saved.")

if __name__ == "__main__":
    deploy()
