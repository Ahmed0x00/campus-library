# Member Task Assignment

This project was divided into 6 roles to ensure all blockchain, application, and testing requirements were met.

### Member 1: Smart Contract Architect & Deployment
- **Focus**: Core Blockchain Rules & Deployment Automation.
- **Files**:
    - `contracts/LibraryRegistry.sol`: Main logic for books, borrows, and registration.
    - `contracts/LibraryCoin.sol`: ERC-20 token implementation.
    - `contracts/Migrations.sol`: Deployment tracking contract.
    - `scripts/compile_export_abi.py`: Automated Solidity compiler.
    - `scripts/deploy.py`: Master deployment script for Ganache.

### Member 2: Terminal App & UI Developer
- **Focus**: Command-Line Interface and Navigation.
- **Files**:
    - `app/main.py`: Entry point for the application.
    - `app/menu/normal_menu.py`: Logic for student interactions and history scanning.
    - `app/menu/admin_menu.py`: Logic for privileged admin controls (hidden).
    - `app/blockchain/provider.py`: Web3 connection management.

### Member 3: Blockchain Integration Specialist
- **Focus**: Python-to-Blockchain Communication.
- **Files**:
    - `app/blockchain/tx_sender.py`: Secure transaction signing and sending.
    - `app/blockchain/library_registry_client.py`: Python wrapper for the Registry contract.
    - `app/blockchain/library_coin_client.py`: Python wrapper for the Coin contract.

### Member 4: Admin Tools & Data Seeding
- **Focus**: Data initialization and Admin visibility.
- **Files**:
    - `scripts/seed_fake_books.py`: Script to populate the library with initial data.
    - `scripts/admin_dashboard.py`: Manual block scanner for total system stats.
    - `scripts/most_borrowed_report.py`: Manual block scanner for popular books.

### Member 5: System Monitors & Exporters
- **Focus**: Background tasks and Data portability.
- **Files**:
    - `scripts/live_alert_listener.py`: Real-time event listener for borrow/return actions.
    - `scripts/balance_snapshot_exporter.py`: CSV exporter that scans every block for account balances.

### Member 6: Quality Assurance & Documentation
- **Focus**: Security verification and User guidance.
- **Files**:
    - `tests/test_access_control.py`: Automated security proof for role restrictions.
    - `scripts/transfer_ownership_test.py`: Verification of admin rights transfer.
    - `scripts/e2e_test_runner.py`: Master script to run all tests and verify the system.
    - `docs/user_manual.md`: Comprehensive instruction manual.
    - `README.md`: Project overview and quick-start.
