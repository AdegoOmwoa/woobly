function addItem() {
    const data = {
        super_category: document.getElementById('super_category').value.trim(),
        category: document.getElementById('category').value.trim(),
        subcategory: document.getElementById('subcategory').value.trim(),
        bales_count: parseInt(document.getElementById('bales_count').value) || 0,
        units_per_bale: parseInt(document.getElementById('units_per_bale').value) || 1,
        units_count: parseInt(document.getElementById('units_count').value) || 0,
        bale_cost: parseFloat(document.getElementById('bale_cost').value) || 0,
        selling_price: parseFloat(document.getElementById('selling_price').value) || 0,
        retail_bale_price: parseFloat(document.getElementById('retail_bale_price').value) || 0
    };
    
    if (!data.super_category || !data.category || !data.subcategory || data.units_per_bale <= 0) {
        alert('Required: Super Category, Category, Subcategory, Units per Bale');
        return;
    }
    
    fetch('/api/items', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    }).then(response => {
        if (response.ok) {
            alert('Item added!');
            document.querySelectorAll('input').forEach(i => i.value = '');
        } else {
            response.json().then(err => alert(err.error || 'Failed to add'));
        }
    }).catch(err => alert(err));
}