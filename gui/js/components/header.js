const Header = {
    render() {
        return `
            <header class="header">
                <div>
                    <!-- Search or breadcrumbs could go here -->
                </div>
                <div style="display: flex; align-items: center; gap: 1rem;">
                    <div id="network-status" class="badge badge-warning">Connecting...</div>
                    <select id="account-selector" class="account-selector">
                        <option>Loading accounts...</option>
                    </select>
                </div>
            </header>
        `;
    },

    async init() {
        const selector = document.getElementById('account-selector');
        const statusBadge = document.getElementById('network-status');
        
        try {
            // Check status
            const status = await API.get('/status');
            if (status.connected) {
                statusBadge.className = 'badge badge-success';
                statusBadge.textContent = status.paused ? '⏸ PAUSED' : '🟢 Connected';
                if(status.paused) statusBadge.className = 'badge badge-warning';
            } else {
                statusBadge.className = 'badge badge-danger';
                statusBadge.textContent = '🔴 Disconnected';
            }

            // Load accounts
            const accounts = await API.get('/accounts');
            selector.innerHTML = '';
            
            accounts.forEach((acc, index) => {
                const opt = document.createElement('option');
                opt.value = acc.address;
                const shortAddr = acc.address.substring(0, 6) + '...' + acc.address.substring(38);
                const role = acc.isAdmin ? '[Admin]' : (acc.isRegistered ? `[${acc.name}]` : '[Guest]');
                opt.textContent = `Account ${index} ${shortAddr} ${role}`;
                selector.appendChild(opt);
            });

            // Set current account
            if (!API.currentAccount || !accounts.find(a => a.address === API.currentAccount)) {
                API.setAccount(accounts[0].address);
            }
            selector.value = API.currentAccount;
            
            this.checkAdminAccess(accounts, API.currentAccount);

            selector.addEventListener('change', (e) => {
                API.setAccount(e.target.value);
                this.checkAdminAccess(accounts, e.target.value);
                // Reload current page to reflect new account state
                App.router();
            });

        } catch (error) {
            console.error("Header init error:", error);
            statusBadge.className = 'badge badge-danger';
            statusBadge.textContent = '🔴 Server Error';
        }
    },
    
    checkAdminAccess(accounts, currentAddress) {
        const account = accounts.find(a => a.address === currentAddress);
        const adminNav = document.getElementById('nav-admin');
        if (account && account.isAdmin) {
            adminNav.style.display = 'flex';
        } else {
            adminNav.style.display = 'none';
        }
    }
};
