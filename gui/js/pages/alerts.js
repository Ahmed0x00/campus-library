let alertsPollingInterval = null;

async function renderAlerts() {
    const container = document.getElementById('page-content');
    container.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem;">
            <h1 style="margin: 0;">Live Blockchain Alerts</h1>
            <div id="poll-status" class="badge badge-success">🟢 Monitoring...</div>
        </div>

        <div id="alerts-feed" style="display: flex; flex-direction: column; gap: 1rem;">
            <div class="glass-card skeleton" style="height: 100px;"></div>
            <div class="glass-card skeleton" style="height: 100px; opacity: 0.7;"></div>
            <div class="glass-card skeleton" style="height: 100px; opacity: 0.4;"></div>
        </div>
    `;

    // Cleanup previous polling if re-rendered
    if (alertsPollingInterval) clearInterval(alertsPollingInterval);

    try {
        const status = await API.get('/status');
        let lastBlock = status.blockNumber - 50; // Fetch some history first
        if(lastBlock < 0) lastBlock = 0;

        const feed = document.getElementById('alerts-feed');
        feed.innerHTML = '';

        const poll = async () => {
            try {
                const alerts = await API.get(`/alerts?since=${lastBlock}`);
                document.getElementById('poll-status').className = 'badge badge-success';
                document.getElementById('poll-status').textContent = '🟢 Monitoring...';

                if (alerts.length > 0) {
                    if (feed.innerHTML.includes('No alerts')) feed.innerHTML = '';

                    // Reverse to show newest first, prepend to list
                    alerts.reverse().forEach(alert => {
                        const div = document.createElement('div');
                        div.className = 'glass-card';
                        div.style.borderLeft = alert.event === 'BookBorrowed' ? '4px solid var(--warning)' : '4px solid var(--success)';
                        div.style.animation = 'slideIn 0.5s ease-out';
                        
                        const date = new Date(alert.time * 1000).toLocaleTimeString();
                        const action = alert.event === 'BookBorrowed' ? 'borrowed' : 'returned';
                        
                        div.innerHTML = `
                            <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                                <strong>🔔 New ${alert.event} Event</strong>
                                <span class="text-muted">${date} (Block #${alert.block})</span>
                            </div>
                            <p>User <code style="background:rgba(0,0,0,0.3); padding:0.2rem 0.4rem; border-radius:0.25rem;">${alert.user}</code> ${action} Book ID #${alert.bookId}</p>
                            <div style="margin-top: 0.5rem; font-size: 0.85rem; color: var(--text-muted);">
                                Tx: ${alert.txHash}
                            </div>
                        `;
                        
                        feed.prepend(div);
                        lastBlock = Math.max(lastBlock, alert.block);
                    });
                } else if (feed.children.length === 0) {
                    feed.innerHTML = '<div class="glass-card" style="text-align:center; padding: 3rem;"><h3 class="text-muted">No alerts in recent blocks. Waiting for new transactions...</h3><div class="skeleton" style="height:20px; width:20px; border-radius:50%; margin: 1rem auto; animation: pulse 1s infinite;"></div></div>';
                }
            } catch (err) {
                console.error("Polling error", err);
                const badge = document.getElementById('poll-status');
                if(badge) {
                    badge.className = 'badge badge-danger';
                    badge.textContent = '🔴 Disconnected';
                }
            }
        };

        await poll();
        alertsPollingInterval = setInterval(poll, 3000);

    } catch (error) {
        console.error(error);
        Toast.show('Failed to initialize alerts feed', 'error');
    }
}

// Intercept hash changes to clear interval when leaving alerts page
const originalHashChange = window.onhashchange;
window.addEventListener('hashchange', () => {
    if (window.location.hash !== '#alerts' && alertsPollingInterval) {
        clearInterval(alertsPollingInterval);
        alertsPollingInterval = null;
    }
});
