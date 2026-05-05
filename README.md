# Campus Library Book Registry

The Campus Library Book Registry is a decentralized, blockchain-backed library system designed to securely and permanently record every book-related action onto a tamper-resistant Ethereum ledger.

This project fulfills the final requirements for "Project Idea 6", demonstrating strict role-based access control (Admin vs Normal User), custom ERC-20 token integration, smart contract interaction via Python using Web3.py, and robust blockchain scanning capabilities for analytics.

## Project Overview

The objective of this project is to create an irrefutable log of library transactions. Because the registry operates on a blockchain, students can register their profiles, borrow books, and return books with a guaranteed transparent history. Admins can safely manage inventory and oversee the system without risking data manipulation. The system also includes an internal economy driven by a custom token.

## Core Features

- **Role-Based Menus**: 
  - **Admin**: Full, password-protected control over adding, updating, and batch-uploading book metadata. The Admin is the sole entity with permissions to mint custom tokens, pause or resume the system in emergencies, and transfer ownership of the registry.
  - **Normal User**: Can register profiles natively on-chain, browse all active books, securely borrow and return literature, and verify their personal blockchain transaction history.
- **Custom ERC-20 Token (Library Coin)**: An integrated incentive token that can be minted exclusively by the Admin, and transferred freely between registered library users.
- **Automated Deployments**: Optimized Python scripts compile the Solidity code using py-solc-x, deploy the contracts directly to Ganache, and instantly seed the network with dummy books and pre-allocated test roles.
- **Analytics and Background Services**:
  - Dashboard: A live metrics summary for Admins showing active users, book totals, and contract transaction counts.
  - Report Generation: A chain-scanning tool to calculate and rank the most frequently borrowed books.
  - Snapshot Exporter: Dumps wallet balances (ETH and Library Coin) directly to a formatted CSV file.
  - Live Alert Listener: A daemon background process that actively monitors new blocks for borrowing/returning events.

## Directory Structure

```text
campus-library-book-registry/
├── contracts/             # Solidity smart contracts (LibraryRegistry & LibraryCoin)
├── app/                   # The primary CLI Terminal Application (Python)
│   ├── blockchain/        # Web3 providers, transaction senders, and contract clients
│   └── menu/              # Python interactive loops (Admin & Normal Menus)
├── scripts/               # Automation, analytics, and deployment scripts
├── tests/                 # Security verifications and proofs
├── exports/               # Generated ABI JSONs, deployed addresses, and CSV/log outputs
├── docs/                  # Detailed user manuals and implementation plans
└── README.md              # Project documentation
```

## Setup and Installation

**1. Install and Start the Blockchain**
You need Node.js to install the local blockchain environment (Ganache).
```bash
npm install -g ganache
ganache --port 8545
```
*(Leave this running in a separate terminal window).*

**2. Python Environment Setup**
Open a new terminal window to configure your Python environment.
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**3. Configuration and Deployment**
Create a `.env` file based on `.env.example` and fill in the Ganache addresses and private keys for the Admin and Normal User.
```bash
python scripts/compile_export_abi.py
python scripts/deploy.py
python scripts/seed_fake_books.py
```

**4. Start the Application**
```bash
python app/main.py
```
For a deeper breakdown of the UI interactions, refer to the User Manual located in the `docs` directory.

## Testing and Automation

To run the automated security checks and verify that the system correctly restricts user actions, execute the End-to-End (E2E) Master Test Script. Make sure your local Ganache environment is running.

```bash
python scripts/e2e_test_runner.py
```

This script will run all role actions sequentially, intercept all security reverts natively, simulate ownership transfers, and produce a fully traceable report inside `exports/reports/e2e_test_log.txt`.

## Smart Contract Architecture

- **LibraryRegistry.sol**: Includes robust mapping structures, nested tracking for physical copies, optimized array for-loop iterations for batch processing, and whenNotPaused security modifiers to freeze borrowing when necessary.
- **LibraryCoin.sol**: An IERC20 compliant custom token featuring Admin-specific minting permissions and standard transfer capability logic.

---

## Team Roles & Responsibilities

This project was developed by a team of 6 members, each responsible for a critical layer of the system:

*   **Member 1: Smart Contract Architect & Deployment**: Designed the core Solidity logic for `LibraryRegistry.sol` and `LibraryCoin.sol`. Built the automated deployment script (`deploy.py`).
*   **Member 2: Terminal App & UI Developer**: Developed the Python CLI interface, user input loops, and the navigation logic between Admin and Normal User menus.
*   **Member 3: Blockchain Integration Specialist**: Built the Web3 provider logic and the contract client wrappers (`library_registry_client.py`) that connect Python to the blockchain.
*   **Member 4: Admin Tools & Data Analytics**: Created the manual block-scanning logic for the **Admin Dashboard** and the **Most Borrowed Report** to ensure 100% blockchain data transparency.
*   **Member 5: System Monitors & Exporters**: Developed the **Live Alert Listener** for real-time monitoring and the **CSV Balance Snapshot Exporter** for financial auditing.
*   **Member 6: Quality Assurance & Documentation**: Authored the comprehensive **User Manual**, the security test suite, and the **End-to-End (E2E)** test runner.
