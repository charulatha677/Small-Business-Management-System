
import os
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
from decimal import Decimal, InvalidOperation


# ---------------- DATABASE CONNECTION ----------------

def connect_db():
    password = os.getenv("DB_PASSWORD")

    if not password:
        raise RuntimeError(
            "DB_PASSWORD is not set. Set your MySQL password in the environment."
        )

    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=password,
        database="small_business_db"
    )


# ---------------- COMMON INPUT FUNCTIONS ----------------

def get_int(message, minimum=None):
    while True:
        try:
            value = int(input(message))

            if minimum is not None and value < minimum:
                print(f"Enter a number greater than or equal to {minimum}.")
                continue

            return value

        except ValueError:
            print("Please enter a valid number.")


def get_decimal(message, minimum=None, allow_blank=False):
    while True:
        value = input(message).strip()

        if allow_blank and value == "":
            return None

        try:
            number = Decimal(value)

            if not number.is_finite():
                print("Enter a valid amount.")
                continue

            if minimum is not None and number < minimum:
                print(f"Amount must be at least {minimum}.")
                continue

            return number

        except InvalidOperation:
            print("Please enter a valid amount.")


# ---------------- PRODUCT MANAGEMENT ----------------

def view_products():
    db = connect_db()
    cursor = db.cursor()

    try:
        cursor.execute("""
            SELECT product_id, product_name, category,
                   price, purchase_cost, stock_quantity
            FROM products
            ORDER BY product_id
        """)

        products = cursor.fetchall()

        print("\n========== PRODUCT LIST ==========")

        if not products:
            print("No products found.")
            return

        print("-" * 100)
        print(
            f"{'ID':<6}{'Product Name':<22}{'Category':<20}"
            f"{'Price':<12}{'Purchase Cost':<17}{'Stock':<10}"
        )
        print("-" * 100)

        for p in products:
            cost = str(p[4]) if p[4] is not None else "N/A"

            print(
                f"{p[0]:<6}{p[1]:<22}{str(p[2] or ''):<20}"
                f"{str(p[3]):<12}{cost:<17}{p[5]:<10}"
            )

        print("-" * 100)

    finally:
        cursor.close()
        db.close()


def add_product():
    print("\n========== ADD PRODUCT ==========")

    name = input("Product Name: ").strip()
    if not name:
        print("Product name cannot be empty.")
        return

    category = input("Category: ").strip()
    price = get_decimal("Selling Price: ", minimum=Decimal("0"))
    cost = get_decimal(
        "Purchase Cost (press Enter if unknown): ",
        minimum=Decimal("0"),
        allow_blank=True
    )
    stock = get_int("Stock Quantity: ", minimum=0)

    db = connect_db()
    cursor = db.cursor()

    try:
        cursor.execute("""
            INSERT INTO products
            (product_name, category, price, purchase_cost, stock_quantity)
            VALUES (%s, %s, %s, %s, %s)
        """, (name, category or None, price, cost, stock))

        db.commit()
        print("Product added successfully.")

    finally:
        cursor.close()
        db.close()


def update_product():
    view_products()

    product_id = get_int("\nEnter Product ID to update: ", minimum=1)

    db = connect_db()
    cursor = db.cursor()

    try:
        cursor.execute(
            "SELECT product_name FROM products WHERE product_id = %s",
            (product_id,)
        )

        if cursor.fetchone() is None:
            print("Product not found.")
            return

        while True:
            print("\n========== UPDATE PRODUCT ==========")
            print("1. Product Name")
            print("2. Category")
            print("3. Selling Price")
            print("4. Purchase Cost")
            print("5. Stock Quantity")
            print("6. Back")

            choice = input("Enter your choice: ").strip()

            fields = {
                "1": "product_name",
                "2": "category",
                "3": "price",
                "4": "purchase_cost",
                "5": "stock_quantity"
            }

            if choice == "6":
                break

            if choice not in fields:
                print("Invalid choice.")
                continue

            column = fields[choice]

            if choice == "1":
                value = input("Enter new product name: ").strip()
                if not value:
                    print("Product name cannot be empty.")
                    continue

            elif choice == "2":
                value = input("Enter new category: ").strip() or None

            elif choice == "3":
                value = get_decimal(
                    "Enter new selling price: ",
                    minimum=Decimal("0")
                )

            elif choice == "4":
                value = get_decimal(
                    "Enter new purchase cost (Enter to clear): ",
                    minimum=Decimal("0"),
                    allow_blank=True
                )

            else:
                value = get_int("Enter new stock quantity: ", minimum=0)

            cursor.execute(
                f"UPDATE products SET {column} = %s WHERE product_id = %s",
                (value, product_id)
            )

            db.commit()
            print("Product updated successfully.")

    finally:
        cursor.close()
        db.close()


def delete_product():
    view_products()

    product_id = get_int("\nEnter Product ID to delete: ", minimum=1)

    confirm = input("Are you sure you want to delete this product? (yes/no): ")

    if confirm.lower() != "yes":
        print("Deletion cancelled.")
        return

    db = connect_db()
    cursor = db.cursor()

    try:
        cursor.execute(
            "DELETE FROM products WHERE product_id = %s",
            (product_id,)
        )

        db.commit()

        if cursor.rowcount:
            print("Product deleted successfully.")
        else:
            print("Product not found.")

    except mysql.connector.IntegrityError:
        db.rollback()
        print("Cannot delete this product because it is used in previous sales.")

    finally:
        cursor.close()
        db.close()


def product_menu():
    while True:
        print("\n========== PRODUCT MANAGEMENT ==========")
        print("1. Add Product")
        print("2. View Products")
        print("3. Update Product")
        print("4. Delete Product")
        print("5. Back")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_product()
        elif choice == "2":
            view_products()
        elif choice == "3":
            update_product()
        elif choice == "4":
            delete_product()
        elif choice == "5":
            break
        else:
            print("Invalid choice.")


# ---------------- CUSTOMER MANAGEMENT ----------------

def view_customers():
    db = connect_db()
    cursor = db.cursor()

    try:
        cursor.execute("""
            SELECT customer_id, customer_name, phone, email
            FROM customers
            ORDER BY customer_id
        """)

        customers = cursor.fetchall()

        print("\n========== CUSTOMER LIST ==========")

        if not customers:
            print("No customers found.")
            return

        print("-" * 85)
        print(f"{'ID':<8}{'Customer Name':<25}{'Phone':<20}{'Email':<30}")
        print("-" * 85)

        for c in customers:
            print(
                f"{c[0]:<8}{c[1]:<25}"
                f"{str(c[2] or ''):<20}{str(c[3] or ''):<30}"
            )

        print("-" * 85)

    finally:
        cursor.close()
        db.close()


def add_customer():
    print("\n========== ADD CUSTOMER ==========")

    name = input("Customer Name: ").strip()

    if not name:
        print("Customer name cannot be empty.")
        return

    phone = input("Phone Number (optional): ").strip() or None
    email = input("Email (optional): ").strip() or None

    db = connect_db()
    cursor = db.cursor()

    try:
        cursor.execute("""
            INSERT INTO customers (customer_name, phone, email)
            VALUES (%s, %s, %s)
        """, (name, phone, email))

        db.commit()
        print("Customer added successfully.")

    finally:
        cursor.close()
        db.close()


def update_customer():
    view_customers()

    customer_id = get_int("\nEnter Customer ID to update: ", minimum=1)

    db = connect_db()
    cursor = db.cursor()

    try:
        cursor.execute(
            "SELECT customer_name FROM customers WHERE customer_id = %s",
            (customer_id,)
        )

        if cursor.fetchone() is None:
            print("Customer not found.")
            return

        while True:
            print("\n========== UPDATE CUSTOMER ==========")
            print("1. Customer Name")
            print("2. Phone Number")
            print("3. Email")
            print("4. Back")

            choice = input("Enter your choice: ").strip()

            fields = {
                "1": "customer_name",
                "2": "phone",
                "3": "email"
            }

            if choice == "4":
                break

            if choice not in fields:
                print("Invalid choice.")
                continue

            column = fields[choice]
            value = input("Enter new value: ").strip()

            if choice == "1" and not value:
                print("Customer name cannot be empty.")
                continue

            if choice in ("2", "3") and not value:
                value = None

            cursor.execute(
                f"UPDATE customers SET {column} = %s WHERE customer_id = %s",
                (value, customer_id)
            )

            db.commit()
            print("Customer updated successfully.")

    finally:
        cursor.close()
        db.close()


def delete_customer():
    view_customers()

    customer_id = get_int("\nEnter Customer ID to delete: ", minimum=1)

    confirm = input("Are you sure you want to delete this customer? (yes/no): ")

    if confirm.lower() != "yes":
        print("Deletion cancelled.")
        return

    db = connect_db()
    cursor = db.cursor()

    try:
        cursor.execute(
            "DELETE FROM customers WHERE customer_id = %s",
            (customer_id,)
        )

        db.commit()

        if cursor.rowcount:
            print("Customer deleted successfully.")
        else:
            print("Customer not found.")

    except mysql.connector.IntegrityError:
        db.rollback()
        print("Cannot delete this customer because they have previous sales.")

    finally:
        cursor.close()
        db.close()


def customer_menu():
    while True:
        print("\n========== CUSTOMER MANAGEMENT ==========")
        print("1. Add Customer")
        print("2. View Customers")
        print("3. Update Customer")
        print("4. Delete Customer")
        print("5. Back")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_customer()
        elif choice == "2":
            view_customers()
        elif choice == "3":
            update_customer()
        elif choice == "4":
            delete_customer()
        elif choice == "5":
            break
        else:
            print("Invalid choice.")


# ---------------- SALES AND BILLING ----------------

def record_sale():
    print("\n========== NEW SALE ==========")

    view_customers()

    customer_id = get_int("\nEnter Customer ID: ", minimum=1)

    db = connect_db()
    cursor = db.cursor()

    try:
        cursor.execute(
            "SELECT customer_name FROM customers WHERE customer_id = %s",
            (customer_id,)
        )

        customer = cursor.fetchone()

        if customer is None:
            print("Customer not found.")
            return

        customer_name = customer[0]

        cart = {}

        while True:
            view_products()

            print("\nEnter 0 to finish adding products.")
            print("Enter -1 to cancel the sale.")

            product_id = get_int("Enter Product ID: ")

            if product_id == -1:
                print("Sale cancelled. No changes were saved.")
                return

            if product_id == 0:
                break

            cursor.execute("""
                SELECT product_name, price, stock_quantity
                FROM products
                WHERE product_id = %s
            """, (product_id,))

            product = cursor.fetchone()

            if product is None:
                print("Product not found.")
                continue

            product_name, price, stock = product

            if stock <= 0:
                print("This product is out of stock.")
                continue

            quantity = get_int("Enter Quantity: ", minimum=1)

            existing_quantity = cart.get(product_id, 0)
            total_quantity = existing_quantity + quantity

            if total_quantity > stock:
                print(f"Only {stock} units are available.")
                continue

            cart[product_id] = total_quantity

            print(
                f"{product_name} added to bill. "
                f"Total quantity: {total_quantity}"
            )

        if not cart:
            print("No products selected. Sale cancelled.")
            return

        # Display bill before saving

        print("\n========== BILL PREVIEW ==========")
        print(f"Customer: {customer_name}")
        print("-" * 65)
        print(f"{'Product':<25}{'Quantity':<12}{'Price':<12}{'Total':<12}")
        print("-" * 65)

        grand_total = Decimal("0.00")

        for product_id, quantity in cart.items():
            cursor.execute("""
                SELECT product_name, price
                FROM products
                WHERE product_id = %s
            """, (product_id,))

            product_name, price = cursor.fetchone()
            line_total = price * quantity
            grand_total += line_total

            print(
                f"{product_name:<25}{quantity:<12}"
                f"{str(price):<12}{str(line_total):<12}"
            )

        print("-" * 65)
        print(f"Grand Total: Rs. {grand_total:.2f}")

        confirm = input("\n1. Complete Sale\n2. Cancel Sale\nEnter choice: ")

        if confirm != "1":
            print("Sale cancelled. No changes were saved.")
            return

        # Save the complete sale as one transaction
        db.commit()
        db.start_transaction()

        total_amount = Decimal("0.00")
        sale_items = []

        for product_id, quantity in cart.items():

            cursor.execute("""
                SELECT product_name, price, purchase_cost, stock_quantity
                FROM products
                WHERE product_id = %s
                FOR UPDATE
            """, (product_id,))

            product = cursor.fetchone()

            if product is None:
                raise ValueError(f"Product ID {product_id} no longer exists.")

            name, price, purchase_cost, stock = product

            if quantity > stock:
                raise ValueError(
                    f"Insufficient stock for {name}. Available: {stock}"
                )

            line_total = price * quantity
            total_amount += line_total

            sale_items.append(
                (product_id, quantity, price, purchase_cost)
            )

        cursor.execute("""
            INSERT INTO sales (customer_id, total_amount)
            VALUES (%s, %s)
        """, (customer_id, total_amount))

        sale_id = cursor.lastrowid

        for product_id, quantity, price, purchase_cost in sale_items:

            cursor.execute("""
                INSERT INTO sale_items
                (sale_id, product_id, quantity, unit_price, unit_cost)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                sale_id,
                product_id,
                quantity,
                price,
                purchase_cost
            ))

            cursor.execute("""
                UPDATE products
                SET stock_quantity = stock_quantity - %s
                WHERE product_id = %s
            """, (quantity, product_id))

        db.commit()

        print("\nSale completed successfully!")
        print(f"Sale ID: {sale_id}")
        print(f"Customer: {customer_name}")
        print(f"Total Amount: Rs. {total_amount:.2f}")
        print("Stock quantities updated successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        cursor.close()
        db.close()


# ---------------- SALES ANALYSIS ----------------

def sales_analysis():
    db = connect_db()
    cursor = db.cursor()

    try:
        cursor.execute("""
            SELECT DATE(s.sale_date) AS sale_date,
                   SUM(s.total_amount) AS daily_revenue
            FROM sales s
            WHERE s.status = 'COMPLETED'
            GROUP BY DATE(s.sale_date)
            ORDER BY DATE(s.sale_date)
        """)

        records = cursor.fetchall()

        if not records:
            print("No sales data available.")
            return

        df = pd.DataFrame(
            records,
            columns=["Sale Date", "Daily Revenue"]
        )

        df["Sale Date"] = pd.to_datetime(df["Sale Date"])
        df["Daily Revenue"] = df["Daily Revenue"].astype(float)

        print("\n========== DAILY SALES ANALYSIS ==========")
        print(df.to_string(index=False))

        print("\nTotal Revenue: Rs.", round(df["Daily Revenue"].sum(), 2))
        print("Total Sales Days:", len(df))

        plt.figure(figsize=(10, 5))

        plt.plot(
            df["Sale Date"],
            df["Daily Revenue"],
            marker="o"
        )

        plt.title("Daily Sales Revenue")
        plt.xlabel("Date")
        plt.ylabel("Revenue (Rs.)")
        plt.xticks(rotation=45)
        plt.grid(True)
        plt.tight_layout()
        plt.show()

    finally:
        cursor.close()
        db.close()


# ---------------- MAIN MENU ----------------

def main():
    while True:
        print("\n")
        print("=" * 45)
        print("       SMALL BUSINESS MANAGEMENT SYSTEM")
        print("=" * 45)

        print("1. Product Management")
        print("2. Customer Management")
        print("3. Sales and Billing")
        print("4. Sales Analysis")
        print("5. Exit")

        choice = input("\nEnter your choice: ").strip()

        try:
            if choice == "1":
                product_menu()

            elif choice == "2":
                customer_menu()

            elif choice == "3":
                record_sale()

            elif choice == "4":
                sales_analysis()

            elif choice == "5":
                print("Thank you for using the system!")
                break

            else:
                print("Invalid choice. Please try again.")

        except mysql.connector.Error as error:
            print("\nDatabase Error:", error)

        except (ValueError, RuntimeError) as error:
            print("\nError:", error)

        except Exception as error:
            print("\nUnexpected Error:", error)


if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()
