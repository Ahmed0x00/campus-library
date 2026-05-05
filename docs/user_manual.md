# Campus Library Book Registry - User Manual

> [!TIP]
> **Automated E2E Testing**: To automatically run the entire test suite covering all roles, security proofs, and features (logging the output permanently), simply run:
> ```bash
> python scripts/e2e_test_runner.py
> ```
> *Note: Make sure Ganache is running and contracts are deployed before executing the test.*

Welcome to the Campus Library Book Registry! This application is a blockchain-backed system that securely and permanently records every book loan and return.

## System Setup & Startup

1. **Prerequisites**: Make sure you have Python 3.11+ and Node.js installed.
2. **Install & Start Ganache**:
   ```bash
   npm install -g ganache
   ganache --port 8545
   ```
   *(Leave this terminal window open so the blockchain keeps running in the background).*
3. **Python Environment Setup**: 
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. **Configuration**: Create a `.env` file based on `.env.example` and fill in the Ganache addresses and private keys for the Admin and Normal User.
4. **Compile & Deploy**:
   ```bash
   python scripts/compile_export_abi.py
   python scripts/deploy.py
   python scripts/seed_fake_books.py
   ```
5. **Start the Application**:
   ```bash
   python app/main.py
   ```

---

## How to Use: Admin Controls

The Admin role is designed to manage the library inventory and control the system.
Access the hidden admin menu from the main screen by selecting `2` and entering the password (`admin123`).

**Capabilities:**
- **Add Book / Update Book**: Add new literature to the registry or update details like total copies and active status.
- **Batch Add/Update**: Manage multiple books in a single transaction for efficiency.
- **Mint Library Coin**: Print new custom ERC-20 coins to incentivize users or reward borrowing.
- **Pause/Resume System**: In case of emergency or maintenance, freeze all user operations safely.
- **Transfer Ownership**: Hand over administrative keys to a new wallet address.
- **View Dashboard**: Check the total number of books, minted coins, and total transactions globally.

---

## How to Use: Normal User Controls

The Normal User menu is the primary interface for students interacting with the library. 
Access this menu from the main screen by selecting `1`.

**Capabilities:**
- **Register Profile**: First-time users must register a display name. Your name will appear on the menu header once registered.
- **List Books**: Browse the catalog to see all active books and their availability.
- **Borrow Book**: Enter the ID of an active book to check it out. This permanently records the action on the blockchain.
- **Return Book**: Enter the ID of a book you currently have to return it to the library.
- **View Activity History**: See a chronological table of your entire personal activity (borrows, returns, and coin transfers).
- **Check Balances**: View your custom `Library Coin` token balance alongside your standard `ETH` balance.
