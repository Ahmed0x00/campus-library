import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='gui', static_url_path='/')
CORS(app)

GANACHE_URL = os.getenv('GANACHE_URL', 'http://127.0.0.1:8545')
w3 = Web3(Web3.HTTPProvider(GANACHE_URL))

# Load ABIs and Addresses
try:
    with open('abis/LibraryRegistry.json', 'r') as f:
        registry_abi = json.load(f)
    with open('abis/LibraryCoin.json', 'r') as f:
        coin_abi = json.load(f)
    with open('exports/deployed_addresses.json', 'r') as f:
        addresses = json.load(f)
    
    registry_contract = w3.eth.contract(address=addresses['LibraryRegistry'], abi=registry_abi['abi'])
    coin_contract = w3.eth.contract(address=addresses['LibraryCoin'], abi=coin_abi['abi'])
except Exception as e:
    print(f"Failed to load contracts: {e}")
    registry_contract = None
    coin_contract = None

@app.route('/')
def serve_index():
    return app.send_static_file('index.html')

@app.route('/<path:path>')
def serve_static(path):
    return app.send_static_file(path)

# -----------------
# API Routes
# -----------------

@app.route('/api/status', methods=['GET'])
def get_status():
    if not registry_contract:
        return jsonify({"connected": False}), 500
    
    try:
        paused = registry_contract.functions.paused().call()
        total_books = registry_contract.functions.totalBooks().call()
        total_borrows = registry_contract.functions.totalBorrows().call()
        total_returns = registry_contract.functions.totalReturns().call()
        total_txs = registry_contract.functions.totalTransactions().call()
        admin = registry_contract.functions.getAdmin().call()
        total_supply = coin_contract.functions.totalSupply().call()
        block_number = w3.eth.block_number
        
        return jsonify({
            "connected": w3.is_connected(),
            "paused": paused,
            "totalBooks": total_books,
            "totalBorrows": total_borrows,
            "totalReturns": total_returns,
            "totalTransactions": total_txs,
            "admin": admin,
            "totalSupply": str(w3.from_wei(total_supply, 'ether')),
            "blockNumber": block_number
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/accounts', methods=['GET'])
def get_accounts():
    accounts = w3.eth.accounts
    result = []
    try:
        admin = registry_contract.functions.getAdmin().call()
        for acc in accounts:
            is_reg = registry_contract.functions.hasRegistered(acc).call()
            name = registry_contract.functions.userProfiles(acc).call() if is_reg else ""
            result.append({
                "address": acc,
                "name": name,
                "isRegistered": is_reg,
                "isAdmin": (acc == admin)
            })
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/books', methods=['GET'])
def get_books():
    try:
        total = registry_contract.functions.totalBooks().call()
        books = []
        for i in range(1, total + 1):
            b = registry_contract.functions.books(i).call()
            # struct Book: id, isbn, title, author, totalCopies, availableCopies, active
            books.append({
                "id": b[0],
                "isbn": b[1],
                "title": b[2],
                "author": b[3],
                "totalCopies": b[4],
                "availableCopies": b[5],
                "active": b[6]
            })
        return jsonify(books)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/books/<int:book_id>', methods=['GET'])
def get_book(book_id):
    try:
        b = registry_contract.functions.books(book_id).call()
        if b[0] == 0:
            return jsonify({"error": "Not found"}), 404
        return jsonify({
            "id": b[0],
            "isbn": b[1],
            "title": b[2],
            "author": b[3],
            "totalCopies": b[4],
            "availableCopies": b[5],
            "active": b[6]
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    try:
        tx_hash = registry_contract.functions.registerUser(data['name']).transact({'from': data['account']})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        return jsonify({"success": True, "txHash": tx_hash.hex()})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/borrow', methods=['POST'])
def borrow():
    data = request.json
    try:
        tx_hash = registry_contract.functions.borrowBook(int(data['bookId'])).transact({'from': data['account']})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        return jsonify({"success": True, "txHash": tx_hash.hex()})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/return', methods=['POST'])
def return_book():
    data = request.json
    try:
        tx_hash = registry_contract.functions.returnBook(int(data['bookId'])).transact({'from': data['account']})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        return jsonify({"success": True, "txHash": tx_hash.hex()})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/profile/<address>', methods=['GET'])
def get_profile(address):
    try:
        is_reg = registry_contract.functions.hasRegistered(address).call()
        name = registry_contract.functions.userProfiles(address).call() if is_reg else ""
        
        borrowed_books = []
        if is_reg:
            total = registry_contract.functions.totalBooks().call()
            for i in range(1, total + 1):
                count = registry_contract.functions.userBookBorrowCount(address, i).call()
                if count > 0:
                    borrowed_books.append({"bookId": i, "count": count})
                    
        return jsonify({
            "isRegistered": is_reg,
            "name": name,
            "borrowedBooks": borrowed_books
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/balance/<address>', methods=['GET'])
def get_balance(address):
    try:
        lib_balance = coin_contract.functions.balanceOf(address).call()
        eth_balance = w3.eth.get_balance(address)
        return jsonify({
            "libBalance": str(w3.from_wei(lib_balance, 'ether')),
            "ethBalance": str(w3.from_wei(eth_balance, 'ether'))
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/history/<address>', methods=['GET'])
def get_history(address):
    # This uses web3 events to get history. For simplicity we can scan blocks or just use getLogs
    try:
        history = []
        
        # Simplified scanning of recent blocks to avoid timeout
        latest = w3.eth.block_number
        start = max(0, latest - 1000) # scan last 1000 blocks
        
        borrow_filter = registry_contract.events.BookBorrowed.create_filter(from_block=start, to_block='latest')
        for event in borrow_filter.get_all_entries():
            if event.args.user == address:
                history.append({
                    "block": event.blockNumber,
                    "time": event.args.timestamp,
                    "action": "Borrowed",
                    "bookId": event.args.bookId,
                    "txHash": event.transactionHash.hex()
                })
                
        return_filter = registry_contract.events.BookReturned.create_filter(from_block=start, to_block='latest')
        for event in return_filter.get_all_entries():
            if event.args.user == address:
                history.append({
                    "block": event.blockNumber,
                    "time": event.args.timestamp,
                    "action": "Returned",
                    "bookId": event.args.bookId,
                    "txHash": event.transactionHash.hex()
                })
                
        # Sort by block number descending
        history.sort(key=lambda x: x['block'], reverse=True)
        return jsonify(history)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/transfer', methods=['POST'])
def transfer_lib():
    data = request.json
    try:
        amount_wei = w3.to_wei(float(data['amount']), 'ether')
        tx_hash = coin_contract.functions.transfer(data['to'], amount_wei).transact({'from': data['account']})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        return jsonify({"success": True, "txHash": tx_hash.hex()})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/admin/dashboard', methods=['GET'])
def admin_dashboard():
    try:
        total_books = registry_contract.functions.totalBooks().call()
        total_supply = coin_contract.functions.totalSupply().call()
        total_txs = registry_contract.functions.totalTransactions().call()
        
        return jsonify({
            "totalBooks": total_books,
            "totalSupply": str(w3.from_wei(total_supply, 'ether')),
            "totalTransactions": total_txs,
            "topUsers": [] # Could implement complex scanning here if needed
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/book', methods=['POST'])
def add_book():
    data = request.json
    try:
        tx_hash = registry_contract.functions.addBook(
            data['isbn'], data['title'], data['author'], int(data['copies'])
        ).transact({'from': data['account']})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        return jsonify({"success": True, "txHash": tx_hash.hex()})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/admin/book/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    data = request.json
    try:
        tx_hash = registry_contract.functions.updateBook(
            book_id, data['title'], data['author'], int(data['totalCopies']), int(data['availableCopies']), bool(data['active'])
        ).transact({'from': data['account']})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        return jsonify({"success": True, "txHash": tx_hash.hex()})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/admin/mint', methods=['POST'])
def mint():
    data = request.json
    try:
        amount_wei = w3.to_wei(float(data['amount']), 'ether')
        tx_hash = coin_contract.functions.mint(data['to'], amount_wei).transact({'from': data['account']})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        return jsonify({"success": True, "txHash": tx_hash.hex()})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/admin/pause', methods=['POST'])
def pause():
    data = request.json
    try:
        tx_hash = registry_contract.functions.pause().transact({'from': data['account']})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        return jsonify({"success": True, "txHash": tx_hash.hex()})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/admin/resume', methods=['POST'])
def resume():
    data = request.json
    try:
        tx_hash = registry_contract.functions.resume().transact({'from': data['account']})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        return jsonify({"success": True, "txHash": tx_hash.hex()})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/admin/transfer', methods=['POST'])
def transfer_admin():
    data = request.json
    try:
        tx_hash = registry_contract.functions.transferOwnership(data['newAdmin']).transact({'from': data['account']})
        w3.eth.wait_for_transaction_receipt(tx_hash)
        return jsonify({"success": True, "txHash": tx_hash.hex()})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/admin/snapshot', methods=['GET'])
def get_snapshot():
    try:
        accounts = w3.eth.accounts
        snapshot = []
        for acc in accounts:
            lib_balance = coin_contract.functions.balanceOf(acc).call()
            eth_balance = w3.eth.get_balance(acc)
            if lib_balance > 0 or eth_balance > 0:
                snapshot.append({
                    "address": acc,
                    "libBalance": str(w3.from_wei(lib_balance, 'ether')),
                    "ethBalance": str(w3.from_wei(eth_balance, 'ether'))
                })
        return jsonify(snapshot)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/alerts', methods=['GET'])
def get_alerts():
    try:
        since = request.args.get('since', type=int)
        latest = w3.eth.block_number
        
        if since is None or since > latest:
            since = latest
            
        alerts = []
        
        if since < latest:
            borrow_filter = registry_contract.events.BookBorrowed.create_filter(from_block=since+1, to_block=latest)
            for event in borrow_filter.get_all_entries():
                alerts.append({
                    "block": event.blockNumber,
                    "event": "BookBorrowed",
                    "bookId": event.args.bookId,
                    "user": event.args.user,
                    "time": event.args.timestamp,
                    "txHash": event.transactionHash.hex()
                })
                
            return_filter = registry_contract.events.BookReturned.create_filter(from_block=since+1, to_block=latest)
            for event in return_filter.get_all_entries():
                alerts.append({
                    "block": event.blockNumber,
                    "event": "BookReturned",
                    "bookId": event.args.bookId,
                    "user": event.args.user,
                    "time": event.args.timestamp,
                    "txHash": event.transactionHash.hex()
                })
                
        alerts.sort(key=lambda x: x['block'], reverse=True)
        return jsonify(alerts)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000, debug=True, host='0.0.0.0')
