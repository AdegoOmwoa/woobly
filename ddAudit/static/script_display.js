function loadItems() {
    fetch('/api/items')
        .then(r => r.json())
        .then(items => {
            const container = document.getElementById('inventory-accordion');
            container.innerHTML = '';

            // Group items by super_category
            const groups = {};
            items.forEach(item => {
                const sc = item.super_category || 'Uncategorized';
                if (!groups[sc]) groups[sc] = [];
                groups[sc].push(item);
            });

            // Create accordion for each super category
            Object.keys(groups).sort().forEach(superCat => {
                const groupItems = groups[superCat];
                const count = groupItems.length;

                const itemDiv = document.createElement('div');
                itemDiv.className = 'accordion-item';

                const header = document.createElement('div');
                header.className = 'accordion-header';
                header.innerHTML = `
                    ${superCat} <span style="color:#666; font-size:14px;">(${count} item${count !== 1 ? 's' : ''})</span>
                `;

                const content = document.createElement('div');
                content.className = 'accordion-content';

                // Mini table inside
                const table = document.createElement('table');
                table.innerHTML = `
                    <thead>
                        <tr>
                            <th>Category</th>
                            <th>Subcategory</th>
                            <th>Bales</th>
                            <th>Units/Bale</th>
                            <th>Loose Units</th>
                            <th>Health</th>
                            <th>Profit</th>
                            <th>Sell Bales</th>
                            <th>Sell Units</th>
                            <th>Action</th>
                        </tr>
                    </thead>
                    <tbody></tbody>
                `;

                const tbody = table.querySelector('tbody');

                groupItems.forEach(item => {
                    const tr = document.createElement('tr');
                    tr.innerHTML = `
                        <td data-label="Category">${item.category}</td>
                        <td data-label="Subcategory">${item.subcategory}</td>
                        <td data-label="Bales">${item.bales_count}</td>
                        <td data-label="Units/Bale">${item.units_per_bale}</td>
                        <td data-label="Loose Units">${item.units_count}</td>
                        <td data-label="Health" class="health-${item.health}">${item.health.charAt(0).toUpperCase() + item.health.slice(1)}</td>
                        <td data-label="Profit">
                            <div class="profit-display">KSh ${item.profit.toFixed(2)}</div>
                        </td>
                        <td data-label="Sell Bales"><input type="number" min="0" class="sell-bales" value="0"></td>
                        <td data-label="Sell Units"><input type="number" min="0" class="sell-units" value="0"></td>
                        <td><button onclick="sell(${item.id}, this)">Sell</button></td>
                    `;
                    tbody.appendChild(tr);
                });

                content.appendChild(table);

                // Toggle behavior
                header.addEventListener('click', () => {
                    content.classList.toggle('active');
                    header.classList.toggle('active');
                });

                itemDiv.appendChild(header);
                itemDiv.appendChild(content);
                container.appendChild(itemDiv);
            });
        })
        .catch(err => console.error('Load error:', err));
}

function sell(id, btn) {
    const row = btn.closest('tr');
    const bales = parseInt(row.querySelector('.sell-bales').value) || 0;
    const units = parseInt(row.querySelector('.sell-units').value) || 0;

    if (bales === 0 && units === 0) return alert('Enter amount to sell');

    fetch(`/api/items/${id}/sell`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ bales_sold: bales, units_sold: units })
    })
    .then(r => {
        if (r.ok) {
            loadItems();  // Refresh entire view
        } else {
            r.json().then(err => alert(err.error || 'Failed to sell'));
        }
    })
    .catch(err => alert('Sell error: ' + err));
}

loadItems();