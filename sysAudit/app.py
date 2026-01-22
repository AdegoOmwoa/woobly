# app.py
from flask import Flask, render_template, request, jsonify
from database import get_db_connection

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/display')
def display():
    return render_template('display.html')

# API: Add item
@app.route('/api/items', methods=['POST'])
def add_item():
    data = request.json
    category = data['category']
    subcategory = data['subcategory']
    bales_count = int(data['bales_count'])
    units_per_bale = int(data['units_per_bale'])
    units_count = int(data['units_count'])
    bale_cost = float(data['bale_cost'])
    unit_cost = float(data['unit_cost'])
    landing_price = float(data['landing_price'])
    selling_price = float(data['selling_price'])
    
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO items (category, subcategory, bales_count, units_per_bale, units_count, bale_cost, unit_cost, landing_price, selling_price)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (category, subcategory, bales_count, units_per_bale, units_count, bale_cost, unit_cost, landing_price, selling_price))
    conn.commit()
    new_id = c.lastrowid
    conn.close()
    return jsonify({'id': new_id}), 201

# API: Get all items
@app.route('/api/items', methods=['GET'])
def get_items():
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM items').fetchall()
    conn.close()
    
    result = []
    for item in items:
        total_units = (item['bales_count'] * item['units_per_bale']) + item['units_count']
        max_units = total_units  # For health, assume current is compared to some max; here simplistic as 100% if full, but adjust if needed
        availability = 100 if max_units == 0 else (total_units / max_units) * 100  # Always 100% unless we track initial; for now, assume health based on stock >0 or something; user vague, so >80% arbitrary
        health = 'strong' if availability > 80 else 'weak'
        color = 'blue' if health == 'strong' else 'orange'
        
        operating_cost = (item['bales_count'] * item['bale_cost']) + (item['units_count'] * item['unit_cost'])
        profit_per_unit = item['selling_price'] - item['landing_price']

        # Inside get_items()
        result.append({
            'id': item['id'],
            'category': item['category'],
            'subcategory': item['subcategory'],
            'bales_count': item['bales_count'],
            'units_per_bale': item['units_per_bale'],
            'units_count': item['units_count'],
            'health': health,
            'color': color,
            'profit': (item['bales_count'] + item['units_count'] / item['units_per_bale']) * (item['selling_price'] - item['landing_price'])  # simple total profit estimate
        })
    return jsonify(result)

# API: Sell (update stock)
@app.route('/api/items/<int:item_id>/sell', methods=['POST'])
def sell_item(item_id):
    data = request.json
    bales_sold = int(data.get('bales_sold', 0))
    units_sold = int(data.get('units_sold', 0))
    
    conn = get_db_connection()
    c = conn.cursor()
    
    item = c.execute('SELECT bales_count, units_per_bale, units_count FROM items WHERE id = ?', (item_id,)).fetchone()
    if not item:
        conn.close()
        return jsonify({'error': 'Item not found'}), 404
    
    avail_bales = item['bales_count']
    avail_units = item['units_count'] + (avail_bales * item['units_per_bale'])  # Total units equiv
    
    sold_units_equiv = (bales_sold * item['units_per_bale']) + units_sold
    if sold_units_equiv > avail_units:
        conn.close()
        return jsonify({'error': 'Insufficient stock'}), 400
    
    # Update stock: first deduct from loose units, then bales if needed
    new_units = item['units_count'] - units_sold
    extra_bales_to_deduct = 0
    while new_units < 0:
        extra_bales_to_deduct += 1
        new_units += item['units_per_bale']
    
    new_bales = item['bales_count'] - bales_sold - extra_bales_to_deduct
    
    c.execute('UPDATE items SET bales_count = ?, units_count = ? WHERE id = ?',
              (new_bales, new_units, item_id))
    
    # Log sale
    c.execute('INSERT INTO sales (item_id, bales_sold, units_sold) VALUES (?, ?, ?)',
              (item_id, bales_sold, units_sold))
    
    conn.commit()
    conn.close()
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)