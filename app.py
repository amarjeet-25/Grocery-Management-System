from flask import Flask, render_template, request, redirect, url_for
import json, os

app = Flask(__name__)

INVENTORY_FILE = "grocery_inventory.json"

# ------------------------------
# Load and Save functions
# ------------------------------
def load_inventory():
    if os.path.exists(INVENTORY_FILE):
        with open(INVENTORY_FILE, "r") as f:
            return json.load(f)
    return {}

def save_inventory(inventory):
    with open(INVENTORY_FILE, "w") as f:
        json.dump(inventory, f, indent=4)

# ------------------------------
# Routes
# ------------------------------
@app.route('/')
def home():
    inventory = load_inventory()
    return render_template("index.html", inventory=inventory)

@app.route('/add', methods=['POST'])
def add_item():
    name = request.form['name'].lower()
    price = float(request.form['price'])
    quantity = int(request.form['quantity'])
    inventory = load_inventory()
    inventory[name] = {"price": price, "quantity": quantity}
    save_inventory(inventory)
    return redirect(url_for('home'))

@app.route('/update/<item>', methods=['POST'])
def update_item(item):
    price = float(request.form['price'])
    quantity = int(request.form['quantity'])
    inventory = load_inventory()
    if item in inventory:
        inventory[item]['price'] = price
        inventory[item]['quantity'] = quantity
        save_inventory(inventory)
    return redirect(url_for('home'))

@app.route('/delete/<item>')
def delete_item(item):
    inventory = load_inventory()
    if item in inventory:
        del inventory[item]
        save_inventory(inventory)
    return redirect(url_for('home'))

@app.route('/search', methods=['POST'])
def search_item():
    query = request.form['query'].lower()
    inventory = load_inventory()
    results = {k: v for k, v in inventory.items() if query in k}
    return render_template("index.html", inventory=results, search_query=query)

@app.route('/billing', methods=['GET', 'POST'])
def billing():
    inventory = load_inventory()
    bill_items = []
    total = 0

    if request.method == 'POST':
        for item in inventory.keys():
            qty = request.form.get(item)
            if qty and qty.isdigit() and int(qty) > 0:
                qty = int(qty)
                if qty <= inventory[item]['quantity']:
                    price = inventory[item]['price'] * qty
                    total += price
                    bill_items.append((item.title(), qty, price))
                    inventory[item]['quantity'] -= qty
        save_inventory(inventory)
        return render_template("bill.html", bill_items=bill_items, total=total)

    return render_template("billing.html", inventory=inventory)

if __name__ == "__main__":
    app.run(debug=True)

