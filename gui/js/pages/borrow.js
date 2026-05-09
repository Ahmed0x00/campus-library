async function renderBorrow() {
    const container = document.getElementById('page-content');
    container.innerHTML = `
        <h1>Borrow & Return</h1>
        
        <div id="unregistered-msg" class="glass-card" style="display:none; text-align:center; padding: 4rem 2rem;">
            <h2>Registration Required</h2>
            <p class="text-muted" style="margin-bottom: 2rem;">You must register your account before you can borrow or return books.</p>
            <button class="btn btn-primary" onclick="window.location.hash='#profile'">Go to Profile to Register</button>
        </div>

        <div id="borrow-panels" style="display:none;">
            <div id="paused-warning" class="status-banner status-paused" style="display:none;">
                <span>⏸</span> System is paused. Borrowing and returning are disabled.
            </div>

            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; margin-bottom: 2rem;">
                <div class="glass-card">
                    <h2>Borrow Book</h2>
                    <div class="form-group">
                        <label class="form-label">Book ID</label>
                        <input type="number" id="borrow-book-id" class="form-control" placeholder="e.g. 1">
                    </div>
                    <button id="btn-borrow" class="btn btn-primary" style="width: 100%;">Borrow</button>
                </div>

                <div class="glass-card">
                    <h2>Return Book</h2>
                    <div class="form-group">
                        <label class="form-label">Book ID</label>
                        <input type="number" id="return-book-id" class="form-control" placeholder="e.g. 1">
                    </div>
                    <button id="btn-return" class="btn btn-primary" style="width: 100%;">Return</button>
                </div>
            </div>

            <div class="glass-card">
                <h2>My Borrowed Books</h2>
                <div class="table-container">
                    <table id="my-books-table">
                        <thead>
                            <tr>
                                <th>Book ID</th>
                                <th>Title</th>
                                <th>Copies Borrowed</th>
                                <th>Action</th>
                            </tr>
                        </thead>
                        <tbody id="my-books-body">
                            <tr><td colspan="4" style="text-align:center;">Loading...</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    `;

    const account = API.currentAccount;
    if (!account) return;

    try {
        const [status, accounts] = await Promise.all([
            API.get('/status'),
            API.get('/accounts')
        ]);

        const accInfo = accounts.find(a => a.address === account);
        
        if (!accInfo || !accInfo.isRegistered) {
            document.getElementById('unregistered-msg').style.display = 'block';
            return;
        }

        document.getElementById('borrow-panels').style.display = 'block';

        if (status.paused) {
            document.getElementById('paused-warning').style.display = 'flex';
            document.getElementById('btn-borrow').disabled = true;
            document.getElementById('btn-return').disabled = true;
        }

        // Load borrowed books
        loadMyBooks(account);

        // Events
        document.getElementById('btn-borrow').addEventListener('click', async () => {
            const bookId = document.getElementById('borrow-book-id').value;
            if(!bookId) return Toast.show('Enter a Book ID', 'error');

            Modal.show('Confirm Borrow', `Are you sure you want to borrow Book #${bookId}?`, 'Borrow', async () => {
                try {
                    await API.post('/borrow', { bookId });
                    Toast.show('Book borrowed successfully!', 'success');
                    document.getElementById('borrow-book-id').value = '';
                    loadMyBooks(account);
                } catch (error) {
                    Toast.show(error.message, 'error');
                }
            });
        });

        document.getElementById('btn-return').addEventListener('click', async () => {
            const bookId = document.getElementById('return-book-id').value;
            if(!bookId) return Toast.show('Enter a Book ID', 'error');
            
            returnBook(bookId, account);
        });

    } catch (error) {
        console.error(error);
        Toast.show('Failed to load page data', 'error');
    }
}

window.returnBook = function(bookId, account) {
    Modal.show('Confirm Return', `Are you sure you want to return Book #${bookId}?`, 'Return', async () => {
        try {
            await API.post('/return', { bookId });
            Toast.show('Book returned successfully!', 'success');
            document.getElementById('return-book-id').value = '';
            loadMyBooks(account);
        } catch (error) {
            Toast.show(error.message, 'error');
        }
    });
};

async function loadMyBooks(account) {
    try {
        const profile = await API.get(`/profile/${account}`);
        const tbody = document.getElementById('my-books-body');
        
        if (!profile.borrowedBooks || profile.borrowedBooks.length === 0) {
            tbody.innerHTML = '<tr><td colspan="4" style="text-align:center;" class="text-muted">No books currently borrowed</td></tr>';
            return;
        }

        tbody.innerHTML = '';
        for(let borrow of profile.borrowedBooks) {
            try {
                const book = await API.get(`/books/${borrow.bookId}`);
                tbody.innerHTML += `
                    <tr>
                        <td>#${borrow.bookId}</td>
                        <td>${BookCard.escapeHTML(book.title)}</td>
                        <td>${borrow.count}</td>
                        <td>
                            <button class="btn btn-ghost" style="padding: 0.25rem 0.75rem; font-size: 0.8rem;" 
                                onclick="window.returnBook(${borrow.bookId}, '${account}')">
                                Return
                            </button>
                        </td>
                    </tr>
                `;
            } catch (err) {
                // If book fetch fails
            }
        }
    } catch (error) {
        console.error(error);
    }
}
