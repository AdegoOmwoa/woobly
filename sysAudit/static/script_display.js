function loadItems() {
    fetch('/api/items')
        .then(r => r.json())
        .then(items => {
            const tbody = document.querySelector('#items-table tbody');
            tbody.innerHTML = '';
            
            items.forEach(item => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td data-label="Category">${item.category}</td>
                    <td data-label="Subcategory">${item.subcategory}</td>
                    <td data-label="Bales">${item.bales_count}</td>
                    <td data-label="Units/Bale">${item.units_per_bale}</td>
                    <td data-label="Loose Units">${item.units_count}</td>
                    <td data-label="Health" class="health-${item.health}">${item.health.charAt(0).toUpperCase() + item.health.slice(1)}</td>
                    <td data-label="Profit">
                        <div class="profit-display">
                            KSh ${item.profit?.toFixed(2) || '0.00'}
                        </div>
                    </td>
                    <td data-label="Sell Bales"><input type="number" min="0" class="sell-bales" value="0"></td>
                    <td data-label="Sell Units"><input type="number" min="0" class="sell-units" value="0"></td>
                    <td>
                        <button onclick="sell(${item.id}, this)">Sell</button>
                    </td>
                `;
                tbody.appendChild(tr);
            });
        })
        .catch(err => console.error('Error loading items:', err));
}

function sell(id, btn) {
    const row = btn.closest('tr');
    const bales = parseInt(row.querySelector('.sell-bales').value) || 0;
    const units = parseInt(row.querySelector('.sell-units').value) || 0;
    
    if (bales === 0 && units === 0) {
        alert('Enter amount to sell');
        return;
    }
    
    fetch(`/api/items/${id}/sell`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ bales_sold: bales, units_sold: units })
    })
    .then(r => {
        if (r.ok) {
            loadItems();  // Refresh table
        } else {
            return r.json().then(err => alert(err.error || 'Failed to sell'));
        }
    })
    .catch(err => console.error('Sell error:', err));
}

// Load items when page opens
loadItems();