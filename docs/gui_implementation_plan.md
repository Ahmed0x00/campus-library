# GUI Implementation Plan — Campus Library Book Registry
**Reference**: Charity Donation Tracker GUI Plan (Team)  
**Architecture**: Flask API Backend + Vanilla HTML/CSS/JS SPA  
**Date**: 2026-05-09  
**Status**: Draft — for review before implementation  

> [!IMPORTANT]
> This plan mirrors the architecture from the Charity Donation Tracker GUI plan. The existing CLI application (`app/`, `scripts/`, `contracts/`, `abis/`) is **unchanged**. The GUI is purely additive — it sits on top via a Flask API bridge.

---

## 1. System Analysis

### 1.1 Smart Contract Capabilities

#### LibraryRegistry.sol — Functions
| Function | Access | Parameters | State Changes |
|---|---|---|---|
| `registerUser(name)` | Anyone | string name | `hasRegistered[msg.sender]=true`, `userProfiles[msg.sender]=name`, `totalTransactions++` |
| `addBook(isbn,title,author,copies)` | `onlyOwner` | isbn, title, author (string), copies (uint256) | new Book struct, `totalBooks++`, `totalTransactions++` |
| `updateBook(bookId,...)` | `onlyOwner` | all fields + bool active | updates Book in place, `totalTransactions++` |
| `batchAddOrUpdateBooks(...)` | `onlyOwner` | arrays of all fields | mixed add/update in loop |
| `borrowBook(bookId)` | Registered + whenNotPaused | uint256 bookId | `availableCopies--`, `userBookBorrowCount++`, `totalBorrows++`, `totalTransactions++` |
| `returnBook(bookId)` | Registered | uint256 bookId | `availableCopies++`, `userBookBorrowCount--`, `totalReturns++`, `totalTransactions++` |
| `pause()` / `resume()` | `onlyOwner` | — | toggles `paused` bool |
| `transferOwnership(newAdmin)` | `onlyOwner` | address newAdmin | rotates `admin` |
| View functions | Public | — | `getAdmin()`, `is_paused()`, `get_total_*()`, `get_book()`, `is_registered()`, `get_user_profile()`, `get_user_borrow_count()` |

#### LibraryCoin.sol — Functions
| Function | Access | Parameters | State Changes |
|---|---|---|---|
| `mint(to, amount)` | `onlyOwner` | address to, uint256 amount | `_totalSupply+=amount`, `_balances[to]+=amount` |
| `transfer(to, amount)` | Any (with balance) | address to, uint256 amount | `_balances` reallocation |
| `transferFrom(from,to,amount)` | Any (with allowance) | address from/to, uint256 amount | `_balances` + `_allowances` update |
| `approve(spender, amount)` | Anyone | address spender, uint256 amount | `_allowances[msg.sender][spender]=amount` |
| View functions | Public | — | `balanceOf()`, `totalSupply()`, `name`, `symbol`, `decimals` |

### 1.2 On-Chain Events
- `UserRegistered(address indexed user, string name)`
- `BookAdded(uint256 indexed bookId, string title)`
- `BookUpdated(uint256 indexed bookId, string title)`
- `BookBorrowed(uint256 indexed bookId, address indexed user, uint256 timestamp)`
- `BookReturned(uint256 indexed bookId, address indexed user, uint256 timestamp)`
- `Paused(address indexed admin)` / `Resumed(address indexed admin)`
- `OwnershipTransferred(address indexed oldAdmin, address indexed newAdmin)`
- `Minted(address indexed to, uint256 amount)` + ERC-20 `Transfer(address(0),to,value)`

### 1.3 Known Bugs (Fix Before GUI)
| # | File | Issue | Fix |
|---|---|---|---|
| 1 | `LibraryRegistry.sol` `addBook()` | `isbn` field never assigned in Book struct | Add `isbn: isbn` to struct literal |
| 2 | `LibraryRegistry.sol` `batchAddOrUpdateBooks()` | `isbn` missing in add-branch struct literal | Add `isbn: isbns[i]` in the `id==0` branch |
| 3 | `LibraryRegistry.sol` `returnBook()` | Missing `whenNotPaused` modifier (borrow has it, return does not) | Add `whenNotPaused` to function signature |

> Fixes require: `python scripts/compile_export_abi.py && python scripts/deploy.py`. ABIs and deployed addresses will change.

---

## 2. Architecture

### 2.1 Stack
```
Backend : Python Flask API (server.py) — bridges browser to blockchain via web3.py
Frontend: Vanilla HTML + CSS + JavaScript (single-page app, no build step)
Blockchain: Same Ganache + deployed contracts (NO changes to existing code)
```

### 2.2 How It Works
```
Browser (JS)
    ↓ HTTP REST
Flask API (server.py)
    ↓ web3.py
RPC
    ↓
Ganache Local Blockchain
    ├── LibraryRegistry.sol
    └── LibraryCoin.sol
```

### 2.3 Directory Structure (GUI Addition)
```
campus-library-book-registry/
├── server.py              ← NEW — Flask API backend
├── requirements.txt       ← MODIFY — add flask, flask-cors
├── gui/                   ← NEW — All frontend files
│   ├── index.html         ← SPA entry point
│   ├── css/
│   │   └── styles.css     ← Complete design system
│   └── js/
│       ├── app.js         ← Router + main app init
│       ├── api.js         ← Central API caller (ALL fetch goes here)
│       ├── pages/
│       │   ├── dashboard.js    ← System overview + stats
│       │   ├── catalog.js     ← Book listing + search
│       │   ├── borrow.js      ← Borrow / return actions
│       │   ├── profile.js     ← Registration, history, balances
│       │   ├── admin.js       ← Admin panel (password-gated)
│       │   └── alerts.js      ← Live event feed
│       └── components/
│           ├── sidebar.js      ← Navigation sidebar
│           ├── header.js       ← Top bar + account selector
│           ├── book-card.js    ← Reusable book display card
│           ├── toast.js        ← Toast notifications
│           └── modal.js       ← Confirmation dialogs
├── app/                   ← EXISTING (unchanged)
├── scripts/               ← EXISTING (unchanged)
├── contracts/             ← EXISTING (bug fixes only)
├── abis/                  ← RE-GENERATED after bug fixes + redeploy
└── exports/               ← RE-GENERATED after redeploy
```

### 2.4 Integration Rules (MUST FOLLOW)
1. All API calls go through `api.js` — never write raw `fetch()` in page files
2. All pages export a `render()` function — called by the router
3. All pages render into `#page-content` div
4. Use shared CSS classes from `styles.css` — no inline styles
5. Use `showToast()` for user feedback — never `alert()`
6. Use `showModal()` for confirmations — especially for destructive admin actions
7. Do NOT modify any existing files in `contracts/`, `scripts/`, `app/`, `abis/`, `exports/`

---

## 3. Member Assignments

### 👤 Member 1 — Flask Backend API
**Files**: `server.py`, `requirements.txt`

Builds the Flask API server that receives HTTP requests from the browser and talks to smart contracts via web3.py.

**Step-by-step:**

1. Add to `requirements.txt`:
```
flask==3.1.1
flask-cors==5.0.1
```

2. `server.py` — Load ABIs from `abis/`, connect to Ganache, implement routes:

| Method | Route | What it does | Returns |
|---|---|---|---|
| GET | `/api/accounts` | Return all Ganache accounts, check `hasRegistered()`, check if admin | `[{address, name, isRegistered, isAdmin}, ...]` |
| GET | `/api/status` | `is_connected()`, `paused()`, `totalBooks()`, `totalBorrows()`, `totalReturns()`, `totalTransactions()`, `getAdmin()` | `{connected, paused, totalBooks, totalBorrows, totalReturns, totalTransactions, admin}` |
| GET | `/api/books` | Loop `1..totalBooks`, call `getBook(i)` | `[{id, isbn, title, author, totalCopies, availableCopies, active}, ...]` |
| GET | `/api/books/<id>` | Call `getBook(id)` | Single book object |
| POST | `/api/register` | Read `{account, name}`, call `registerUser(name).transact({from: account})` | `{success, txHash}` |
| POST | `/api/borrow` | Read `{account, bookId}`, call `borrowBook(bookId).transact({from: account})` | `{success, txHash}` |
| POST | `/api/return` | Read `{account, bookId}`, call `returnBook(bookId).transact({from: account})` | `{success, txHash}` |
| GET | `/api/profile/<address>` | Call `hasRegistered()`, `userProfiles()`, `get_user_borrow_count()` for all books | `{isRegistered, name, borrowedBooks: [{bookId, count}]}` |
| GET | `/api/balance/<address>` | `balanceOf()` on LibraryCoin + `eth.get_balance()` | `{libBalance, ethBalance}` |
| GET | `/api/history/<address>` | `getLogs()` for BookBorrowed, BookReturned, Transfer events filtered by address | `[{block, time, action, bookId?, value?, txHash}, ...]` |
| GET | `/api/admin/dashboard` | `totalBooks()`, `totalSupply()`, `totalTransactions()`, scan blocks for top addresses | `{totalBooks, totalSupply, totalTransactions, topUsers}` |
| POST | `/api/admin/book` | Read `{account, isbn, title, author, copies}`, call `addBook().transact()` | `{success, txHash}` |
| PUT | `/api/admin/book/<id>` | Read `{account, title, author, totalCopies, availableCopies, active}`, call `updateBook().transact()` | `{success, txHash}` |
| POST | `/api/admin/mint` | Read `{account, to, amount}`, call `mint().transact()` | `{success, txHash}` |
| POST | `/api/admin/pause` | Call `pause().transact({from: account})` | `{success, txHash}` |
| POST | `/api/admin/resume` | Call `resume().transact({from: account})` | `{success, txHash}` |
| POST | `/api/admin/transfer` | Read `{account, newAdmin}`, call `transferOwnership().transact()` | `{success, txHash}` |
| GET | `/api/admin/snapshot` | Scan all blocks for addresses, query all balances | `[{address, libBalance, ethBalance}, ...]` |
| GET | `/api/alerts?since=<blockNumber>` | Scan blocks from `since` to latest for BookBorrowed/BookReturned events | `[{block, event, bookId, user, txHash, time}, ...]` |

**Serve static files**: `app.send_static_file('gui/index.html')` when running from project root, or serve `gui/` as a static folder.

---

### 👤 Member 2 — HTML Shell, CSS Design System, Router
**Files**: `gui/index.html`, `gui/css/styles.css`, `gui/js/app.js`, `gui/js/api.js`

Builds the foundation: HTML entry point, CSS design system, router, and the shared API caller. **Members 3–6 cannot start until Member 2 is done.**

**Step-by-step:**

1. `gui/index.html` — Single page app shell:
```html
<!-- Fixed sidebar nav -->
<!-- Fixed header with account selector -->
<!-- #page-content — dynamically filled by router -->
<!-- Toast container -->
<!-- Modal container -->
```

2. `gui/css/styles.css` — Full design system:
- CSS variables: indigo/purple primary palette (matching blockchain aesthetic)
- Glass card styling (backdrop-filter blur)
- Sidebar: fixed left, dark theme, icon+text nav items
- Header: fixed top, account dropdown, network indicator
- Page content: scrollable area with padding
- Progress bars: gradient fill
- Tables: clean rows with hover states
- Buttons: primary (indigo fill), danger (red), ghost (outline)
- Toast: slide-in from top-right, auto-dismiss
- Modal: dark overlay + centered glass card
- Loading states: skeleton pulse animation
- Status badges: active=green, paused=amber, inactive=gray

3. `gui/js/api.js` — Central API module:
```javascript
// All HTTP calls go through here. Never write fetch() in page files.
const API = {
  get(endpoint) { return fetch(`/api${endpoint}`).then(r => r.json()); },
  post(endpoint, body) { return fetch(`/api${endpoint}`, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(body)
  }).then(r => r.json()); },
  put(endpoint, body) { /* same pattern */ }
};
```

4. `gui/js/app.js` — Router:
```javascript
const routes = {
  '#dashboard':  renderDashboard,
  '#catalog':   renderCatalog,
  '#borrow':    renderBorrow,
  '#profile':   renderProfile,
  '#admin':     renderAdmin,
  '#alerts':    renderAlerts,
};

function router() {
  const hash = location.hash || '#dashboard';
  const render = routes[hash] || renderDashboard;
  document.getElementById('page-content').innerHTML = '';
  render();  // each page fills its own container
  highlightActiveNav();
}

window.addEventListener('hashchange', router);
window.addEventListener('DOMContentLoaded', router);
```

---

### 👤 Member 3 — Dashboard + Book Catalog
**Files**: `gui/js/pages/dashboard.js`, `gui/js/pages/catalog.js`, `gui/js/components/book-card.js`

**Step-by-step:**

1. `gui/js/components/book-card.js` — Reusable book display:
```
Accepts: {id, isbn, title, author, totalCopies, availableCopies, active}
Displays:
  - Book title (large) + author (muted)
  - ISBN badge
  - Availability: "X / Y available" with color-coded badge
    Green = available, amber = last copy, red = unavailable
  - Active / Inactive badge
  - "Borrow" button (if available + registered) or "Unavailable" label
  - "View Details" expands inline to show all fields
```

2. `gui/js/pages/dashboard.js` — Dashboard page:
```
On load: GET /api/status + GET /api/admin/dashboard

Hero stats row (4 glass cards):
  📚 Total Books        (from totalBooks)
  📖 Total Borrows     (from totalBorrows)
  ↩️ Total Returns      (from totalReturns)
  📝 Total Txs         (from totalTransactions)

System status: "⏸ PAUSED" red banner if paused, else "✅ Operational"

Recent activity: Last 5 BookBorrowed/BookReturned events from /api/alerts?since=N

Quick links: "Browse Catalog →", "My Profile →"

Loading: skeleton pulse while fetching
Empty: "No data — deploy contracts first"
```

3. `gui/js/pages/catalog.js` — Book catalog page:
```
On load: GET /api/books

Search bar: filter by title or author (client-side on loaded data)
Filter chips: All / Available / Unavailable / Inactive

Book grid: Render book-card.js components in responsive grid
  (3 columns desktop, 2 tablet, 1 mobile)

Pagination: 20 books per page

Empty state: "No books in library. Admins can add books from Admin Panel."
```

---

### 👤 Member 4 — Borrow/Return + Profile
**Files**: `gui/js/pages/borrow.js`, `gui/js/pages/profile.js`

**Step-by-step:**

1. `gui/js/pages/borrow.js` — Borrow and return actions:
```
On load: GET /api/status + GET /api/accounts (to get selected account)

Account display: selected address in header

PAUSED WARNING: If paused, show amber banner "System is paused — borrowing disabled"

Two action panels side by side:

BORROW PANEL:
  - Book ID input (number)
  - "Check Availability" button → GET /api/books/<id> → show book info
  - "Borrow" button → confirmation modal → POST /api/borrow {account, bookId}
  - Success/error toast
  - Shows user's current borrows below

RETURN PANEL:
  - Book ID input
  - "Return" button → confirmation modal → POST /api/return {account, bookId}
  - Success/error toast

MY BORROWED BOOKS:
  - GET /api/profile/<address> → show all books with borrow count > 0
  - Each shows: Book ID, Title (from /api/books), Count, "Return" shortcut button

NOT REGISTERED: If !isRegistered → show registration prompt instead of action panels
```

2. `gui/js/pages/profile.js` — Registration, history, balances:
```
If unregistered:
  Registration form: display name input + "Register" button
  → POST /api/register {account, name}
  On success → re-render with welcome message

If registered:
  Welcome banner: "Welcome, {name}" + address (truncated, copy button)

Two-column layout:

LEFT — Balances:
  - Library Coin (LIB) balance: large card with coin icon
  - ETH balance: large card with Ξ symbol
  - "Refresh" button
  - GET /api/balance/<address>

RIGHT — Transfer LIB:
  - Recipient address input
  - Amount input
  - "Transfer" button → POST /api/admin/mint NOT used here; need to add
    POST /api/transfer to server.py (transfer on LibraryCoin contract)
  - Note: add this route to Member 1's work

ACTIVITY HISTORY (full width below):
  - Address input (pre-filled with current user)
  - "Scan History" button → GET /api/history/<address>
  - Table: Block # | Time | Action | Book ID | Value | Tx Hash
  - Action badges: Borrowed=green, Returned=blue, Received Coins=purple
  - Tx Hash: truncated, click to copy
  - Sort: newest first
  - Loading: "Scanning blockchain..." spinner
  - Empty: "No activity found for this address"
```

---

### 👤 Member 5 — Admin Panel
**Files**: `gui/js/pages/admin.js`

**Step-by-step:**

```
Access gate: On load, GET /api/status → compare selected account to admin address.
  If not admin → full-page "Access Denied — Admin Only" with lock icon.
  If admin → show full panel.

Admin header: "Admin Panel" + current admin address (truncated)

System status bar: admin address | paused status | totalBooks

FOUR TABS:

Tab 1 — Books:
  ADD BOOK form:
    ISBN input, Title input, Author input, Copies (number)
    "Add Book" button → POST /api/admin/book {account, isbn, title, author, copies}
    Success/error toast

  EXISTING BOOKS:
    Load via GET /api/books
    Each row: ID | Title | Author | Available/Total | Active toggle
    "Edit" button per row → inline form expands below row:
      Title / Author / Total Copies / Available Copies / Active (checkbox)
      "Save Changes" → PUT /api/admin/book/<id>
      "Cancel" button

Tab 2 — Token:
  CIRCULATING SUPPLY: GET /api/status → display totalSupply
  MINT FORM:
    Recipient address input (or select from accounts dropdown)
    Amount input (number)
    "Mint" button → POST /api/admin/mint {account, to, amount}
    Shows new total supply after mint

Tab 3 — System:
  PAUSE/RESUME:
    If not paused → red "Pause System" button + warning modal
      "This will disable borrowing and returning for all users."
      → POST /api/admin/pause
    If paused → green "Resume System" button
      → POST /api/admin/resume
    Status badge updates immediately

  TRANSFER OWNERSHIP:
    New admin address input
    "Transfer" button → double confirmation modal
      "Are you sure? This action is IRREVERSIBLE."
      → POST /api/admin/transfer {account, newAdmin}
    After transfer → redirect to status (new admin must reload)

Tab 4 — Snapshot:
  "Load Snapshot" button → GET /api/admin/snapshot
  Table: Address | LIB Balance | ETH Balance
  "Download CSV" button → convert JSON to CSV in browser → trigger download
```

---

### 👤 Member 6 — Live Alerts
**Files**: `gui/js/pages/alerts.js`

**Step-by-step:**

```
On load: GET /api/status → get current block number
Store lastBlockNumber in memory

Polling loop (every 3 seconds):
  GET /api/alerts?since=<lastBlockNumber>
  If new alerts found:
    - Slide in new alert cards from top with green glow
    - Update lastBlockNumber
  If no new alerts:
    - Continue polling silently

Alert card shows:
  🔔 "New Blockchain Activity" header
  Block number
  Event type (BookBorrowed / BookReturned)
  Book ID
  User address (truncated)
  Transaction hash (click to copy)
  Timestamp

Connection status indicator:
  🟢 "Monitoring..." (green dot)
  🔴 "Disconnected" (red dot, retry button)

Empty state:
  "Waiting for new transactions..."
  with pulse animation
```

---

## 4. Implementation Phases & Dependencies

```
Phase 1 — Foundation (sequential)
  Member 1 → Flask API server.py
  Member 2 → HTML shell + CSS + Router + api.js
       ↓ Both must finish before Pages

Phase 2 — Pages (Members 3, 4, 5, 6 — can run in parallel)
  Member 3 → Dashboard + Catalog
  Member 4 → Borrow + Profile
  Member 5 → Admin Panel
  Member 6 → Live Alerts
       ↓ All pages done

Phase 3 — Integration + Testing
  All members test their pages against running server
  Fix API mismatches
  Polish CSS/UX

Phase 4 — Live Event Optimization
  Replace polling with SSE (Server-Sent Events) if time permits
  Replace block-by-block scan in history with getLogs()
```

---

## 5. How to Run

```bash
# 1. Fix contract bugs first
# (edit LibraryRegistry.sol — see Section 1.3)

# 2. Recompile and redeploy
python scripts/compile_export_abi.py
python scripts/deploy.py
python scripts/seed_fake_books.py   # optional, if desired

# 3. Start Ganache (if not auto-started by deploy.py)
ganache --port 8545

# 4. Install Flask deps
pip install flask==3.1.1 flask-cors==5.0.1

# 5. Start the GUI web server
python server.py

# 6. Open browser
# → http://localhost:5000
```

---

## 6. File Inventory

| File | Owner | Status |
|---|---|---|
| `server.py` | Member 1 | NEW |
| `requirements.txt` | Member 1 | MODIFY |
| `gui/index.html` | Member 2 | NEW |
| `gui/css/styles.css` | Member 2 | NEW |
| `gui/js/app.js` | Member 2 | NEW |
| `gui/js/api.js` | Member 2 | NEW |
| `gui/js/components/sidebar.js` | Member 2 | NEW |
| `gui/js/components/header.js` | Member 2 | NEW |
| `gui/js/components/toast.js` | Member 2 | NEW |
| `gui/js/components/modal.js` | Member 2 | NEW |
| `gui/js/components/book-card.js` | Member 3 | NEW |
| `gui/js/pages/dashboard.js` | Member 3 | NEW |
| `gui/js/pages/catalog.js` | Member 3 | NEW |
| `gui/js/pages/borrow.js` | Member 4 | NEW |
| `gui/js/pages/profile.js` | Member 4 | NEW |
| `gui/js/pages/admin.js` | Member 5 | NEW |
| `gui/js/pages/alerts.js` | Member 6 | NEW |

---

## 7. Open Questions

1. **Contract bugs**: Confirm all 3 bugs in `LibraryRegistry.sol` should be fixed before GUI work starts, or proceed with bugs and document them as known limitations?
2. **Account management**: The reference has a dropdown of all Ganache accounts. Should the GUI support switching between multiple accounts (from `w3.eth.accounts`), or stick to the single `NORMAL_USER_ADDRESS` from `.env`?
3. **LIB Transfer**: `server.py` needs a `POST /api/transfer` route for users to transfer Library Coins to each other. Confirm this is needed (profile page plans for it).
4. **GANACHE_PORT**: The reference uses port 7545. The existing project uses 8545. Keep 8545 (existing `.env` and all scripts assume 8545)?
5. **Historical data**: After redeployment, should the GUI seed script (`scripts/seed_fake_books.py`) be run automatically, or is it manual?
