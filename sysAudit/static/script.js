// static/script.js (for add page)
function addItem() {
    const data = {
        category: document.getElementById('category').value,
        subcategory: document.getElementById('subcategory').value,
        bales_count: document.getElementById('bales_count').value || 0,
        units_per_bale: document.getElementById('units_per_bale').value,
        units_count: document.getElementById('units_count').value || 0,
        bale_cost: document.getElementById('bale_cost').value || 0,
        unit_cost: document.getElementById('unit_cost').value || 0,
        landing_price: document.getElementById('landing_price').value || 0,
        selling_price: document.getElementById('selling_price').value || 0
    };
    
    if (!data.category || !data.subcategory || !data.units_per_bale) {
        alert('Required fields: category, subcategory, units per bale');
        return;
    }
    
    fetch('/api/items', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
    }).then(response => {
        if (response.ok) {
            alert('Item added!');
            // Clear form
            document.querySelectorAll('input').forEach(i => i.value = '');
        }
    });
}