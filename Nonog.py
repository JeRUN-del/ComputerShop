import csv
import json
import os
from datetime import datetime

folder = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(folder, "products.csv")
inv_path = os.path.join(folder, "inventory.json")
txn_path = os.path.join(folder, "transactions.json")

products = []
transactions = []


def save(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=4)


def load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def load_data():
    data = load(inv_path)
    if data:
        products.extend(data)
    else:
        try:
            with open(csv_path) as f:
                for r in csv.DictReader(f):
                    products.append({"product_id": r["product_id"], "product_name": r["product_name"],
                                     "price": float(r["price"]), "stock": int(r["stock"])})
        except FileNotFoundError:
            print("Cannot find products.csv. Put it in the same folder as this program.")
            return False
        save(inv_path, products)
    transactions.extend(load(txn_path) or [])
    return True


def display_products():
    print("\nID      Product         Price       Stock")
    print("-" * 43)
    for p in products:
        print(p["product_id"].ljust(8) + p["product_name"].ljust(16) + str(p["price"]).ljust(12) + str(p["stock"]))


def find_product(pid):
    for p in products:
        if p["product_id"] == pid.upper():
            return p
    raise ValueError("Product ID " + pid + " does not exist.")


def get_quantity(text="Quantity: "):
    try:
        qty = int(input(text))
    except ValueError:
        raise ValueError("Quantity must be a whole number.")
    if qty <= 0:
        raise ValueError("Quantity must be more than 0.")
    return qty


def get_discount(total):
    if total >= 10000:
        return 0.15
    if total >= 5000:
        return 0.10
    if total >= 2000:
        return 0.05
    return 0.0


def print_receipt(t):
    print("\n" + "=" * 46)
    print("          COMPUTER ACCESSORIES STORE")
    print("                  RECEIPT")
    print("=" * 46)
    print("Transaction ID:", t["transaction_id"])
    print("Date:", t["date"])
    print("-" * 46)
    print("Item".ljust(15) + "Qty".ljust(6) + "Price".ljust(12) + "Subtotal")
    for i in t["items"]:
        print(i["product_name"].ljust(15) + str(i["quantity"]).ljust(6) + str(i["price"]).ljust(12) + str(i["subtotal"]))
    print("-" * 46)
    print("Total:", t["total"])
    print("Discount (" + str(int(t["discount_rate"] * 100)) + "%):", t["discount_amount"])
    print("Amount to pay:", t["amount_due"])
    print("=" * 46)
    print("Thank you for shopping!")


def buy_products():
    cart = []
    print("\nType the product ID and quantity.")
    print("Type 'done' to checkout or 'cancel' to stop.")
    while True:
        try:
            pid = input("\nProduct ID: ").strip()
            if pid.lower() == "cancel":
                print("Transaction cancelled.")
                return
            if pid.lower() == "done":
                if not cart:
                    raise ValueError("Your cart is empty.")
                break
            p = find_product(pid)
            if p["stock"] == 0:
                raise ValueError(p["product_name"] + " is out of stock.")
            qty = get_quantity()
            line = next((i for i in cart if i["product_id"] == p["product_id"]), None)
            if qty + (line["quantity"] if line else 0) > p["stock"]:
                raise ValueError("Not enough stock. Only " + str(p["stock"]) + " " + p["product_name"] + " left.")
            if line:
                line["quantity"] += qty
                line["subtotal"] = line["quantity"] * p["price"]
            else:
                cart.append({"product_id": p["product_id"], "product_name": p["product_name"],
                             "price": p["price"], "quantity": qty, "subtotal": qty * p["price"]})
            print("Added to cart.")
        except ValueError as e:
            print("Error:", e)

    total = sum(i["subtotal"] for i in cart)
    rate = get_discount(total)
    discount = round(total * rate, 2)
    for i in cart:
        find_product(i["product_id"])["stock"] -= i["quantity"]
    t = {"transaction_id": "T" + str(len(transactions) + 1).zfill(4),
         "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
         "items": cart, "total": total, "discount_rate": rate,
         "discount_amount": discount, "amount_due": round(total - discount, 2)}
    transactions.append(t)
    save(txn_path, transactions)
    save(inv_path, products)
    print_receipt(t)


def restock():
    try:
        p = find_product(input("Product ID to restock: ").strip())
        p["stock"] += get_quantity("How many to add: ")
        save(inv_path, products)
        print("Done. " + p["product_name"] + " stock is now " + str(p["stock"]))
    except ValueError as e:
        print("Error:", e)


def sales_summary():
    if not transactions:
        print("\nNo sales yet.")
        return
    units = {}
    for t in transactions:
        for i in t["items"]:
            units[i["product_name"]] = units.get(i["product_name"], 0) + i["quantity"]
    best = max(units, key=units.get)
    print("\n========== SALES SUMMARY ==========")
    print("Number of transactions:", len(transactions))
    print("Total sales (before discount):", round(sum(t["total"] for t in transactions), 2))
    print("Total discounts given:", round(sum(t["discount_amount"] for t in transactions), 2))
    print("Total revenue:", round(sum(t["amount_due"] for t in transactions), 2))
    print("Best selling product:", best, "(" + str(units[best]) + " sold)")
    print("\nUnits sold per product:")
    for name in units:
        print("  " + name + ": " + str(units[name]))
    print("===================================")


def main():
    if not load_data():
        return
    while True:
        print("\n===== COMPUTER ACCESSORIES STORE =====")
        print("1. Display products\n2. Buy products\n3. Restock product (Admin)\n4. Sales summary\n5. Exit")
        try:
            choice = input("Enter choice: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if choice == "1":
            display_products()
        elif choice == "2":
            buy_products()
        elif choice == "3":
            restock()
        elif choice == "4":
            sales_summary()
        elif choice == "5":
            save(inv_path, products)
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1 to 5.")


main()