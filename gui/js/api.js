// Global API handler
const API = {
    baseUrl: '/api',
    
    // Store current account
    currentAccount: localStorage.getItem('selectedAccount') || '',

    setAccount(address) {
        this.currentAccount = address;
        localStorage.setItem('selectedAccount', address);
        window.dispatchEvent(new Event('accountChanged'));
    },

    async request(endpoint, options = {}) {
        const url = `${this.baseUrl}${endpoint}`;
        
        try {
            const response = await fetch(url, options);
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || 'API Request Failed');
            }
            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },

    get(endpoint) {
        return this.request(endpoint);
    },

    post(endpoint, body) {
        // Automatically inject current account into body
        if (this.currentAccount && typeof body === 'object') {
            body.account = body.account || this.currentAccount;
        }
        
        return this.request(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        });
    },

    put(endpoint, body) {
        if (this.currentAccount && typeof body === 'object') {
            body.account = body.account || this.currentAccount;
        }

        return this.request(endpoint, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        });
    }
};
