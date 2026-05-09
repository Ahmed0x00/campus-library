async function renderAdmin() {
    const container = document.getElementById('page-content');
    container.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem;">
            <h1 style="margin: 0;">Admin Panel</h1>
            <div id="admin-status" class="badge">Loading...</div>
        </div>

        <div class="tabs">
            <button class="tab-btn active" data-target="tab-books">📚 Manage Books</button>
            <button class="tab-btn" data-target="tab-token">🪙 Mint Token</button>
            <button class="tab-btn" data-target="tab-system">⚙️ System Controls</button>
            <button class="tab-btn" data-target="tab-snapshot">📸 Snapshot</button>
        </div>

        <!-- BOOKS TAB -->
        <div id="tab-books" class="tab-pane active">
            <div class="glass-card" style="margin-bottom: 2rem;">
                <h2>Add New Book</h2>
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
                    <div class="form-group">
                        <label class="form-label">ISBN</label>
                        <input type="text" id="add-isbn" class="form-control" placeholder="ISBN-13">
                    </div>
                    <div class="form-group">
                        <label class="form-label">Title</label>
                        <input type="text" id="add-title" class="form-control" placeholder="Book Title">
                    </div>
                    <div class="form-group">
                        <label class="form-label">Author</label>
                        <input type="text" id="add-author" class="form-control" placeholder="Author Name">
                    </div>
                    <div class="form-group">
                        <label class="form-label">Copies</label>
                        <input type="number" id="add-copies" class="form-control" placeholder="Total Copies">
                    </div>
                </div>
                <button id="btn-add-book" class="btn btn-primary" style="margin-top: 1rem;">Add Book</button>
            </div>

            <div class="glass-card">
                <h2>Existing Books</h2>
                <div class="table-container">
                    <table id="admin-books-table">
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Title</th>
                                <th>Avail / Total</th>
                                <th>Status</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody id="admin-books-body">
                            <tr><td colspan="5" style="text-align:center;">Loading...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

        <!-- TOKEN TAB -->
        <div id="tab-token" class="tab-pane">
            <div class="glass-card" style="max-width: 500px;">
                <h2>Mint Library Coin (LIB)</h2>
                <p class="text-muted" style="margin-bottom: 1.5rem;">Mint new tokens to reward users or increase supply.</p>
                <div class="form-group">
                    <label class="form-label">Recipient Address</label>
                    <input type="text" id="mint-to" class="form-control" placeholder="0x...">
                </div>
                <div class="form-group">
                    <label class="form-label">Amount (LIB)</label>
                    <input type="number" id="mint-amount" class="form-control" placeholder="100">
                </div>
                <button id="btn-mint" class="btn btn-primary" style="width: 100%;">Mint Tokens</button>
            </div>
        </div>

        <!-- SYSTEM TAB -->
        <div id="tab-system" class="tab-pane">
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2rem;">
                <div class="glass-card">
                    <h2>Pause/Resume System</h2>
                    <p class="text-muted" style="margin-bottom: 1.5rem;">Emergency stop to prevent borrowing/returning.</p>
                    <div id="pause-container">Loading...</div>
                </div>

                <div class="glass-card">
                    <h2>Transfer Ownership</h2>
                    <p class="text-muted" style="margin-bottom: 1.5rem;">Transfer admin rights to a new address. This is irreversible.</p>
                    <div class="form-group">
                        <label class="form-label">New Admin Address</label>
                        <input type="text" id="transfer-admin-to" class="form-control" placeholder="0x...">
                    </div>
                    <button id="btn-transfer-admin" class="btn btn-danger" style="width: 100%;">Transfer Admin Rights</button>
                </div>
            </div>
        </div>

        <!-- SNAPSHOT TAB -->
        <div id="tab-snapshot" class="tab-pane">
            <div class="glass-card">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
                    <h2 style="margin: 0;">Account Snapshot</h2>
                    <button id="btn-load-snapshot" class="btn btn-primary">Load Snapshot</button>
                </div>
                <div class="table-container">
                    <table id="snapshot-table">
                        <thead>
                            <tr>
                                <th>Address</th>
                                <th>LIB Balance</th>
                                <th>ETH Balance</th>
                            </tr>
                        </thead>
                        <tbody id="snapshot-body">
                            <tr><td colspan="3" style="text-align:center;" class="text-muted">Click 'Load Snapshot' to scan chain</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    `;

    // Tab Logic
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
            e.target.classList.add('active');
            document.getElementById(e.target.dataset.target).classList.add('active');
        });
    });

    try {
        const [status, accounts] = await Promise.all([
            API.get('/status'),
            API.get('/accounts')
        ]);

        const accInfo = accounts.find(a => a.address === API.currentAccount);
        if (!accInfo || !accInfo.isAdmin) {
            container.innerHTML = `
                <div class="glass-card" style="text-align:center; padding: 4rem 2rem;">
                    <h1 class="text-danger" style="font-size: 3rem; margin-bottom: 1rem;">🔒</h1>
                    <h2>Access Denied</h2>
                    <p class="text-muted">You must be connected with the Admin account to view this page.</p>
                </div>
            `;
            return;
        }

        // Setup UI state
        const statusBadge = document.getElementById('admin-status');
        if(status.paused) {
            statusBadge.className = 'badge badge-warning';
            statusBadge.textContent = 'System Paused';
        } else {
            statusBadge.className = 'badge badge-success';
            statusBadge.textContent = 'System Active';
        }

        // Add Book
        document.getElementById('btn-add-book').addEventListener('click', async () => {
            const data = {
                isbn: document.getElementById('add-isbn').value,
                title: document.getElementById('add-title').value,
                author: document.getElementById('add-author').value,
                copies: document.getElementById('add-copies').value
            };
            if(!data.isbn || !data.title || !data.author || !data.copies) return Toast.show('Fill all fields', 'error');

            try {
                await API.post('/admin/book', data);
                Toast.show('Book added successfully!', 'success');
                // Clear and reload
                ['add-isbn', 'add-title', 'add-author', 'add-copies'].forEach(id => document.getElementById(id).value = '');
                loadAdminBooks();
            } catch (error) {
                Toast.show(error.message, 'error');
            }
        });

        // Load Books
        loadAdminBooks();

        // Mint
        document.getElementById('btn-mint').addEventListener('click', async () => {
            const to = document.getElementById('mint-to').value;
            const amount = document.getElementById('mint-amount').value;
            if(!to || !amount) return Toast.show('Fill all fields', 'error');

            try {
                await API.post('/admin/mint', { to, amount });
                Toast.show('Tokens minted successfully!', 'success');
                document.getElementById('mint-to').value = '';
                document.getElementById('mint-amount').value = '';
            } catch (error) {
                Toast.show(error.message, 'error');
            }
        });

        // Pause/Resume UI
        const pauseContainer = document.getElementById('pause-container');
        if (status.paused) {
            pauseContainer.innerHTML = '<button id="btn-resume" class="btn btn-success" style="width:100%; background:var(--success); color:white;">Resume System</button>';
            document.getElementById('btn-resume').addEventListener('click', async () => {
                await API.post('/admin/resume', {});
                Toast.show('System Resumed', 'success');
                App.router();
            });
        } else {
            pauseContainer.innerHTML = '<button id="btn-pause" class="btn btn-danger" style="width:100%;">Pause System</button>';
            document.getElementById('btn-pause').addEventListener('click', () => {
                Modal.show('Confirm Pause', 'Are you sure you want to pause the entire system? Users will not be able to borrow or return books.', 'Pause System', async () => {
                    await API.post('/admin/pause', {});
                    Toast.show('System Paused', 'warning');
                    App.router();
                });
            });
        }

        // Transfer Admin
        document.getElementById('btn-transfer-admin').addEventListener('click', () => {
            const newAdmin = document.getElementById('transfer-admin-to').value;
            if(!newAdmin) return Toast.show('Enter new admin address', 'error');

            Modal.show('Transfer Ownership', 'Are you absolutely sure? This action is irreversible and you will lose admin access instantly.', 'Transfer', async () => {
                try {
                    await API.post('/admin/transfer', { newAdmin });
                    Toast.show('Ownership Transferred!', 'success');
                    setTimeout(() => window.location.reload(), 2000);
                } catch (error) {
                    Toast.show(error.message, 'error');
                }
            });
        });

        // Snapshot
        document.getElementById('btn-load-snapshot').addEventListener('click', async () => {
            const tbody = document.getElementById('snapshot-body');
            tbody.innerHTML = '<tr><td colspan="3" style="text-align:center;">Scanning blockchain...</td></tr>';
            try {
                const snapshot = await API.get('/admin/snapshot');
                tbody.innerHTML = snapshot.map(s => `
                    <tr>
                        <td style="font-family:monospace;">${s.address}</td>
                        <td>${parseFloat(s.libBalance).toFixed(2)}</td>
                        <td>${parseFloat(s.ethBalance).toFixed(4)}</td>
                    </tr>
                `).join('');
            } catch (error) {
                tbody.innerHTML = '<tr><td colspan="3" style="text-align:center;" class="text-danger">Failed to load snapshot</td></tr>';
            }
        });

    } catch (error) {
        console.error(error);
        Toast.show('Failed to load admin data', 'error');
    }
}

async function loadAdminBooks() {
    try {
        const books = await API.get('/books');
        const tbody = document.getElementById('admin-books-body');
        
        if (books.length === 0) {
            tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;" class="text-muted">No books exist yet</td></tr>';
            return;
        }

        tbody.innerHTML = books.map(b => `
            <tr>
                <td>#${b.id}</td>
                <td>${BookCard.escapeHTML(b.title)}</td>
                <td>${b.availableCopies} / ${b.totalCopies}</td>
                <td>
                    ${b.active ? '<span class="badge badge-success">Active</span>' : '<span class="badge badge-danger">Inactive</span>'}
                </td>
                <td>
                    <button class="btn btn-ghost" style="padding: 0.25rem 0.5rem; font-size:0.8rem;" onclick="editBook(${b.id})">Edit</button>
                </td>
            </tr>
            <tr id="edit-row-${b.id}" style="display:none; background: rgba(0,0,0,0.2);">
                <td colspan="5" style="padding: 1rem;">
                    <div style="display:flex; gap: 1rem; align-items:center;">
                        <input type="text" id="edit-title-${b.id}" value="${BookCard.escapeHTML(b.title)}" class="form-control">
                        <input type="text" id="edit-author-${b.id}" value="${BookCard.escapeHTML(b.author)}" class="form-control">
                        <input type="number" id="edit-total-${b.id}" value="${b.totalCopies}" class="form-control" style="width:80px;" title="Total Copies">
                        <input type="number" id="edit-avail-${b.id}" value="${b.availableCopies}" class="form-control" style="width:80px;" title="Available Copies">
                        <label><input type="checkbox" id="edit-active-${b.id}" ${b.active ? 'checked' : ''}> Active</label>
                        <button class="btn btn-primary" onclick="saveBook(${b.id})">Save</button>
                        <button class="btn btn-ghost" onclick="document.getElementById('edit-row-${b.id}').style.display='none'">Cancel</button>
                    </div>
                </td>
            </tr>
        `).join('');
    } catch (err) {
        console.error(err);
    }
}

window.editBook = function(id) {
    document.getElementById(`edit-row-${id}`).style.display = 'table-row';
};

window.saveBook = async function(id) {
    const data = {
        title: document.getElementById(`edit-title-${id}`).value,
        author: document.getElementById(`edit-author-${id}`).value,
        totalCopies: document.getElementById(`edit-total-${id}`).value,
        availableCopies: document.getElementById(`edit-avail-${id}`).value,
        active: document.getElementById(`edit-active-${id}`).checked
    };

    try {
        await API.put(`/admin/book/${id}`, data);
        Toast.show('Book updated', 'success');
        loadAdminBooks();
    } catch(err) {
        Toast.show(err.message, 'error');
    }
};
