import csv
import json
import os
from datetime import datetime

folder = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(folder, "products.csv")
inventory_path = os.path.join(folder, "inventory.json")
transactions_path = os.path.join(folder, "transactions.json")

products = []
transactions = []


def load_from_csv():
    file = open(csv_path, "r")
    reader = csv.DictReader(file)
    for row in reader:
        item = {
            "product_id": row["product_id"],
            "product_name": row["product_name"],
            "price": float(row["price"]),
            "stock": int(row["stock"])
        }
        products.append(item)
    file.close()


def save_inventory():
    file = open(inventory_path, "w")
    json.dump(products, file, indent=4)
    file.close()


def save_transactions():
    file = open(transactions_path, "w")
    json.dump(transactions, file, indent=4)
    file.close()


def load_data():
    if os.path.exists(inventory_path):
        try:
            file = open(inventory_path, "r")
            data = json.load(file)
            file.close()
            for item in data:
                products.append(item)
        except:
            print("Could not read inventory.json, loading products.csv instead.")
            products.clear()
            load_from_csv()
    else:
        try:
            load_from_csv()
            save_inventory()
        except FileNotFoundError:
            print("Cannot find products.csv. Put it in the same folder as this program.")
            return False

    if os.path.exists(transactions_path):
        try:
            file = open(transactions_path, "r")
            data = json.load(file)
            file.close()
            for t in data:
                transactions.append(t)
        except:
            print("Could not read transactions.json, starting with no transactions.")
    return True


def display_products():
    print("\nID      Product         Price       Stock")
    print("-------------------------------------------")
    for p in products:
        print(p["product_id"].ljust(8) + p["product_name"].ljust(16) +
              str(p["price"]).ljust(12) + str(p["stock"]))


def find_product(product_id):
    for p in products:
        if p["product_id"] == product_id.upper():
            return p
    raise ValueError("Product ID " + product_id + " does not exist.")


def get_discount(total):
    if total >= 10000:
        return 0.15
    elif total >= 5000:
        return 0.10
    elif total >= 2000:
        return 0.05
    else:
        return 0.0


def print_receipt(t):
    print("\n==============================================")
    print("          COMPUTER ACCESSORIES STORE")
    print("                  RECEIPT")
    print("==============================================")
    print("Transaction ID:", t["transaction_id"])
    print("Date:", t["date"])
    print("----------------------------------------------")
    print("Item".ljust(15) + "Qty".ljust(6) + "Price".ljust(12) + "Subtotal")
    for item in t["items"]:
        print(item["product_name"].ljust(15) + str(item["quantity"]).ljust(6) +
              str(item["price"]).ljust(12) + str(item["subtotal"]))
    print("----------------------------------------------")
    print("Total:", t["total"])
    print("Discount (" + str(int(t["discount_rate"] * 100)) + "%):", t["discount_amount"])
    print("Amount to pay:", t["amount_due"])
    print("==============================================")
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
                if len(cart) == 0:
                    raise ValueError("Your cart is empty.")
                break

            product = find_product(pid)

            if product["stock"] == 0:
                raise ValueError(product["product_name"] + " is out of stock.")

            qty_text = input("Quantity: ").strip()
            try:
                qty = int(qty_text)
            except ValueError:
                raise ValueError("Quantity must be a whole number.")

            if qty <= 0:
                raise ValueError("Quantity must be more than 0.")

            already_in_cart = None
            for item in cart:
                if item["product_id"] == product["product_id"]:
                    already_in_cart = item

            total_qty = qty
            if already_in_cart != None:
                total_qty = qty + already_in_cart["quantity"]

            if total_qty > product["stock"]:
                raise ValueError("Not enough stock. Only " + str(product["stock"]) +
                                 " " + product["product_name"] + " left.")

            if already_in_cart != None:
                already_in_cart["quantity"] = total_qty
                already_in_cart["subtotal"] = total_qty * product["price"]
            else:
                cart.append({
                    "product_id": product["product_id"],
                    "product_name": product["product_name"],
                    "price": product["price"],
                    "quantity": qty,
                    "subtotal": qty * product["price"]
                })
            print("Added to cart.")

        except ValueError as e:
            print("Error:", e)

    total = 0
    for item in cart:
        total = total + item["subtotal"]

    rate = get_discount(total)
    discount_amount = round(total * rate, 2)
    amount_due = round(total - discount_amount, 2)

    for item in cart:
        product = find_product(item["product_id"])
        product["stock"] = product["stock"] - item["quantity"]

    transaction = {
        "transaction_id": "T" + str(len(transactions) + 1).zfill(4),
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "items": cart,
        "total": total,
        "discount_rate": rate,
        "discount_amount": discount_amount,
        "amount_due": amount_due
    }
    transactions.append(transaction)

    save_transactions()
    save_inventory()
    print_receipt(transaction)


def restock():
    try:
        pid = input("Product ID to restock: ").strip()
        product = find_product(pid)

        try:
            amount = int(input("How many to add: ").strip())
        except ValueError:
            raise ValueError("Amount must be a whole number.")

        if amount <= 0:
            raise ValueError("Amount must be more than 0.")

        product["stock"] = product["stock"] + amount
        save_inventory()
        print("Done. " + product["product_name"] + " stock is now " + str(product["stock"]))
    except ValueError as e:
        print("Error:", e)


def sales_summary():
    if len(transactions) == 0:
        print("\nNo sales yet.")
        return

    total_sales = 0
    total_discount = 0
    total_revenue = 0
    units_sold = {}

    for t in transactions:
        total_sales = total_sales + t["total"]
        total_discount = total_discount + t["discount_amount"]
        total_revenue = total_revenue + t["amount_due"]
        for item in t["items"]:
            name = item["product_name"]
            if name in units_sold:
                units_sold[name] = units_sold[name] + item["quantity"]
            else:
                units_sold[name] = item["quantity"]

    best = ""
    best_qty = 0
    for name in units_sold:
        if units_sold[name] > best_qty:
            best_qty = units_sold[name]
            best = name

    print("\n========== SALES SUMMARY ==========")
    print("Number of transactions:", len(transactions))
    print("Total sales (before discount):", round(total_sales, 2))
    print("Total discounts given:", round(total_discount, 2))
    print("Total revenue:", round(total_revenue, 2))
    print("Best selling product:", best, "(" + str(best_qty) + " sold)")
    print("\nUnits sold per product:")
    for name in units_sold:
        print("  " + name + ": " + str(units_sold[name]))
    print("===================================")


def main():
    if load_data() == False:
        return

    while True:
        print("\n===== COMPUTER ACCESSORIES STORE =====")
        print("1. Display products")
        print("2. Buy products")
        print("3. Restock product (Admin)")
        print("4. Sales summary")
        print("5. Exit")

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
            save_inventory()
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please enter 1 to 5.")


main()