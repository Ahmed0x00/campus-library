const BookCard = {
    render(book) {
        const isAvailable = book.active && book.availableCopies > 0;
        const statusBadge = !book.active ? 
            `<span class="badge badge-danger">Inactive</span>` : 
            (book.availableCopies === 0 ? 
                `<span class="badge badge-danger">Out of Stock</span>` : 
                `<span class="badge badge-success">Available (${book.availableCopies}/${book.totalCopies})</span>`);

        return `
            <div class="glass-card" style="display: flex; flex-direction: column; height: 100%;">
                <div style="margin-bottom: auto;">
                    <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 0.5rem;">
                        <h3 style="margin: 0;">${this.escapeHTML(book.title)}</h3>
                    </div>
                    <p class="text-muted" style="margin-bottom: 1rem;">by ${this.escapeHTML(book.author)}</p>
                    <p style="font-size: 0.85rem; color: var(--text-muted); margin-bottom: 1rem;">
                        ISBN: ${this.escapeHTML(book.isbn)}
                    </p>
                    <div style="margin-bottom: 1.5rem;">
                        ${statusBadge}
                    </div>
                </div>
                <div>
                    <button class="btn btn-primary" style="width: 100%;" 
                        onclick="window.location.hash='#borrow'" 
                        ${!isAvailable ? 'disabled style="opacity:0.5; cursor:not-allowed;"' : ''}>
                        ${isAvailable ? 'Borrow Book' : 'Unavailable'}
                    </button>
                </div>
            </div>
        `;
    },

    escapeHTML(str) {
        if (!str) return '';
        return str.toString()
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#039;');
    }
};
