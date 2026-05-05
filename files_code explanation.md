# Comprehensive Project Files & Code Explanation

This document provides a detailed explanation for **every single file** within the Campus Library Book Registry repository.

---

## 1. Root Directory Files

### `.env`
- **Purpose**: Local environment secrets.
- **Code**: Stores private keys and wallet addresses for the Admin and Normal User. This file is used by the Python scripts to sign transactions on the blockchain.

### `.env.example`
- **Purpose**: Configuration template.
- **Code**: A "blank" version of the `.env` file that shows which variables are needed (URL, Keys, Addresses) without revealing actual secrets.

### `requirements.txt`
- **Purpose**: Dependency list.
- **Code**: Lists all required Python libraries (like `web3`, `python-dotenv`, `py-solc-x`) to ensure the project runs on any machine.

### `README.md`
- **Purpose**: Project landing page.
- **Code**: Provides a high-level overview of the project, features, and quick-start commands for developers.

### `member tasks.md`
- **Purpose**: Team organization.
- **Code**: Documents the division of labor, assigning each file and role to one of the 6 team members.

### `files_code explanation.md`
- **Purpose**: Internal documentation (This file).
- **Code**: Explains the logic and purpose of every file in the project for grading and review purposes.

---

## 2. Smart Contracts (`contracts/`)

### `LibraryRegistry.sol`
- **Purpose**: The core library logic.
- **Code**: Uses a `struct` to define a Book. It manages book inventory, user registrations, and the borrowing/returning lifecycle. Includes security modifiers like `onlyOwner`.

### `LibraryCoin.sol`
- **Purpose**: The custom ERC-20 token.
- **Code**: Manages the "Library Coin" (LIB) supply. Includes standard transfer logic and a specific `mint` function for the Admin.

### `Migrations.sol`
- **Purpose**: Deployment history.
- **Code**: Records the latest deployment step to help coordination between different contract versions.

---

## 3. Application Source Code (`app/`)

### `main.py`
- **Purpose**: The starting point of the app.
- **Code**: Loads configuration and launches either the Admin or Normal User terminal interface based on user selection.

### `menu/normal_menu.py`
- **Purpose**: User interface for students.
- **Code**: Contains the logic for the CLI menu. Features a **manual block scanner** that iterates block-by-block to find all "Received Coins" and "Borrowed Book" events for a specific user.

### `menu/admin_menu.py`
- **Purpose**: User interface for admins.
- **Code**: Password-protected menu that calls admin-only functions like adding books, minting coins, and pausing the system.

### `blockchain/provider.py`
- **Purpose**: Blockchain connection manager.
- **Code**: Uses `Web3.py` to establish a link to Ganache and provides a helper function to load the addresses of contracts that have been deployed.

### `blockchain/tx_sender.py`
- **Purpose**: The transaction "Postman".
- **Code**: A utility module that takes a contract function call, signs it with a private key, and broadcasts it to the network.

### `blockchain/library_registry_client.py`
- **Purpose**: Registry helper.
- **Code**: A Python class that translates registry-related actions (like registering a user) into blockchain transactions.

### `blockchain/library_coin_client.py`
- **Purpose**: Coin helper.
- **Code**: A Python class that simplifies token operations like checking balances or minting new coins.

---

## 4. Automation & Reports (`scripts/`)

### `compile_export_abi.py`
- **Purpose**: Solidity compiler.
- **Code**: Automatically compiles all `.sol` files and saves the resulting ABI (interface) and Bytecode into the `abis/` folder.

### `deploy.py`
- **Purpose**: Full system deployer.
- **Code**: Automates the entire setup: starts Ganache, creates environment variables, and puts all contracts onto the blockchain.

### `seed_fake_books.py`
- **Purpose**: Database initializer.
- **Code**: Adds 4 sample books to the library so the system is not empty when first used.

### `admin_dashboard.py`
- **Purpose**: Global stats scanner.
- **Code**: **Scans every block manually** to count transactions and identify the top 3 most active library users.

### `most_borrowed_report.py`
- **Purpose**: Popularity analysis.
- **Code**: Iterates through blockchain blocks to count `BookBorrowed` events and rank books by popularity.

### `live_alert_listener.py`
- **Purpose**: Real-time monitor.
- **Code**: A background process that watches for new blocks and prints an alert message whenever a borrow or return happens.

### `balance_snapshot_exporter.py`
- **Purpose**: Financial auditor.
- **Code**: Scans the entire history of the chain to find all users and exports their Coin and ETH balances into a CSV file.

### `transfer_ownership_test.py`
- **Purpose**: Ownership validator.
- **Code**: Tests the `transferOwnership` function by moving admin rights and verifying that the old admin can no longer perform admin tasks.

### `e2e_test_runner.py`
- **Purpose**: Master validation script.
- **Code**: Runs every feature of the app sequentially to prove the system works from end-to-end.

---

## 5. Artifacts & Documentation

### `abis/LibraryRegistry.json`, `LibraryCoin.json`, `Migrations.json`
- **Purpose**: Contract interfaces.
- **Code**: Contain the "map" that tells Python how to talk to the Solidity contracts.

### `exports/deployed_addresses.json`
- **Purpose**: Address registry.
- **Code**: Stores the exact blockchain addresses where the contracts were deployed.

### `exports/reports/e2e_test_log.txt`
- **Purpose**: Test evidence.
- **Code**: A timestamped log showing the results of the last successful End-to-End test run.

### `docs/user_manual.md`
- **Purpose**: The final instruction manual.
- **Code**: Detailed guide for the teacher on how to setup, run, and test the entire system.

### Logs (`ganache.log`, `compile.log`, etc.)
- **Purpose**: Debugging data.
- **Code**: Standard output logs showing the background activity of the blockchain and the compiler.

### `tests/test_access_control.py`
- **Purpose**: Security test.
- **Code**: A `pytest` file that specifically confirms a Normal User **cannot** perform Admin actions (e.g., adding a book).
