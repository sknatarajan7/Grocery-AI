GROCERY_SCHEMA = """

DATABASE: ORACLE
SCHEMA: COOLPRO

============================================================
STORE
============================================================

STORE(
    STORE_ID NUMBER PRIMARY KEY,
    STORE_NAME VARCHAR2(100),
    STORE_TYPE VARCHAR2(50),
    CITY VARCHAR2(50),
    STATE VARCHAR2(50),
    OPEN_DATE DATE,
    STATUS VARCHAR2(20)
)

============================================================
SUPPLIERS
============================================================

SUPPLIERS(
    SUPPLIER_ID NUMBER PRIMARY KEY,
    SUPPLIER_NAME VARCHAR2(100),
    CONTACT_NAME VARCHAR2(100),
    PHONE VARCHAR2(30),
    EMAIL VARCHAR2(100),
    CITY VARCHAR2(50),
    STATE VARCHAR2(50),
    STATUS VARCHAR2(20)
)

============================================================
PRODUCTS
============================================================

PRODUCTS(
    PRODUCT_ID NUMBER PRIMARY KEY,
    PRODUCT_NAME VARCHAR2(150),
    CATEGORY VARCHAR2(50),
    BRAND VARCHAR2(100),
    UNIT_OF_MEASURE VARCHAR2(30),
    SELLING_PRICE NUMBER,
    COST_PRICE NUMBER,
    REORDER_LEVEL NUMBER,
    SUPPLIER_ID NUMBER,
    IS_PERISHABLE CHAR(1),
    STATUS VARCHAR2(20)
)

IMPORTANT:

REORDER_LEVEL belongs to PRODUCTS.

Use:

p.REORDER_LEVEL

NOT:

i.REORDER_LEVEL

============================================================
INVENTORY
============================================================

INVENTORY(
    INVENTORY_ID NUMBER PRIMARY KEY,
    STORE_ID NUMBER,
    PRODUCT_ID NUMBER,
    STOCK_DATE DATE,
    QUANTITY_RECEIVED NUMBER,
    QUANTITY_SOLD NUMBER,
    QUANTITY_ADJUSTED NUMBER,
    CURRENT_QUANTITY NUMBER,
    DAMAGED_QUANTITY NUMBER
)

IMPORTANT:

CURRENT_QUANTITY belongs to INVENTORY.

Use:

i.CURRENT_QUANTITY

============================================================
SALES
============================================================

SALES(
    SALE_ID NUMBER PRIMARY KEY,
    STORE_ID NUMBER,
    SALE_DATE DATE,
    TOTAL_AMOUNT NUMBER,
    DISCOUNT_AMOUNT NUMBER,
    TAX_AMOUNT NUMBER,
    NET_AMOUNT NUMBER,
    PAYMENT_METHOD VARCHAR2(30)
)

IMPORTANT:

NET_AMOUNT = transaction-level net sales.

============================================================
SALE_ITEMS
============================================================

SALE_ITEMS(
    SALE_ITEM_ID NUMBER PRIMARY KEY,
    SALE_ID NUMBER,
    PRODUCT_ID NUMBER,
    QUANTITY NUMBER,
    UNIT_PRICE NUMBER,
    DISCOUNT NUMBER,
    TOTAL_AMOUNT NUMBER
)

IMPORTANT:

SALE_ITEMS.TOTAL_AMOUNT = product-level sales revenue.

SALE_ITEMS.QUANTITY = units sold.

============================================================
PURCHASES
============================================================

PURCHASES(
    PURCHASE_ID NUMBER PRIMARY KEY,
    SUPPLIER_ID NUMBER,
    STORE_ID NUMBER,
    PURCHASE_DATE DATE,
    TOTAL_AMOUNT NUMBER,
    STATUS VARCHAR2(30),
    EXPECTED_DATE DATE
)

============================================================
PURCHASE_ITEMS
============================================================

PURCHASE_ITEMS(
    PURCHASE_ITEM_ID NUMBER PRIMARY KEY,
    PURCHASE_ID NUMBER,
    PRODUCT_ID NUMBER,
    QUANTITY NUMBER,
    UNIT_COST NUMBER,
    TOTAL_COST NUMBER
)

============================================================
EXPIRY_TRACKING
============================================================

EXPIRY_TRACKING(
    EXPIRY_ID NUMBER PRIMARY KEY,
    PRODUCT_ID NUMBER,
    BATCH_NUMBER VARCHAR2(50),
    QUANTITY NUMBER,
    EXPIRY_DATE DATE,
    STATUS VARCHAR2(30)
)

============================================================
EMPLOYEES
============================================================

EMPLOYEES(
    EMPLOYEE_ID NUMBER PRIMARY KEY,
    STORE_ID NUMBER,
    EMPLOYEE_NAME VARCHAR2(100),
    JOB_TITLE VARCHAR2(50),
    DEPARTMENT VARCHAR2(50),
    HIRE_DATE DATE,
    EMPLOYMENT_STATUS VARCHAR2(20),
    HOURLY_RATE NUMBER
)

============================================================
PAYROLL
============================================================

PAYROLL(
    PAYROLL_ID NUMBER PRIMARY KEY,
    EMPLOYEE_ID NUMBER,
    PAY_PERIOD_START DATE,
    PAY_PERIOD_END DATE,
    REGULAR_HOURS NUMBER,
    OVERTIME_HOURS NUMBER,
    GROSS_PAY NUMBER,
    DEDUCTIONS NUMBER,
    NET_PAY NUMBER
)

============================================================
EXPENSES
============================================================

EXPENSES(
    EXPENSE_ID NUMBER PRIMARY KEY,
    STORE_ID NUMBER,
    EXPENSE_DATE DATE,
    EXPENSE_CATEGORY VARCHAR2(50),
    DESCRIPTION VARCHAR2(200),
    AMOUNT NUMBER,
    PAYMENT_METHOD VARCHAR2(30)
)

============================================================
RELATIONSHIPS
============================================================

STORE.STORE_ID
    → EMPLOYEES.STORE_ID

STORE.STORE_ID
    → EXPENSES.STORE_ID

STORE.STORE_ID
    → INVENTORY.STORE_ID

STORE.STORE_ID
    → PURCHASES.STORE_ID

STORE.STORE_ID
    → SALES.STORE_ID

SUPPLIERS.SUPPLIER_ID
    → PRODUCTS.SUPPLIER_ID

SUPPLIERS.SUPPLIER_ID
    → PURCHASES.SUPPLIER_ID

PRODUCTS.PRODUCT_ID
    → INVENTORY.PRODUCT_ID

PRODUCTS.PRODUCT_ID
    → SALE_ITEMS.PRODUCT_ID

PRODUCTS.PRODUCT_ID
    → PURCHASE_ITEMS.PRODUCT_ID

PRODUCTS.PRODUCT_ID
    → EXPIRY_TRACKING.PRODUCT_ID

PRODUCTS.PRODUCT_ID
    → PAYROLL / EMPLOYEES indirectly through business operations

SALES.SALE_ID
    → SALE_ITEMS.SALE_ID

PURCHASES.PURCHASE_ID
    → PURCHASE_ITEMS.PURCHASE_ID

EMPLOYEES.EMPLOYEE_ID
    → PAYROLL.EMPLOYEE_ID

============================================================
IMPORTANT BUSINESS DEFINITIONS
============================================================

Revenue:
SUM(SALE_ITEMS.TOTAL_AMOUNT)

Transaction net sales:
SUM(SALES.NET_AMOUNT)

Units sold:
SUM(SALE_ITEMS.QUANTITY)

Gross profit:
SUM(SALE_ITEMS.TOTAL_AMOUNT)
-
SUM(SALE_ITEMS.QUANTITY * PRODUCTS.COST_PRICE)

Gross margin percentage:

(
    Gross Profit / Revenue
) * 100

Inventory value:

SUM(INVENTORY.CURRENT_QUANTITY * PRODUCTS.COST_PRICE)

Inventory retail value:

SUM(INVENTORY.CURRENT_QUANTITY * PRODUCTS.SELLING_PRICE)

Reorder condition:

INVENTORY.CURRENT_QUANTITY <= PRODUCTS.REORDER_LEVEL

Expiry condition:

EXPIRY_TRACKING.EXPIRY_DATE <= TRUNC(SYSDATE) + N

============================================================
ORACLE RULES
============================================================

This is Oracle Database.

NEVER use:

LIMIT
TOP
OFFSET

For Top-N:

FETCH FIRST N ROWS ONLY

For monthly queries use:

DATE >= first day
AND DATE < first day of next month

Never use:

TRUNC(date) = first_day

unless specifically asking for a single day.

Only generate SELECT statements.

"""