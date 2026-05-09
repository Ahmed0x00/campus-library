# Campus Library Book Registry - User Manual

Welcome to the Campus Library Book Registry! This application is a blockchain-backed system that securely and permanently records every book loan and return. 

With the latest update, the system uses a modern, dynamic Web Interface instead of a terminal application.

## Navigating the Application

When you open the application at `http://localhost:5000`, you will see two main control areas regardless of what page you are on:

1. **The Sidebar (Left)**: Used to navigate between different pages like the Dashboard, Catalog, Borrow/Return, and Profile.
2. **The Account Switcher (Top Right)**: Because this is a decentralized Web3 application running on a local testing blockchain (Ganache), you don't use standard usernames and passwords. Instead, you click the dropdown at the top right of the header to instantly switch your active Ethereum Wallet Address. 
   - **Account 0** is always the **Admin**.
   - **Account 1 through 9** are **Normal Users**.

---

## 👑 How to Use: Admin Controls

The Admin role is designed to manage the library inventory and control the system.

**How to access:** 
Click the Account Switcher dropdown at the top right of the screen and select **Account 0 [Admin]**. The sidebar will immediately update to reveal the hidden **Admin Panel**. Click it.

**Admin Panel Tabs:**
- **📚 Manage Books**: 
  - Add new books to the registry by providing an ISBN, Title, Author, and Total Copies. 
  - View a table of all existing books. Click "Edit" to modify details or mark a book as Inactive.
- **🪙 Mint Token**: 
  - Mint new custom `Library Coin (LIB)` ERC-20 tokens directly to a specific user's wallet address to incentivize them.
- **⚙️ System Controls**: 
  - **Pause/Resume System**: In case of a bug or emergency, you can freeze all user borrowing and returning safely.
  - **Transfer Ownership**: Permanently hand over administrative keys to a completely different wallet address. *(Warning: This locks you out!)*
- **📸 Snapshot**: 
  - Scans the entire blockchain to dump the exact `LIB` and `ETH` token balances of every connected user.

---

## 🧑‍🎓 How to Use: Normal User Controls

Normal users can browse books, borrow, return, and interact with the token economy.

**How to access:**
Click the Account Switcher dropdown at the top right of the screen and select **Account 1** (or any other non-admin account). 

**Available Pages:**

### 1. 📊 Dashboard
The main landing page showing live library statistics (Total Books, Total Borrows, Total Returns, and Total Transactions). It also includes a quick-glance table of the 5 most recent blockchain transactions.

### 2. 📖 Catalog
A grid view of all books inside the blockchain registry. You can use the search bar at the top to instantly filter books by Title, Author, or ISBN. Each card shows the exact number of copies currently available on-chain.

### 3. 👤 My Profile
Before a user can borrow anything, they must register.
1. Go to the **My Profile** page. 
2. If you haven't registered, a form will prompt you to type your Full Name. Click **Register Now**. 
3. Once registered, this page shows your active `Library Coin (LIB)` and `ETH` balances.
4. You can also securely transfer `LIB` coins to other users using the transfer form.
5. The bottom of the page holds your full, irrefutable blockchain history of all borrows and returns.

### 4. 🔄 Borrow / Return
*Note: You must register on the Profile page first.*
1. Enter the ID of a book you want to borrow in the "Borrow" box and click the button. You will be prompted to confirm.
2. In the "Return" box, enter the ID of a book you currently hold to return it.
3. The table at the bottom of the page clearly shows which books you currently have checked out, preventing you from forgetting!

### 5. 🔔 Live Alerts
A unique feature of this project. If you leave this page open, it actively monitors the Ethereum blockchain in the background. Whenever another user borrows or returns a book, an alert card will automatically slide into the feed in real-time, showing exactly who did what, and which Block Number the transaction was recorded in.
