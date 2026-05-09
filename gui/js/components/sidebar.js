const Sidebar = {
    render() {
        return `
            <div class="sidebar">
                <a href="#dashboard" class="sidebar-logo">
                    📚 CampusLib
                </a>
                <nav class="sidebar-nav">
                    <a href="#dashboard" class="nav-item">
                        <span>📊</span> Dashboard
                    </a>
                    <a href="#catalog" class="nav-item">
                        <span>📖</span> Catalog
                    </a>
                    <a href="#borrow" class="nav-item">
                        <span>🔄</span> Borrow / Return
                    </a>
                    <a href="#profile" class="nav-item">
                        <span>👤</span> My Profile
                    </a>
                    <a href="#admin" class="nav-item" id="nav-admin" style="display:none;">
                        <span>⚙️</span> Admin Panel
                    </a>
                    <a href="#alerts" class="nav-item">
                        <span>🔔</span> Live Alerts
                    </a>
                </nav>
            </div>
        `;
    }
};
