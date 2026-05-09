const App = {
    async init() {
        // Load sidebar and header components
        document.getElementById('sidebar-container').innerHTML = Sidebar.render();
        document.getElementById('header-container').innerHTML = Header.render();
        
        // Wait for accounts to populate header
        await Header.init();

        // Listen for hash changes
        window.addEventListener('hashchange', this.router.bind(this));
        
        // Initial route
        this.router();
    },

    router() {
        const hash = window.location.hash || '#dashboard';
        const contentDiv = document.getElementById('page-content');
        contentDiv.innerHTML = ''; // clear

        // Update active nav
        document.querySelectorAll('.nav-item').forEach(el => {
            el.classList.toggle('active', el.getAttribute('href') === hash);
        });

        switch(hash) {
            case '#dashboard':
                if(typeof renderDashboard === 'function') renderDashboard();
                break;
            case '#catalog':
                if(typeof renderCatalog === 'function') renderCatalog();
                break;
            case '#borrow':
                if(typeof renderBorrow === 'function') renderBorrow();
                break;
            case '#profile':
                if(typeof renderProfile === 'function') renderProfile();
                break;
            case '#admin':
                if(typeof renderAdmin === 'function') renderAdmin();
                break;
            case '#alerts':
                if(typeof renderAlerts === 'function') renderAlerts();
                break;
            default:
                if(typeof renderDashboard === 'function') renderDashboard();
        }
    }
};

window.addEventListener('DOMContentLoaded', () => App.init());
