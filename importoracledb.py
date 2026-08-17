import oracledb
import random
from datetime import date, timedelta
from collections import defaultdict

# ============================================================
# CONFIGURATION
# ============================================================

DB_USER = "COOLPRO"
DB_PASSWORD = "Changeme_1"
DB_DSN = "localhost:1521/FREEPDB1"

START_DATE = date(2026, 1, 1)
END_DATE = date(2026, 8, 15)

random.seed(42)

# ============================================================
# DATABASE CONNECTION
# ============================================================

print("Connecting to Oracle...")

connection = oracledb.connect(
    user=DB_USER,
    password=DB_PASSWORD,
    dsn=DB_DSN
)

cursor = connection.cursor()

print("Connected successfully.\n")


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def daterange(start_date, end_date):
    current = start_date

    while current <= end_date:
        yield current
        current += timedelta(days=1)


def random_date(start_date, end_date):
    days = (end_date - start_date).days
    return start_date + timedelta(days=random.randint(0, days))


def weighted_product_quantity(product):
    """
    Generate realistic sales quantities.
    """

    category = product["CATEGORY"]

    if category == "Produce":
        return random.randint(1, 6)

    if category in ("Dairy", "Bakery"):
        return random.randint(1, 4)

    if category == "Beverages":
        return random.randint(1, 5)

    if category == "Grocery":
        return random.randint(1, 3)

    if category == "Meat":
        return round(random.uniform(0.5, 4.0), 2)

    return random.randint(1, 3)


# ============================================================
# LOAD PRODUCTS
# ============================================================

print("Loading products...")

cursor.execute("""
    SELECT
        PRODUCT_ID,
        PRODUCT_NAME,
        CATEGORY,
        SELLING_PRICE,
        COST_PRICE,
        REORDER_LEVEL,
        SUPPLIER_ID
    FROM PRODUCTS
    WHERE STATUS = 'ACTIVE'
""")

product_rows = cursor.fetchall()

products = []

for row in product_rows:
    products.append({
        "PRODUCT_ID": row[0],
        "PRODUCT_NAME": row[1],
        "CATEGORY": row[2],
        "SELLING_PRICE": float(row[3]),
        "COST_PRICE": float(row[4]),
        "REORDER_LEVEL": float(row[5]),
        "SUPPLIER_ID": row[6]
    })

print(f"Loaded {len(products)} products.")


# ============================================================
# LOAD EMPLOYEES
# ============================================================

cursor.execute("""
    SELECT
        EMPLOYEE_ID,
        HOURLY_RATE
    FROM EMPLOYEES
    WHERE EMPLOYMENT_STATUS = 'ACTIVE'
""")

employee_rows = cursor.fetchall()

employees = [
    {
        "EMPLOYEE_ID": row[0],
        "HOURLY_RATE": float(row[1])
    }
    for row in employee_rows
]

print(f"Loaded {len(employees)} employees.")


# ============================================================
# 1. PURCHASES + PURCHASE_ITEMS
# ============================================================

print("\nGenerating purchase orders...")

purchase_id = 1
purchase_item_id = 1

purchase_rows = []
purchase_item_rows = []

# Track inventory receipts
inventory_received = defaultdict(float)

# Generate approximately 2 purchases per supplier per month
current_month = START_DATE.replace(day=1)

while current_month <= END_DATE:

    for supplier_id in range(1, 8):

        number_of_orders = random.randint(1, 3)

        supplier_products = [
            p for p in products
            if p["SUPPLIER_ID"] == supplier_id
        ]

        for _ in range(number_of_orders):

            purchase_date = random_date(
                current_month,
                min(
                    END_DATE,
                    current_month + timedelta(days=27)
                )
            )

            # 80% received, 15% pending, 5% cancelled
            status_roll = random.random()

            if status_roll < 0.80:
                status = "RECEIVED"
            elif status_roll < 0.95:
                status = "PENDING"
            else:
                status = "CANCELLED"

            expected_date = purchase_date + timedelta(
                days=random.randint(1, 7)
            )

            selected_products = random.sample(
                supplier_products,
                min(
                    len(supplier_products),
                    random.randint(2, 5)
                )
            )

            total_amount = 0

            temp_items = []

            for product in selected_products:

                quantity = random.randint(10, 80)

                unit_cost = product["COST_PRICE"]

                total_cost = round(
                    quantity * unit_cost,
                    2
                )

                total_amount += total_cost

                temp_items.append(
                    (
                        product,
                        quantity,
                        unit_cost,
                        total_cost
                    )
                )

            purchase_rows.append(
                (
                    purchase_id,
                    supplier_id,
                    1,
                    purchase_date,
                    round(total_amount, 2),
                    status,
                    expected_date
                )
            )

            for product, quantity, unit_cost, total_cost in temp_items:

                purchase_item_rows.append(
                    (
                        purchase_item_id,
                        purchase_id,
                        product["PRODUCT_ID"],
                        quantity,
                        unit_cost,
                        total_cost
                    )
                )

                if status == "RECEIVED":
                    inventory_received[
                        product["PRODUCT_ID"]
                    ] += quantity

                purchase_item_id += 1

            purchase_id += 1

    # next month
    if current_month.month == 12:
        current_month = current_month.replace(
            year=current_month.year + 1,
            month=1
        )
    else:
        current_month = current_month.replace(
            month=current_month.month + 1
        )


cursor.executemany("""
    INSERT INTO PURCHASES
    (
        PURCHASE_ID,
        SUPPLIER_ID,
        STORE_ID,
        PURCHASE_DATE,
        TOTAL_AMOUNT,
        STATUS,
        EXPECTED_DATE
    )
    VALUES (:1,:2,:3,:4,:5,:6,:7)
""", purchase_rows)

cursor.executemany("""
    INSERT INTO PURCHASE_ITEMS
    (
        PURCHASE_ITEM_ID,
        PURCHASE_ID,
        PRODUCT_ID,
        QUANTITY,
        UNIT_COST,
        TOTAL_COST
    )
    VALUES (:1,:2,:3,:4,:5,:6)
""", purchase_item_rows)

print(f"Purchases created: {len(purchase_rows)}")
print(f"Purchase items created: {len(purchase_item_rows)}")


# ============================================================
# 2. SALES + SALE_ITEMS
# ============================================================

print("\nGenerating sales transactions...")

sale_id = 1
sale_item_id = 1

sales_rows = []
sale_item_rows = []

total_units_sold = defaultdict(float)

# Product popularity
product_weights = {}

for product in products:

    name = product["PRODUCT_NAME"]
    category = product["CATEGORY"]

    weight = 1

    if name in [
        "Whole Milk 1 Gallon",
        "2% Milk 1 Gallon",
        "Large Eggs 12 Count",
        "White Bread",
        "Bananas",
        "Chicken Breast",
        "Bottled Water 24 Pack"
    ]:
        weight = 5

    elif category in ["Dairy", "Produce", "Bakery"]:
        weight = 3

    elif category == "Meat":
        weight = 2

    product_weights[
        product["PRODUCT_ID"]
    ] = weight


for sale_date in daterange(START_DATE, END_DATE):

    weekday = sale_date.weekday()

    # Weekend traffic
    if weekday in [4, 5]:
        daily_transactions = random.randint(35, 55)

    elif weekday == 6:
        daily_transactions = random.randint(30, 45)

    elif weekday == 0:
        daily_transactions = random.randint(20, 32)

    else:
        daily_transactions = random.randint(25, 42)

    # Slight growth over time
    days_from_start = (
        sale_date - START_DATE
    ).days

    growth_factor = 1 + (
        days_from_start / 300
    ) * 0.15

    daily_transactions = int(
        daily_transactions * growth_factor
    )

    for _ in range(daily_transactions):

        # Select 2-8 products per transaction
        number_of_products = random.randint(2, 8)

        selected_products = random.choices(
            products,
            weights=[
                product_weights[p["PRODUCT_ID"]]
                for p in products
            ],
            k=number_of_products
        )

        # Remove duplicate product IDs
        unique_products = {}

        for product in selected_products:
            unique_products[
                product["PRODUCT_ID"]
            ] = product

        selected_products = list(
            unique_products.values()
        )

        subtotal = 0
        item_data = []

        for product in selected_products:

            quantity = weighted_product_quantity(
                product
            )

            unit_price = product["SELLING_PRICE"]

            line_total = round(
                quantity * unit_price,
                2
            )

            # Random small discount
            discount = 0

            if random.random() < 0.10:
                discount = round(
                    line_total * random.uniform(
                        0.03, 0.10
                    ),
                    2
                )

            final_line_total = round(
                line_total - discount,
                2
            )

            subtotal += final_line_total

            item_data.append(
                (
                    product,
                    quantity,
                    unit_price,
                    discount,
                    final_line_total
                )
            )

        discount_amount = round(
            sum(x[3] for x in item_data),
            2
        )

        tax_amount = round(
            subtotal * 0.0635,
            2
        )

        total_amount = round(
            subtotal + tax_amount,
            2
        )

        payment_method = random.choices(
            [
                "CASH",
                "CREDIT_CARD",
                "DEBIT_CARD",
                "DIGITAL_WALLET"
            ],
            weights=[15, 35, 35, 15]
        )[0]

        sales_rows.append(
            (
                sale_id,
                1,
                sale_date,
                round(subtotal + discount_amount, 2),
                discount_amount,
                tax_amount,
                total_amount,
                payment_method
            )
        )

        for (
            product,
            quantity,
            unit_price,
            discount,
            final_line_total
        ) in item_data:

            sale_item_rows.append(
                (
                    sale_item_id,
                    sale_id,
                    product["PRODUCT_ID"],
                    quantity,
                    unit_price,
                    discount,
                    final_line_total
                )
            )

            total_units_sold[
                product["PRODUCT_ID"]
            ] += quantity

            sale_item_id += 1

        sale_id += 1


cursor.executemany("""
    INSERT INTO SALES
    (
        SALE_ID,
        STORE_ID,
        SALE_DATE,
        TOTAL_AMOUNT,
        DISCOUNT_AMOUNT,
        TAX_AMOUNT,
        NET_AMOUNT,
        PAYMENT_METHOD
    )
    VALUES (:1,:2,:3,:4,:5,:6,:7,:8)
""", sales_rows)

cursor.executemany("""
    INSERT INTO SALE_ITEMS
    (
        SALE_ITEM_ID,
        SALE_ID,
        PRODUCT_ID,
        QUANTITY,
        UNIT_PRICE,
        DISCOUNT,
        TOTAL_AMOUNT
    )
    VALUES (:1,:2,:3,:4,:5,:6,:7)
""", sale_item_rows)

print(f"Sales transactions created: {len(sales_rows)}")
print(f"Sale items created: {len(sale_item_rows)}")


# ============================================================
# 3. INVENTORY
# ============================================================

print("\nGenerating inventory records...")

inventory_rows = []

inventory_id = 1

for product in products:

    product_id = product["PRODUCT_ID"]

    received = inventory_received[
        product_id
    ]

    sold = total_units_sold[
        product_id
    ]

    # Add initial inventory
    initial_stock = random.randint(
        int(product["REORDER_LEVEL"]) * 2,
        int(product["REORDER_LEVEL"]) * 5
    )

    # Since our sales are historical, allow inventory
    # to remain positive by adding additional stock.
    total_available = (
        initial_stock + received
    )

    current_quantity = (
        total_available - sold
    )

    # Keep inventory positive
    if current_quantity < 0:
        additional_stock = abs(
            current_quantity
        ) + product["REORDER_LEVEL"] * 2

        received += additional_stock
        total_available += additional_stock

        current_quantity = (
            total_available - sold
        )

    damaged_quantity = 0

    if random.random() < 0.10:
        damaged_quantity = round(
            random.uniform(1, 5),
            2
        )

        current_quantity = max(
            0,
            current_quantity - damaged_quantity
        )

    inventory_rows.append(
        (
            inventory_id,
            1,
            product_id,
            END_DATE,
            round(received, 2),
            round(sold, 2),
            0,
            round(current_quantity, 2),
            damaged_quantity
        )
    )

    inventory_id += 1


cursor.executemany("""
    INSERT INTO INVENTORY
    (
        INVENTORY_ID,
        STORE_ID,
        PRODUCT_ID,
        STOCK_DATE,
        QUANTITY_RECEIVED,
        QUANTITY_SOLD,
        QUANTITY_ADJUSTED,
        CURRENT_QUANTITY,
        DAMAGED_QUANTITY
    )
    VALUES (:1,:2,:3,:4,:5,:6,:7,:8,:9)
""", inventory_rows)

print(f"Inventory records created: {len(inventory_rows)}")


# ============================================================
# 4. PAYROLL
# ============================================================

print("\nGenerating payroll...")

payroll_rows = []

payroll_id = 1

current_date = START_DATE

while current_date <= END_DATE:

    period_start = current_date
    period_end = min(
        current_date + timedelta(days=13),
        END_DATE
    )

    for employee in employees:

        regular_hours = random.uniform(
            70,
            80
        )

        overtime_hours = 0

        if random.random() < 0.20:
            overtime_hours = random.uniform(
                2,
                10
            )

        hourly_rate = employee["HOURLY_RATE"]

        gross_pay = (
            regular_hours * hourly_rate
        ) + (
            overtime_hours *
            hourly_rate *
            1.5
        )

        deductions = gross_pay * random.uniform(
            0.15,
            0.22
        )

        net_pay = gross_pay - deductions

        payroll_rows.append(
            (
                payroll_id,
                employee["EMPLOYEE_ID"],
                period_start,
                period_end,
                round(regular_hours, 2),
                round(overtime_hours, 2),
                round(gross_pay, 2),
                round(deductions, 2),
                round(net_pay, 2)
            )
        )

        payroll_id += 1

    current_date += timedelta(days=14)


cursor.executemany("""
    INSERT INTO PAYROLL
    (
        PAYROLL_ID,
        EMPLOYEE_ID,
        PAY_PERIOD_START,
        PAY_PERIOD_END,
        REGULAR_HOURS,
        OVERTIME_HOURS,
        GROSS_PAY,
        DEDUCTIONS,
        NET_PAY
    )
    VALUES (:1,:2,:3,:4,:5,:6,:7,:8,:9)
""", payroll_rows)

print(f"Payroll records created: {len(payroll_rows)}")


# ============================================================
# 5. OPERATING EXPENSES
# ============================================================

print("\nGenerating expenses...")

expense_rows = []

expense_id = 1

expense_categories = [
    "RENT",
    "ELECTRICITY",
    "WATER",
    "INSURANCE",
    "MAINTENANCE",
    "CLEANING",
    "ADVERTISING",
    "TRANSPORTATION",
    "EQUIPMENT"
]

monthly_expenses = {
    "RENT": (7500, 7500),
    "ELECTRICITY": (900, 1500),
    "WATER": (200, 350),
    "INSURANCE": (500, 700),
    "MAINTENANCE": (200, 800),
    "CLEANING": (300, 500),
    "ADVERTISING": (300, 1000),
    "TRANSPORTATION": (400, 900),
    "EQUIPMENT": (100, 700)
}


current_month = START_DATE.replace(day=1)

while current_month <= END_DATE:

    for category in expense_categories:

        min_amount, max_amount = (
            monthly_expenses[category]
        )

        # 1-2 expenses per category per month
        number_of_expenses = random.randint(
            1,
            2
        )

        for _ in range(number_of_expenses):

            expense_date = random_date(
                current_month,
                min(
                    END_DATE,
                    current_month + timedelta(days=27)
                )
            )

            amount = round(
                random.uniform(
                    min_amount,
                    max_amount
                ),
                2
            )

            descriptions = {
                "RENT": "Monthly store rent",
                "ELECTRICITY": "Store electricity bill",
                "WATER": "Water and sewer bill",
                "INSURANCE": "Business insurance",
                "MAINTENANCE": "Store maintenance",
                "CLEANING": "Cleaning services",
                "ADVERTISING": "Local advertising",
                "TRANSPORTATION": "Product transportation",
                "EQUIPMENT": "Equipment and supplies"
            }

            payment_method = random.choice([
                "BANK_TRANSFER",
                "CREDIT_CARD",
                "CHECK"
            ])

            expense_rows.append(
                (
                    expense_id,
                    1,
                    expense_date,
                    category,
                    descriptions[category],
                    amount,
                    payment_method
                )
            )

            expense_id += 1

    if current_month.month == 12:
        current_month = current_month.replace(
            year=current_month.year + 1,
            month=1
        )
    else:
        current_month = current_month.replace(
            month=current_month.month + 1
        )


cursor.executemany("""
    INSERT INTO EXPENSES
    (
        EXPENSE_ID,
        STORE_ID,
        EXPENSE_DATE,
        EXPENSE_CATEGORY,
        DESCRIPTION,
        AMOUNT,
        PAYMENT_METHOD
    )
    VALUES (:1,:2,:3,:4,:5,:6,:7)
""", expense_rows)

print(f"Expense records created: {len(expense_rows)}")


# ============================================================
# COMMIT
# ============================================================

print("\nCommitting data...")

connection.commit()

print("Data committed successfully.")


# ============================================================
# FINAL COUNTS
# ============================================================

print("\n============================================")
print("FINAL DATABASE COUNTS")
print("============================================")

tables = [
    "STORE",
    "SUPPLIERS",
    "PRODUCTS",
    "EMPLOYEES",
    "SALES",
    "SALE_ITEMS",
    "INVENTORY",
    "PURCHASES",
    "PURCHASE_ITEMS",
    "EXPIRY_TRACKING",
    "PAYROLL",
    "EXPENSES"
]

for table in tables:

    cursor.execute(
        f"SELECT COUNT(*) FROM {table}"
    )

    count = cursor.fetchone()[0]

    print(
        f"{table:<20} {count:>10,}"
    )


# ============================================================
# CLOSE CONNECTION
# ============================================================

cursor.close()
connection.close()

print("\n============================================")
print("GROCERY DATA GENERATION COMPLETE")
print("============================================")