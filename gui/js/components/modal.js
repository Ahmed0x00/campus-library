const Modal = {
    show(title, message, confirmText, onConfirm) {
        const container = document.getElementById('modal-container');
        if (!container) return;

        container.innerHTML = `
            <div class="modal-content">
                <h3>${title}</h3>
                <p class="text-muted" style="margin-top: 1rem">${message}</p>
                <div class="modal-actions">
                    <button class="btn btn-ghost" id="modal-cancel">Cancel</button>
                    <button class="btn btn-primary" id="modal-confirm">${confirmText}</button>
                </div>
            </div>
        `;

        container.style.display = 'flex';

        document.getElementById('modal-cancel').onclick = () => {
            container.style.display = 'none';
        };

        document.getElementById('modal-confirm').onclick = () => {
            container.style.display = 'none';
            if (onConfirm) onConfirm();
        };
    }
};
