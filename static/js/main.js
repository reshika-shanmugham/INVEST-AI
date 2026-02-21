// Main JavaScript for Stock Investment App

// AI Assistant Functions
function toggleAIChat() {
    const chatContainer = document.getElementById('aiChatContainer');
    chatContainer.classList.toggle('active');
    
    // Focus on input when opened
    if (chatContainer.classList.contains('active')) {
        document.getElementById('aiInput').focus();
    }
}

function sendAIMessage() {
    const input = document.getElementById('aiInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    // Add user message to chat
    addMessageToChat(message, 'user');
    
    // Clear input
    input.value = '';
    
    // Simulate AI response (in real app, this would call the backend API)
    setTimeout(() => {
        const response = generateAIResponse(message);
        addMessageToChat(response, 'ai');
    }, 1000);
}

function addMessageToChat(message, type) {
    const chatMessages = document.getElementById('aiChatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;
    
    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    
    const paragraph = document.createElement('p');
    paragraph.innerHTML = message;
    contentDiv.appendChild(paragraph);
    
    messageDiv.appendChild(contentDiv);
    chatMessages.appendChild(messageDiv);
    
    // Scroll to bottom
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function generateAIResponse(message) {
    // Simulate AI responses (in real app, this would call the backend)
    const lowerMessage = message.toLowerCase();
    
    if (lowerMessage.includes('stock') || lowerMessage.includes('price')) {
        return `Based on current market analysis, I'd recommend looking at tech stocks like AAPL and MSFT which are showing strong momentum. Would you like me to provide specific predictions for any particular stock?`;
    } else if (lowerMessage.includes('buy') || lowerMessage.includes('invest')) {
        return `For investment decisions, I recommend:<br>1. Diversify your portfolio across sectors<br>2. Focus on companies with strong fundamentals<br>3. Consider long-term growth potential<br><br>Would you like me to analyze any specific stock?`;
    } else if (lowerMessage.includes('market') || lowerMessage.includes('trend')) {
        return `The current market sentiment is mixed with tech sector showing resilience. Key trends to watch:<br>• AI and machine learning companies<br>• Renewable energy sector<br>• Healthcare innovation<br><br>What specific sector interests you?`;
    } else {
        return `I'm here to help with your investment decisions! You can ask me about:<br>• Stock analysis and predictions<br>• Market trends<br>• Investment recommendations<br>• Portfolio advice<br><br>What would you like to know?`;
    }
}

// Allow Enter key to send messages
document.getElementById('aiInput')?.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        sendAIMessage();
    }
});

// Chart Functions
function createStockChart(canvasId, labels, prices, volumes) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Stock Price',
                data: prices,
                borderColor: 'rgb(59, 130, 246)',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4,
                pointRadius: 0,
                pointHoverRadius: 6,
                pointHoverBackgroundColor: 'rgb(59, 130, 246)',
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: 'rgba(30, 64, 175, 0.9)',
                    titleColor: 'white',
                    bodyColor: 'white',
                    borderColor: 'rgba(59, 130, 246, 0.5)',
                    borderWidth: 1,
                    padding: 12,
                    displayColors: false,
                    callbacks: {
                        label: function(context) {
                            return `Price: $${context.parsed.y.toFixed(2)}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    ticks: {
                        color: 'rgba(255, 255, 255, 0.7)'
                    }
                },
                y: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    ticks: {
                        color: 'rgba(255, 255, 255, 0.7)',
                        callback: function(value) {
                            return '$' + value.toFixed(2);
                        }
                    }
                }
            },
            interaction: {
                intersect: false,
                mode: 'index'
            }
        }
    });
}

function createVolumeChart(canvasId, labels, volumes) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Volume',
                data: volumes,
                backgroundColor: 'rgba(59, 130, 246, 0.6)',
                borderColor: 'rgb(59, 130, 246)',
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                }
            },
            scales: {
                x: {
                    display: false
                },
                y: {
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    },
                    ticks: {
                        color: 'rgba(255, 255, 255, 0.7)',
                        callback: function(value) {
                            return formatVolume(value);
                        }
                    }
                }
            }
        }
    });
}

function formatVolume(volume) {
    if (volume >= 1000000) {
        return (volume / 1000000).toFixed(1) + 'M';
    } else if (volume >= 1000) {
        return (volume / 1000).toFixed(1) + 'K';
    }
    return volume.toString();
}

// Real-time Data Updates
function updateStockPrices() {
    // This would connect to WebSocket in production
    // For demo, we'll simulate updates
    setInterval(() => {
        // Update random stock prices
        const priceElements = document.querySelectorAll('[data-stock-price]');
        priceElements.forEach(element => {
            const currentPrice = parseFloat(element.getAttribute('data-stock-price'));
            const changePercent = (Math.random() - 0.5) * 2; // -1% to +1%
            const newPrice = currentPrice * (1 + changePercent / 100);
            
            element.textContent = '$' + newPrice.toFixed(2);
            element.setAttribute('data-stock-price', newPrice.toFixed(2));
            
            // Update change percentage
            const changeElement = element.closest('[data-change-percent]');
            if (changeElement) {
                const currentChange = parseFloat(changeElement.getAttribute('data-change-percent'));
                const newChange = currentChange + changePercent;
                changeElement.setAttribute('data-change-percent', newChange.toFixed(2));
                
                const changeText = changeElement.querySelector('[data-change-text]');
                if (changeText) {
                    const icon = newChange >= 0 ? '↑' : '↓';
                    changeText.textContent = `${icon} ${Math.abs(newChange).toFixed(2)}%`;
                    changeText.className = newChange >= 0 ? 'price-positive' : 'price-negative';
                }
            }
        });
    }, 5000); // Update every 5 seconds
}

// Search Functionality
function setupSearch() {
    const searchInput = document.querySelector('input[name="search"]');
    if (!searchInput) return;
    
    let searchTimeout;
    searchInput.addEventListener('input', function(e) {
        clearTimeout(searchTimeout);
        
        const query = e.target.value.trim();
        if (query.length < 2) return;
        
        searchTimeout = setTimeout(() => {
            fetch(`/search/?q=${encodeURIComponent(query)}`)
                .then(response => response.json())
                .then(data => {
                    displaySearchResults(data.results);
                })
                .catch(error => console.error('Search error:', error));
        }, 300);
    });
}

function displaySearchResults(results) {
    // Display search results dropdown
    const searchResultsDiv = document.getElementById('searchResults');
    if (!searchResultsDiv) return;
    
    if (results.length === 0) {
        searchResultsDiv.style.display = 'none';
        return;
    }
    
    let html = '<div class="search-results-dropdown">';
    results.forEach(stock => {
        html += `
            <a href="/stock/${stock.symbol}/" class="search-result-item">
                <div class="stock-symbol">${stock.symbol}</div>
                <div class="stock-name">${stock.name}</div>
            </a>
        `;
    });
    html += '</div>';
    
    searchResultsDiv.innerHTML = html;
    searchResultsDiv.style.display = 'block';
}

// Watchlist Functions
function addToWatchlist(symbol) {
    fetch('/api/watchlist/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: JSON.stringify({ symbol: symbol })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showAlert('Added to watchlist!', 'success');
            updateWatchlistButton(symbol, true);
        }
    })
    .catch(error => console.error('Error:', error));
}

function removeFromWatchlist(symbol) {
    fetch(`/api/watchlist/${symbol}/`, {
        method: 'DELETE',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCookie('csrftoken')
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showAlert('Removed from watchlist', 'info');
            updateWatchlistButton(symbol, false);
        }
    })
    .catch(error => console.error('Error:', error));
}

function updateWatchlistButton(symbol, isInWatchlist) {
    const button = document.querySelector('[data-watchlist-button="' + symbol + '"]');
    if (!button) return;
    
    if (isInWatchlist) {
        button.innerHTML = '<i class="fas fa-star"></i> Remove';
        button.classList.remove('btn-outline-light');
        button.classList.add('btn-warning');
        button.onclick = () => removeFromWatchlist(symbol);
    } else {
        button.innerHTML = '<i class="far fa-star"></i> Add to Watchlist';
        button.classList.remove('btn-warning');
        button.classList.add('btn-outline-light');
        button.onclick = () => addToWatchlist(symbol);
    }
}

// Utility Functions
function getCookie(name) {
    const cookieValue = document.cookie
        .split(';')
        .find(cookie => cookie.trim().startsWith(name + '='));
    if (cookieValue) {
        return cookieValue.split('=')[1];
    }
    return null;
}

function showAlert(message, type = 'info') {
    // Create alert element
    const alert = document.createElement('div');
    alert.className = `alert alert-${type} alert-dismissible fade show`;
    alert.style.cssText = 'position: fixed; top: 100px; right: 20px; z-index: 9999; min-width: 300px;';
    alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alert);
    
    // Auto dismiss after 3 seconds
    setTimeout(() => {
        alert.classList.remove('show');
        setTimeout(() => alert.remove(), 150);
    }, 3000);
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    // Initialize search
    setupSearch();
    
    // Start real-time updates
    updateStockPrices();
    
    // Smooth scroll for navigation
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });
    
    // Add loading animation
    window.addEventListener('load', function() {
        document.body.classList.add('loaded');
    });
});

// Export functions for use in other files
window.StockApp = {
    toggleAIChat,
    sendAIMessage,
    createStockChart,
    createVolumeChart,
    addToWatchlist,
    removeFromWatchlist
};