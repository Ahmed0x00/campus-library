async function renderCatalog() {
    const container = document.getElementById('page-content');
    container.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem;">
            <h1 style="margin: 0;">Book Catalog</h1>
            <div style="width: 300px;">
                <input type="text" id="search-input" class="form-control" placeholder="Search title or author...">
            </div>
        </div>
        
        <div id="catalog-grid" class="books-grid">
            ${Array(6).fill('<div class="glass-card skeleton" style="height:250px;"></div>').join('')}
        </div>
    `;

    try {
        const books = await API.get('/books');
        const grid = document.getElementById('catalog-grid');
        
        const renderBooks = (booksToRender) => {
            if (booksToRender.length === 0) {
                grid.innerHTML = `
                    <div style="grid-column: 1 / -1; text-align: center; padding: 4rem 0;">
                        <h3 class="text-muted">No books found</h3>
                    </div>
                `;
                return;
            }
            grid.innerHTML = booksToRender.map(b => BookCard.render(b)).join('');
        };

        renderBooks(books);

        document.getElementById('search-input').addEventListener('input', (e) => {
            const query = e.target.value.toLowerCase();
            const filtered = books.filter(b => 
                b.title.toLowerCase().includes(query) || 
                b.author.toLowerCase().includes(query) ||
                b.isbn.toLowerCase().includes(query)
            );
            renderBooks(filtered);
        });

    } catch (error) {
        console.error(error);
        document.getElementById('catalog-grid').innerHTML = `
            <div style="grid-column: 1 / -1; text-align: center; color: var(--danger);">
                Failed to load catalog.
            </div>
        `;
        Toast.show('Failed to load catalog', 'error');
    }
}
