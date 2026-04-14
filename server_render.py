from flask import Flask, render_template_string, request, jsonify
from flask_cors import CORS
import json
from datetime import datetime
import uuid
import os

app = Flask(__name__)

# ✅ CORS FORCÉ
CORS(app, 
    resources={r"/*": {"origins": "*"}},
    send_wildcard=True,
    supports_credentials=False
)

# Base de données
orders_db = {}

print("\n" + "="*70)
print("🚀 EuroStock SERVER - RENDER.COM VERSION")
print("="*70)
print("📍 Server: Running on port 5000")
print("📊 Dashboard: /admin/dashboard")
print("="*70 + "\n")

# ============ AFTER REQUEST ============
@app.after_request
def after_request(response):
    """Ajouter headers CORS après TOUTE réponse"""
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
    response.headers['Access-Control-Max-Age'] = '3600'
    return response

# ============ API ROUTES ============

@app.route('/api/order', methods=['POST', 'OPTIONS'])
def create_order():
    if request.method == 'OPTIONS':
        return '', 204
    
    try:
        data = request.get_json()
        print(f"✅ Commande reçue!")
        
        if not data or not data.get('name') or not data.get('email'):
            return jsonify({'success': False, 'error': 'Champs manquants'}), 400
        
        order_id = f"ES-{uuid.uuid4().hex[:8].upper()}"
        
        order_data = {
            'order_id': order_id,
            'timestamp': datetime.now().isoformat(),
            'name': data.get('name'),
            'email': data.get('email'),
            'phone': data.get('phone'),
            'telegram': data.get('telegram'),
            'address': data.get('address'),
            'country': data.get('country'),
            'city': data.get('city'),
            'zip': data.get('zip'),
            'amount': data.get('amount', 0),
            'status': 'pending'
        }
        
        orders_db[order_id] = order_data
        print(f"✅ Commande sauvegardée: {order_id}\n")
        
        return jsonify({
            'success': True,
            'order_id': order_id
        }), 201
        
    except Exception as e:
        print(f"❌ Erreur: {str(e)}\n")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/track/<order_id>', methods=['GET', 'OPTIONS'])
def track_order(order_id):
    if request.method == 'OPTIONS':
        return '', 204
    
    try:
        order_id = order_id.upper()
        
        if order_id in orders_db:
            return jsonify({
                'success': True,
                'order': orders_db[order_id]
            }), 200
        else:
            return jsonify({
                'success': False,
                'error': 'Commande non trouvée'
            }), 404
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/orders', methods=['GET', 'OPTIONS'])
def get_orders():
    if request.method == 'OPTIONS':
        return '', 204
    
    return jsonify({
        'success': True,
        'orders': list(orders_db.values()),
        'total': len(orders_db)
    }), 200

@app.route('/api/order/<order_id>/status', methods=['PUT', 'OPTIONS'])
def update_status(order_id):
    if request.method == 'OPTIONS':
        return '', 204
    
    if order_id not in orders_db:
        return jsonify({'success': False, 'error': 'Non trouvé'}), 404
    
    data = request.get_json()
    orders_db[order_id]['status'] = data.get('status', 'pending')
    
    return jsonify({
        'success': True,
        'message': 'Statut mis à jour'
    }), 200

# ============ DASHBOARD HTML ============

DASHBOARD_HTML = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>EuroStock Admin Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif;
            background: #0f0f0f;
            color: #fff;
            padding: 20px;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        .header {
            text-align: center;
            margin-bottom: 40px;
            border-bottom: 2px solid #f5a623;
            padding-bottom: 20px;
        }
        .header h1 {
            font-size: 32px;
            margin-bottom: 8px;
        }
        .header p {
            color: #888;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }
        .stat-card {
            background: #1a1a1a;
            border: 1px solid #333;
            border-radius: 10px;
            padding: 20px;
            text-align: center;
        }
        .stat-card .number {
            font-size: 32px;
            font-weight: 800;
            color: #f5a623;
            margin: 10px 0;
        }
        .stat-card .label {
            color: #888;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .orders-table {
            background: #1a1a1a;
            border: 1px solid #333;
            border-radius: 10px;
            overflow: hidden;
        }
        .table-header {
            background: #252525;
            padding: 20px;
            border-bottom: 1px solid #333;
            font-weight: 700;
            display: grid;
            grid-template-columns: 120px 150px 150px 100px 100px 80px;
            gap: 15px;
            align-items: center;
        }
        .table-row {
            padding: 15px 20px;
            border-bottom: 1px solid #333;
            display: grid;
            grid-template-columns: 120px 150px 150px 100px 100px 80px;
            gap: 15px;
            align-items: center;
            font-size: 13px;
        }
        .table-row:hover {
            background: #252525;
        }
        .order-id {
            color: #f5a623;
            font-weight: 600;
            font-family: monospace;
        }
        .status {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
            cursor: pointer;
        }
        .status.pending { background: rgba(234,179,8,0.2); color: #eab308; }
        .status.processing { background: rgba(59,130,246,0.2); color: #3b82f6; }
        .status.shipped { background: rgba(168,85,247,0.2); color: #a855f7; }
        .status.completed { background: rgba(34,197,94,0.2); color: #22c55e; }
        .amount {
            color: #f5a623;
            font-weight: 600;
        }
        .refresh-btn {
            background: #f5a623;
            color: #000;
            border: none;
            padding: 10px 20px;
            border-radius: 8px;
            cursor: pointer;
            font-weight: 600;
            margin-bottom: 20px;
        }
        .refresh-btn:hover {
            opacity: 0.9;
        }
        .empty {
            text-align: center;
            padding: 40px;
            color: #888;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 EuroStock Admin Dashboard</h1>
            <p>Manage all orders in real-time</p>
        </div>

        <div class="stats">
            <div class="stat-card">
                <div class="label">Total Orders</div>
                <div class="number" id="total-orders">0</div>
            </div>
            <div class="stat-card">
                <div class="label">Pending</div>
                <div class="number" id="pending-orders">0</div>
            </div>
            <div class="stat-card">
                <div class="label">Processing</div>
                <div class="number" id="processing-orders">0</div>
            </div>
            <div class="stat-card">
                <div class="label">Completed</div>
                <div class="number" id="completed-orders">0</div>
            </div>
        </div>

        <button class="refresh-btn" onclick="loadOrders()">🔄 Refresh</button>

        <div class="orders-table">
            <div class="table-header">
                <div>Order ID</div>
                <div>Customer</div>
                <div>Email</div>
                <div>Amount</div>
                <div>Status</div>
                <div>Date</div>
            </div>
            <div id="orders-list"></div>
        </div>
    </div>

    <script>
        const API = window.location.origin;

        async function loadOrders() {
            try {
                const res = await fetch(API + '/api/orders');
                const data = await res.json();
                
                if (!data.success) return;

                const orders = data.orders || [];
                
                document.getElementById('total-orders').textContent = orders.length;
                document.getElementById('pending-orders').textContent = orders.filter(o => o.status === 'pending').length;
                document.getElementById('processing-orders').textContent = orders.filter(o => o.status === 'processing').length;
                document.getElementById('completed-orders').textContent = orders.filter(o => o.status === 'completed').length;

                const list = document.getElementById('orders-list');
                if (orders.length === 0) {
                    list.innerHTML = '<div class="empty">No orders yet</div>';
                    return;
                }

                list.innerHTML = orders.map(o => `
                    <div class="table-row">
                        <div class="order-id">${o.order_id}</div>
                        <div>${o.name}</div>
                        <div>${o.email}</div>
                        <div class="amount">€${o.amount}</div>
                        <div class="status ${o.status}" onclick="changeStatus('${o.order_id}', '${o.status}')">
                            ${o.status}
                        </div>
                        <div>${new Date(o.timestamp).toLocaleDateString()}</div>
                    </div>
                `).join('');

            } catch (e) {
                console.error('Error loading orders:', e);
            }
        }

        async function changeStatus(orderId, currentStatus) {
            const statuses = ['pending', 'processing', 'shipped', 'completed'];
            const currentIndex = statuses.indexOf(currentStatus);
            const nextStatus = statuses[(currentIndex + 1) % statuses.length];

            try {
                const res = await fetch(API + '/api/order/' + orderId + '/status', {
                    method: 'PUT',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ status: nextStatus })
                });

                if (res.ok) {
                    loadOrders();
                }
            } catch (e) {
                console.error('Error updating status:', e);
            }
        }

        loadOrders();
        setInterval(loadOrders, 5000);
    </script>
</body>
</html>
'''

@app.route('/admin/dashboard')
def dashboard():
    return render_template_string(DASHBOARD_HTML)

@app.route('/')
def index():
    return jsonify({
        'message': '🚀 EuroStock Server on Render.com',
        'dashboard': '/admin/dashboard'
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)
