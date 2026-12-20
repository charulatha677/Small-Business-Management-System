# Small Business Management System

A Python and MySQL-based application for managing products, customers, sales, and business revenue.

## Features

- **Product Management:** Add, view, update, and delete products.
- **Customer Management:** Add, view, update, and delete customer details.
- **Sales and Billing:** Create a single bill containing multiple products and calculate the total amount.
- **Automatic Stock Update:** Product stock is reduced after a successful sale.
- **Sales Analysis:** View daily revenue summaries and visualize sales trends using Pandas and Matplotlib.

## Technologies Used

- Python
- MySQL
- MySQL Connector/Python
- Pandas
- Matplotlib

## Output

### Main Menu and Product List

![Main Menu and Product List](main_menu_products.png)

### Sales and Billing

![Sales and Billing](sales_billing.png)

### Sales Analysis

![Sales Analysis](sales_analysis.png)

## Project Structure

```text
Business_Management/
├── main.py
├── database.sql
├── requirements.txt
├── README.md
├── .gitignore
├── main_menu_products.png
├── sales_billing.png
└── sales_analysis.png
```

## Database Setup

1. Install and start MySQL Server.
2. Create a database named `small_business_db`.
3. Create the following tables with the columns expected by the application:
   - `products`
   - `customers`
   - `sales`
   - `sale_items`

The application expects the existing database schema used by `main.py`. Do not run destructive commands against an existing database containing your data.

If you use `database.sql`, execute it in MySQL to create the required database and tables.

## Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Move into the project folder:

```bash
cd Business_Management
```

Install the required Python packages:

```bash
pip install -r requirements.txt
```

## Database Password Configuration

Set your MySQL password as an environment variable named `DB_PASSWORD`.

For Windows PowerShell:

```powershell
$env:DB_PASSWORD="your_mysql_password"
```

Do not place your actual password in the source code or upload it to GitHub.

## Run the Application

```bash
python main.py
```

## Project Purpose

This project was developed to gain practical experience in Python programming, MySQL database connectivity, business data management, and basic data analysis.