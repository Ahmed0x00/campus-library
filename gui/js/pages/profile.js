async function renderProfile() {
    const container = document.getElementById('page-content');
    container.innerHTML = `
        <h1>My Profile</h1>

        <div id="unregistered-profile" class="glass-card" style="display:none; text-align:center; padding: 4rem 2rem;">
            <h2>Register Account</h2>
            <p class="text-muted" style="margin-bottom: 2rem;">Register your name to interact with the Library.</p>
            <div style="max-width: 300px; margin: 0 auto;">
                <input type="text" id="reg-name" class="form-control" placeholder="Your Full Name" style="margin-bottom: 1rem;">
                <button id="btn-register" class="btn btn-primary" style="width: 100%;">Register Now</button>
            </div>
        </div>

        <div id="registered-profile" style="display:none;">
            <div class="glass-card" style="margin-bottom: 2rem; background: rgba(99, 102, 241, 0.1);">
                <h2 style="margin: 0;" id="profile-welcome">Welcome!</h2>
                <p class="text-muted" id="profile-address" style="margin-top: 0.5rem; word-break: break-all;"></p>
            </div>

            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; margin-bottom: 2rem;">
                <div class="glass-card">
                    <h2>Balances</h2>
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom: 1rem; padding: 1rem; background: rgba(0,0,0,0.2); border-radius: 0.5rem;">
                        <div>
                            <span style="font-size: 2rem; margin-right: 0.5rem;">🪙</span>
                            <span style="font-size: 1.5rem; font-weight: bold;" id="bal-lib">0</span>
                        </div>
                        <span class="text-muted">LIB Coin</span>
                    </div>
                    <div style="display:flex; justify-content:space-between; align-items:center; padding: 1rem; background: rgba(0,0,0,0.2); border-radius: 0.5rem;">
                        <div>
                            <span style="font-size: 2rem; margin-right: 0.5rem;">Ξ</span>
                            <span style="font-size: 1.5rem; font-weight: bold;" id="bal-eth">0</span>
                        </div>
                        <span class="text-muted">ETH</span>
                    </div>
                </div>

                <div class="glass-card">
                    <h2>Transfer LIB Coin</h2>
                    <div class="form-group">
                        <label class="form-label">Recipient Address</label>
                        <input type="text" id="transfer-to" class="form-control" placeholder="0x...">
                    </div>
                    <div class="form-group">
                        <label class="form-label">Amount (LIB)</label>
                        <input type="number" id="transfer-amount" class="form-control" placeholder="0.0">
                    </div>
                    <button id="btn-transfer" class="btn btn-primary" style="width: 100%;">Send Coins</button>
                </div>
            </div>

            <div class="glass-card">
                <h2>Activity History</h2>
                <div class="table-container">
                    <table id="history-table">
                        <thead>
                            <tr>
                                <th>Block</th>
                                <th>Time</th>
                                <th>Action</th>
                                <th>Book ID</th>
                                <th>Tx Hash</th>
                            </tr>
                        </thead>
                        <tbody id="history-body">
                            <tr><td colspan="5" style="text-align:center;">Loading history...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    `;

    const account = API.currentAccount;
    if (!account) return;

    try {
        const [profile, balances, history] = await Promise.all([
            API.get(`/profile/${account}`),
            API.get(`/balance/${account}`),
            API.get(`/history/${account}`)
        ]);

        if (!profile.isRegistered) {
            document.getElementById('unregistered-profile').style.display = 'block';
            
            document.getElementById('btn-register').addEventListener('click', async () => {
                const name = document.getElementById('reg-name').value;
                if(!name) return Toast.show('Please enter your name', 'error');
                
                try {
                    await API.post('/register', { name });
                    Toast.show('Successfully registered!', 'success');
                    App.router(); // Reload
                } catch (error) {
                    Toast.show(error.message, 'error');
                }
            });
            return;
        }

        document.getElementById('registered-profile').style.display = 'block';
        document.getElementById('profile-welcome').textContent = `Welcome, ${profile.name}!`;
        document.getElementById('profile-address').textContent = account;

        // Balances
        document.getElementById('bal-lib').textContent = parseFloat(balances.libBalance).toFixed(2);
        document.getElementById('bal-eth').textContent = parseFloat(balances.ethBalance).toFixed(4);

        // Transfer
        document.getElementById('btn-transfer').addEventListener('click', async () => {
            const to = document.getElementById('transfer-to').value;
            const amount = document.getElementById('transfer-amount').value;
            
            if(!to || !amount) return Toast.show('Fill all fields', 'error');

            Modal.show('Confirm Transfer', `Send ${amount} LIB to ${to}?`, 'Send', async () => {
                try {
                    await API.post('/transfer', { to, amount });
                    Toast.show('Transfer successful!', 'success');
                    App.router(); // Reload balances
                } catch (error) {
                    Toast.show(error.message, 'error');
                }
            });
        });

        // History
        const tbody = document.getElementById('history-body');
        tbody.innerHTML = '';
        if (history.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;" class="text-muted">No activity found</td></tr>';
        } else {
            history.forEach(tx => {
                const date = new Date(tx.time * 1000).toLocaleString();
                const typeBadge = tx.action === 'Borrowed' 
                    ? '<span class="badge badge-warning">Borrowed</span>' 
                    : '<span class="badge badge-success">Returned</span>';
                
                const shortTx = tx.txHash.substring(0,14) + '...';
                
                tbody.innerHTML += `
                    <tr>
                        <td>${tx.block}</td>
                        <td>${date}</td>
                        <td>${typeBadge}</td>
                        <td>#${tx.bookId}</td>
                        <td title="${tx.txHash}" style="cursor:help;">${shortTx}</td>
                    </tr>
                `;
            });
        }

    } catch (error) {
        console.error(error);
        Toast.show('Failed to load profile data', 'error');
    }
}
