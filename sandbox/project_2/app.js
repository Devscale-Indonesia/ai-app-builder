// Expenses Tracker - IDR App
class ExpenseTracker {
    constructor() {
        this.expenses = [];
        this.init();
    }

    init() {
        this.loadExpenses();
        this.setupEventListeners();
        this.setDefaultDate();
        this.renderExpenses();
        this.updateTotal();
    }

    setupEventListeners() {
        // Form submission
        document.getElementById('expense-form').addEventListener('submit', (e) => {
            e.preventDefault();
            this.addExpense();
        });
    }

    setDefaultDate() {
        // Set today's date as default
        const today = new Date().toISOString().split('T')[0];
        document.getElementById('date').value = today;
    }

    addExpense() {
        const description = document.getElementById('description').value.trim();
        const amount = parseFloat(document.getElementById('amount').value);
        const date = document.getElementById('date').value;

        if (!description || amount <= 0 || !date) {
            alert('Please fill in all fields with valid values.');
            return;
        }

        const expense = {
            id: Date.now().toString(),
            description: description,
            amount: amount,
            date: date
        };

        this.expenses.push(expense);
        this.saveExpenses();
        this.renderExpenses();
        this.updateTotal();

        // Clear form
        document.getElementById('expense-form').reset();
        this.setDefaultDate();

        // Show success message
        this.showNotification('Expense added successfully!', 'success');
    }

    deleteExpense(id) {
        this.expenses = this.expenses.filter(expense => expense.id !== id);
        this.saveExpenses();
        this.renderExpenses();
        this.updateTotal();
        this.showNotification('Expense deleted!', 'warning');
    }

    formatCurrency(amount) {
        return new Intl.NumberFormat('id-ID', {
            style: 'currency',
            currency: 'IDR',
            minimumFractionDigits: 0,
            maximumFractionDigits: 0
        }).format(amount);
    }

    formatDate(dateString) {
        const options = {
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        };
        return new Date(dateString).toLocaleDateString('id-ID', options);
    }

    renderExpenses() {
        const expensesList = document.getElementById('expenses-list');
        const noExpenses = document.getElementById('no-expenses');

        if (this.expenses.length === 0) {
            expensesList.innerHTML = '';
            noExpenses.style.display = 'block';
            return;
        }

        noExpenses.style.display = 'none';

        // Sort expenses by date (newest first)
        const sortedExpenses = this.expenses.sort((a, b) => new Date(b.date) - new Date(a.date));

        expensesList.innerHTML = sortedExpenses.map(expense => `
            <div class="expense-item" data-id="${expense.id}">
                <div class="expense-info">
                    <div class="expense-description">${this.escapeHtml(expense.description)}</div>
                    <div class="expense-date">${this.formatDate(expense.date)}</div>
                </div>
                <div class="expense-amount">${this.formatCurrency(expense.amount)}</div>
                <button class="delete-btn" onclick="expenseTracker.deleteExpense('${expense.id}')">
                    ✕
                </button>
            </div>
        `).join('');
    }

    updateTotal() {
        const total = this.expenses.reduce((sum, expense) => sum + expense.amount, 0);
        document.getElementById('total-amount').textContent = this.formatCurrency(total);
    }

    saveExpenses() {
        localStorage.setItem('expenses', JSON.stringify(this.expenses));
    }

    loadExpenses() {
        const saved = localStorage.getItem('expenses');
        if (saved) {
            this.expenses = JSON.parse(saved);
        }
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    showNotification(message, type) {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;

        // Add styles
        Object.assign(notification.style, {
            position: 'fixed',
            top: '20px',
            right: '20px',
            background: type === 'success' ? '#10b981' : '#f59e0b',
            color: 'white',
            padding: '1rem 1.5rem',
            borderRadius: '8px',
            boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1)',
            zIndex: '1000',
            fontWeight: '600',
            animation: 'slideInRight 0.3s ease-out'
        });

        document.body.appendChild(notification);

        // Remove notification after 3 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOutRight 0.3s ease-in';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }, 3000);
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.expenseTracker = new ExpenseTracker();
});

// Add notification animations CSS
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }

    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);