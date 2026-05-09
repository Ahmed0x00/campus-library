# Windows 11 Ultimate Setup Guide
**For the Campus Library Book Registry Project**

This guide is designed for someone with **zero programming experience**. If you follow these exact steps, you will be able to run this blockchain project on your Windows 11 laptop perfectly. It also includes a dedicated troubleshooting section at the bottom for any potential errors.

---

## 🛠️ Phase 1: Installing the Prerequisites

You must install two foundational programs before you do anything else.

### 1. Install Node.js (For the Blockchain)
1. Go to [https://nodejs.org/](https://nodejs.org/)
2. Download the version that says **"LTS" (Long Term Support)**.
3. Open the downloaded `.msi` file.
4. Keep clicking **"Next"** and accept all default settings. You do not need to check the box that asks about "Chocolatey" or additional tools.
5. Click **"Install"** and wait for it to finish.

### 2. Install Python (For the Backend)
1. Go to [https://www.python.org/downloads/](https://www.python.org/downloads/)
2. Click the yellow button to download Python 3.x.
3. Open the downloaded `.exe` file.
4. **🚨 EXTREMELY IMPORTANT**: At the very bottom of the very first installation screen, there is an unchecked box that says **"Add python.exe to PATH"**. You **MUST check this box**.
5. Once checked, click **"Install Now"** at the top.
6. When it's done, close the window.

---

## 📂 Phase 2: Setting up the Project Folder

1. Download the project as a `.zip` file from GitHub (or copy it from your USB).
2. Right-click the `.zip` file and select **"Extract All..."**.
3. Extract it directly to your **Desktop**.
4. Open the extracted folder. You should see files like `README.md`, `server.py`, `requirements.txt`, etc.

---

## 💻 Phase 3: Opening the Command Terminal

We need to run commands specifically inside this folder. **Do not use PowerShell**. We must use the standard Command Prompt (`cmd`).

1. Open your project folder on the Desktop.
2. Click once on the empty space inside the **Address Bar** at the top of the folder window (where it says `C:\Users\YourName\Desktop\campus-library-book-registry`).
3. Delete whatever text is highlighted, type exactly `cmd`, and press **Enter**.
4. A black terminal window will pop open. The text to the left of your blinking cursor should show the path to your project folder.

---

## 🚀 Phase 4: Installation & Running

Copy and paste the following commands into the black terminal window one by one. **Press Enter after each one and wait for it to finish completely** before copying the next.

### Step 1: Install the Blockchain Emulator
```cmd
npm install -g ganache
```
*(This downloads the local Ethereum blockchain software).*

### Step 2: Create a Python Virtual Environment
```cmd
python -m venv venv
```
*(This takes a few seconds and creates a hidden folder for our python packages).*

### Step 3: Activate the Environment
```cmd
venv\Scripts\activate
```
*(If successful, your command line will now have a `(venv)` tag at the very beginning of the line).*

### Step 4: Install Project Dependencies
```cmd
pip install -r requirements.txt
```
*(This will download a lot of files from the internet. Let it run until the progress bars stop).*

### Step 5: Start the Blockchain (Ganache)
```cmd
start ganache --port 8545
```
*(This command will pop open a brand new black terminal window filled with fake Ethereum addresses and private keys. **Leave this new window open and minimize it!** Do not close it.)*

### Step 6: Deploy the Smart Contracts
Go back to your **original** terminal window (the one with `(venv)`) and run these one by one:

1. Setup environment file:
   ```cmd
   copy .env.example .env
   ```
2. Compile the solidity code:
   ```cmd
   python scripts\compile_export_abi.py
   ```
3. Deploy contracts to your blockchain:
   ```cmd
   python scripts\deploy.py
   ```
4. Add dummy books to the system:
   ```cmd
   python scripts\seed_fake_books.py
   ```

### Step 7: Start the Web Server
```cmd
python server.py
```
*(You will see text saying "Running on http://127.0.0.1:5000". Leave this window open!)*

### Step 8: Use the App!
1. Open Google Chrome.
2. Type this exactly into the top address bar: **http://localhost:5000**
3. Use the dropdown at the top right of the website to switch between your accounts (Account 0 is Admin, Account 1 is Normal User).

---

## 🛑 Troubleshooting Guide (What to do if something fails)

If you see red text or an error, find the matching problem below:

### Error: `'python' is not recognized as an internal or external command`
*   **Why it happened**: You forgot to check the "Add python.exe to PATH" box during Step 1.
*   **The Fix**: Re-run the Python installer you downloaded, choose "Modify" or "Uninstall/Reinstall", and make sure that box at the bottom is checked. Restart your command prompt afterward.

### Error: `'npm' is not recognized as an internal or external command`
*   **Why it happened**: Node.js is either not installed or your terminal hasn't realized it's installed yet.
*   **The Fix**: Ensure you fully ran the Node.js installer. If you did, close all black terminal windows, open the folder, type `cmd` in the address bar again, and try the command once more.

### Error: `cannot be loaded because running scripts is disabled on this system` (when activating venv)
*   **Why it happened**: You are using PowerShell instead of the standard Command Prompt (`cmd`). PowerShell blocks scripts for security by default.
*   **The Fix**: Close the blue/black PowerShell window. Go to your folder, click the address bar, type `cmd` and press Enter to open the correct terminal.

### Error: `Microsoft Visual C++ 14.0 or greater is required` (During pip install)
*   **Why it happened**: Python is trying to build a complex package (`web3` or `py-solc-x`) from scratch and needs C++ tools.
*   **The Fix**:
    1. Download the [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/).
    2. Run the installer.
    3. Check the box for **"Desktop development with C++"** (it's about 6GB).
    4. Click Install. Once finished, run `pip install -r requirements.txt` again.

### Error: `listen EADDRINUSE: address already in use :::8545` (When starting ganache)
*   **Why it happened**: You already have Ganache running in another hidden window.
*   **The Fix**: You don't need to do anything. Ganache is already running successfully. Just move on to Step 6.

### Error: `requests.exceptions.ConnectionError` (During deploy.py or server.py)
*   **Why it happened**: Python cannot connect to the blockchain because Ganache isn't running.
*   **The Fix**: Make sure you ran `start ganache --port 8545` and that the secondary window is currently open in your taskbar.

### Error: `Address already in use` (During python server.py)
*   **Why it happened**: The port 5000 is being used by another application (sometimes Spotify or an old Python process).
*   **The Fix**: 
    1. Open Task Manager (`Ctrl+Shift+Esc`).
    2. Find any processes named "Python" and click "End Task".
    3. Try `python server.py` again.
