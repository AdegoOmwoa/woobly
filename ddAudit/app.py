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

@app.route('/api/items', methods=['POST'])
def add_item():
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        super_category = data.get('super_category', 'Uncategorized')
        category = data.get('category', '')
        subcategory = data.get('subcategory', '')
        bales_count = int(data.get('bales_count', 0))
        units_per_bale = int(data.get('units_per_bale', 1))
        units_count = int(data.get('units_count', 0))
        bale_cost = float(data.get('bale_cost', 0))
        selling_price = float(data.get('selling_price', 0))
        retail_bale_price = float(data.get('retail_bale_price', 0))     # ← new
        
        if not subcategory or units_per_bale <= 0:
            return jsonify({'error': 'Subcategory and Units per Bale required'}), 400
        
        conn = get_db_connection()
        c = conn.cursor()
        
        c.execute('''
            INSERT INTO items (
                super_category, category, subcategory, bales_count, 
                units_per_bale, units_count, bale_cost, selling_price,
                retail_bale_price
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (super_category, category, subcategory, bales_count, units_per_bale, 
              units_count, bale_cost, selling_price, retail_bale_price))
        
        conn.commit()
        new_id = c.lastrowid
        conn.close()
        
        return jsonify({'id': new_id}), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/items', methods=['GET'])
def get_items():
    try:
        conn = get_db_connection()
        rows = conn.execute('SELECT * FROM items').fetchall()
        
        result = []
        for row in rows:
            item = dict(row)
            
            cost_per_unit = item['bale_cost'] / item['units_per_bale'] if item['units_per_bale'] > 0 else 0
            
            # Get all sales for this item
            sales_rows = conn.execute('''
                SELECT bales_sold, units_sold
                FROM sales 
                WHERE item_id = ?
            ''', (item['id'],)).fetchall()
            
            total_profit = 0.0
            
            for sale in sales_rows:
                bale_profit = (item['retail_bale_price'] - item['bale_cost']) * sale['bales_sold']
                unit_profit = (item['selling_price'] - cost_per_unit) * sale['units_sold']
                total_profit += bale_profit + unit_profit
            
            # Health (your existing logic or simplified)
            total_units = (item['bales_count'] * item['units_per_bale']) + item['units_count']
            health = 'strong' if total_units > 0 else 'weak'  # or your 80% rule
            
            result.append({
                'id': item['id'],
                'super_category': item['super_category'],
                'category': item['category'],
                'subcategory': item['subcategory'],
                'bales_count': item['bales_count'],
                'units_per_bale': item['units_per_bale'],
                'units_count': item['units_count'],
                'health': health,
                'profit': total_profit
            })
        
        conn.close()
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/items/<int:item_id>/sell', methods=['POST'])
def sell_item(item_id):
    try:
        data = request.json
        bales_sold = int(data.get('bales_sold', 0))
        units_sold = int(data.get('units_sold', 0))
        
        conn = get_db_connection()
        c = conn.cursor()
        
        item = c.execute('SELECT bales_count, units_per_bale, units_count FROM items WHERE id = ?', (item_id,)).fetchone()
        if not item:
            return jsonify({'error': 'Item not found'}), 404
        
        avail_bales = item['bales_count']
        avail_units = item['units_count'] + (avail_bales * item['units_per_bale'])
        sold_equiv = (bales_sold * item['units_per_bale']) + units_sold
        
        if sold_equiv > avail_units:
            return jsonify({'error': 'Insufficient stock'}), 400
        
        new_units = item['units_count'] - units_sold
        extra_bales_deduct = 0
        while new_units < 0:
            extra_bales_deduct += 1
            new_units += item['units_per_bale']
        
        new_bales = item['bales_count'] - bales_sold - extra_bales_deduct
        
        c.execute('UPDATE items SET bales_count = ?, units_count = ? WHERE id = ?',
                  (new_bales, new_units, item_id))
        
        c.execute('INSERT INTO sales (item_id, bales_sold, units_sold) VALUES (?, ?, ?)',
                  (item_id, bales_sold, units_sold))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)