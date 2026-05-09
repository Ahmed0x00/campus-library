# Campus Library Book Registry

The Campus Library Book Registry is a decentralized, blockchain-backed library system designed to securely and permanently record every book-related action onto a tamper-resistant Ethereum ledger. 

This project fulfills the final requirements for "Project Idea 6", demonstrating strict role-based access control (Admin vs Normal User), custom ERC-20 token integration, smart contract interaction via Python using Web3.py, and a fully interactive **Web GUI**.

## Project Overview

The objective of this project is to create an irrefutable log of library transactions. Because the registry operates on a blockchain, students can register their profiles, borrow books, and return books with a guaranteed transparent history. Admins can safely manage inventory and oversee the system without risking data manipulation. The system also includes an internal economy driven by a custom token.

## Core Architecture

- **Smart Contracts (Solidity)**: The core backbone running on a local Ethereum blockchain (Ganache).
- **Backend Bridge (Python/Flask)**: A REST API (`server.py`) that acts as a bridge between the frontend and the blockchain, using `web3.py` to sign and send transactions.
- **Frontend GUI (Vanilla JS/HTML/CSS)**: A beautiful, modern, single-page application using glassmorphism. It requires no complex Node.js build steps to run.

## Core Features

- **Dynamic Web Interface**: Navigate instantly between the Dashboard, Book Catalog, User Profile, and Borrow/Return flows.
- **Live Blockchain Alerts**: A live feed that automatically slides in new blockchain events (like users borrowing books) directly from the Ethereum chain.
- **Account Simulator**: Seamlessly switch between different connected wallets using the dropdown in the header to simulate different users.
- **Admin Panel**: A protected dashboard for the library administrator to Add Books, Mint Library Coins, Transfer Admin Ownership, or Pause the entire blockchain system in emergencies.

---

## 💻 Windows 11 Installation Guide (For Non-Programmers)

This guide provides exactly what you need to run this project on a fresh Windows 11 computer. Follow every step carefully.

### Step 1: Install Python (Required for Backend)
1. Open your web browser and go to [Python Downloads](https://www.python.org/downloads/).
2. Click the big yellow button to download the latest Python installer.
3. Open the downloaded file.
4. **⚠️ CRITICAL**: At the very bottom of the installer window, you must check the box that says **"Add python.exe to PATH"**. Do not skip this!
5. Click **"Install Now"** and wait for it to finish. Close the window.

### Step 2: Install Node.js (Required for Blockchain)
1. Go to [Node.js](https://nodejs.org/).
2. Download the version that says **"LTS" (Long Term Support)**.
3. Run the downloaded installer. Just keep clicking "Next" and accept all the defaults until it is finished.

### Step 3: Download and Extract the Project
1. Download this project as a ZIP file (or receive it via USB).
2. Right-click the ZIP file and select **"Extract All..."**.
3. Extract it directly to your Desktop. You should now have a folder named `campus-library-book-registry` on your desktop.

### Step 4: Open the Command Prompt
1. Open the extracted folder on your Desktop.
2. Click once inside the address bar at the top of the file explorer window.
3. Delete whatever text is there, type `cmd`, and press **Enter**.
4. A black terminal window will pop up. Leave it open.

### Step 5: Install Dependencies
In the black terminal window, copy and paste the following commands one at a time, pressing **Enter** after each one. Wait for each to completely finish before pasting the next:

1. Install the Ganache blockchain tool:
   ```cmd
   npm install -g ganache
   ```
2. Create a clean Python space:
   ```cmd
   python -m venv venv
   ```
3. Activate the Python space:
   ```cmd
   venv\Scripts\activate
   ```
   *(You should now see `(venv)` at the start of your command line.)*
4. Install all required Python packages:
   ```cmd
   pip install -r requirements.txt
   ```

### Step 6: Start the Blockchain
We need to start the blockchain in a separate window so it runs in the background. Type this command and press Enter:
```cmd
start ganache --port 8545
```
A new black window will pop open and show a list of fake Ethereum addresses. **Minimize this window, but do not close it.**

### Step 7: Compile, Deploy, and Run
Go back to your original command prompt window (the one with `(venv)`). Paste these commands one by one, pressing **Enter** after each:

1. Set up the environment file:
   ```cmd
   copy .env.example .env
   ```
2. Compile the smart contracts:
   ```cmd
   python scripts\compile_export_abi.py
   ```
3. Deploy the smart contracts to the blockchain:
   ```cmd
   python scripts\deploy.py
   ```
4. Seed the library with fake books:
   ```cmd
   python scripts\seed_fake_books.py
   ```
5. **Start the Web Server**:
   ```cmd
   python server.py
   ```
   *(You will see text saying "Running on http://127.0.0.1:5000". Leave this window open!)*

### Step 8: View the Application!
1. Open Google Chrome or Microsoft Edge.
2. In the address bar at the top, type exactly:
   **http://localhost:5000**
3. Press Enter. You will now see the Campus Library Book Registry!

---

## Directory Structure

```text
campus-library-book-registry/
├── contracts/             # Solidity smart contracts (LibraryRegistry & LibraryCoin)
├── gui/                   # The beautiful Vanilla JS frontend application
│   ├── css/               # Modern Glassmorphism styles
│   └── js/                # Client-side routing, API fetching, and page logic
├── scripts/               # Automation, analytics, and deployment scripts
├── tests/                 # Security verifications and proofs
├── exports/               # Generated ABI JSONs, deployed addresses, and CSV/log outputs
├── docs/                  # Detailed user manuals and implementation plans
├── server.py              # The Flask API Bridge
└── README.md              # Project documentation
```
