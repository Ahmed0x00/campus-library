async function renderDashboard() {
    const container = document.getElementById('page-content');
    container.innerHTML = `
        <h1>Dashboard</h1>
        <div id="dashboard-status" class="status-banner" style="display:none;"></div>
        
        <div class="dashboard-grid">
            <div class="glass-card">
                <h3 class="text-muted">Total Books</h3>
                <div id="stat-books" class="skeleton" style="height:40px; width:100px;"></div>
            </div>
            <div class="glass-card">
                <h3 class="text-muted">Total Borrows</h3>
                <div id="stat-borrows" class="skeleton" style="height:40px; width:100px;"></div>
            </div>
            <div class="glass-card">
                <h3 class="text-muted">Total Returns</h3>
                <div id="stat-returns" class="skeleton" style="height:40px; width:100px;"></div>
            </div>
            <div class="glass-card">
                <h3 class="text-muted">Transactions</h3>
                <div id="stat-txs" class="skeleton" style="height:40px; width:100px;"></div>
            </div>
        </div>

        <div class="glass-card" style="margin-top: 2rem;">
            <h2>Recent Activity</h2>
            <div class="table-container">
                <table id="recent-activity-table">
                    <thead>
                        <tr>
                            <th>Block</th>
                            <th>Event</th>
                            <th>Book ID</th>
                            <th>Address</th>
                            <th>Tx Hash</th>
                        </tr>
                    </thead>
                    <tbody id="recent-activity-body">
                        <tr><td colspan="5" style="text-align:center;">Loading...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    `;

    try {
        const [status, alerts] = await Promise.all([
            API.get('/status'),
            API.get('/alerts')
        ]);

        // Status Banner
        const banner = document.getElementById('dashboard-status');
        banner.style.display = 'flex';
        if (status.paused) {
            banner.className = 'status-banner status-paused';
            banner.innerHTML = '<span>⏸</span> System is currently paused. Borrowing and returning are disabled.';
        } else {
            banner.className = 'status-banner';
            banner.style.background = 'rgba(16, 185, 129, 0.2)';
            banner.style.border = '1px solid rgba(16, 185, 129, 0.4)';
            banner.style.color = '#34d399';
            banner.innerHTML = '<span>✅</span> System is operational.';
        }

        // Stats
        document.getElementById('stat-books').outerHTML = `<h2 style="font-size: 2.5rem; margin: 0;">${status.totalBooks}</h2>`;
        document.getElementById('stat-borrows').outerHTML = `<h2 style="font-size: 2.5rem; margin: 0;">${status.totalBorrows}</h2>`;
        document.getElementById('stat-returns').outerHTML = `<h2 style="font-size: 2.5rem; margin: 0;">${status.totalReturns}</h2>`;
        document.getElementById('stat-txs').outerHTML = `<h2 style="font-size: 2.5rem; margin: 0;">${status.totalTransactions}</h2>`;

        // Activity
        const tbody = document.getElementById('recent-activity-body');
        tbody.innerHTML = '';
        if (alerts.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;" class="text-muted">No recent activity</td></tr>';
        } else {
            alerts.slice(0, 5).forEach(alert => {
                const shortUser = alert.user.substring(0,6) + '...' + alert.user.substring(38);
                const shortTx = alert.txHash.substring(0,10) + '...';
                const typeBadge = alert.event === 'BookBorrowed' 
                    ? '<span class="badge badge-warning">Borrowed</span>' 
                    : '<span class="badge badge-success">Returned</span>';
                
                tbody.innerHTML += `
                    <tr>
                        <td>${alert.block}</td>
                        <td>${typeBadge}</td>
                        <td>#${alert.bookId}</td>
                        <td>${shortUser}</td>
                        <td title="${alert.txHash}" style="cursor:help;">${shortTx}</td>
                    </tr>
                `;
            });
        }
    } catch (error) {
        console.error(error);
        Toast.show('Failed to load dashboard data', 'error');
    }
}
