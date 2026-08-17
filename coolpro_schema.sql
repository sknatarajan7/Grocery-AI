------------------------------------------------------------
-- GROCERY STORE AI BUSINESS INTELLIGENCE
-- Oracle Database
------------------------------------------------------------

------------------------------------------------------------
-- 1. STORE
------------------------------------------------------------

CREATE TABLE STORE (
    STORE_ID        NUMBER PRIMARY KEY,
    STORE_NAME      VARCHAR2(100) NOT NULL,
    STORE_TYPE      VARCHAR2(50),
    CITY            VARCHAR2(50),
    STATE           VARCHAR2(50),
    OPEN_DATE       DATE,
    STATUS          VARCHAR2(20)
);

------------------------------------------------------------
-- 2. SUPPLIERS
------------------------------------------------------------

CREATE TABLE SUPPLIERS (
    SUPPLIER_ID     NUMBER PRIMARY KEY,
    SUPPLIER_NAME   VARCHAR2(100) NOT NULL,
    CONTACT_NAME    VARCHAR2(100),
    PHONE           VARCHAR2(30),
    EMAIL           VARCHAR2(100),
    CITY            VARCHAR2(50),
    STATE           VARCHAR2(50),
    STATUS          VARCHAR2(20)
);

------------------------------------------------------------
-- 3. PRODUCTS
------------------------------------------------------------

CREATE TABLE PRODUCTS (
    PRODUCT_ID          NUMBER PRIMARY KEY,
    PRODUCT_NAME        VARCHAR2(150) NOT NULL,
    CATEGORY            VARCHAR2(50),
    BRAND               VARCHAR2(100),
    UNIT_OF_MEASURE     VARCHAR2(30),
    SELLING_PRICE       NUMBER(10,2),
    COST_PRICE          NUMBER(10,2),
    REORDER_LEVEL       NUMBER,
    SUPPLIER_ID         NUMBER,
    IS_PERISHABLE       CHAR(1),
    STATUS              VARCHAR2(20),

    CONSTRAINT FK_PRODUCT_SUPPLIER
        FOREIGN KEY (SUPPLIER_ID)
        REFERENCES SUPPLIERS(SUPPLIER_ID)
);

------------------------------------------------------------
-- 4. EMPLOYEES
------------------------------------------------------------

CREATE TABLE EMPLOYEES (
    EMPLOYEE_ID         NUMBER PRIMARY KEY,
    STORE_ID            NUMBER NOT NULL,
    EMPLOYEE_NAME       VARCHAR2(100),
    JOB_TITLE           VARCHAR2(50),
    DEPARTMENT          VARCHAR2(50),
    HIRE_DATE           DATE,
    EMPLOYMENT_STATUS   VARCHAR2(20),
    HOURLY_RATE         NUMBER(10,2),

    CONSTRAINT FK_EMPLOYEE_STORE
        FOREIGN KEY (STORE_ID)
        REFERENCES STORE(STORE_ID)
);

------------------------------------------------------------
-- 5. SALES
------------------------------------------------------------

CREATE TABLE SALES (
    SALE_ID             NUMBER PRIMARY KEY,
    STORE_ID            NUMBER NOT NULL,
    SALE_DATE           DATE NOT NULL,
    TOTAL_AMOUNT        NUMBER(12,2),
    DISCOUNT_AMOUNT     NUMBER(12,2),
    TAX_AMOUNT          NUMBER(12,2),
    NET_AMOUNT          NUMBER(12,2),
    PAYMENT_METHOD      VARCHAR2(30),

    CONSTRAINT FK_SALES_STORE
        FOREIGN KEY (STORE_ID)
        REFERENCES STORE(STORE_ID)
);

------------------------------------------------------------
-- 6. SALE ITEMS
------------------------------------------------------------

CREATE TABLE SALE_ITEMS (
    SALE_ITEM_ID        NUMBER PRIMARY KEY,
    SALE_ID             NUMBER NOT NULL,
    PRODUCT_ID          NUMBER NOT NULL,
    QUANTITY            NUMBER(10,2),
    UNIT_PRICE          NUMBER(10,2),
    DISCOUNT            NUMBER(10,2),
    TOTAL_AMOUNT        NUMBER(12,2),

    CONSTRAINT FK_SALE_ITEM_SALE
        FOREIGN KEY (SALE_ID)
        REFERENCES SALES(SALE_ID),

    CONSTRAINT FK_SALE_ITEM_PRODUCT
        FOREIGN KEY (PRODUCT_ID)
        REFERENCES PRODUCTS(PRODUCT_ID)
);

------------------------------------------------------------
-- 7. INVENTORY
------------------------------------------------------------

CREATE TABLE INVENTORY (
    INVENTORY_ID        NUMBER PRIMARY KEY,
    STORE_ID            NUMBER NOT NULL,
    PRODUCT_ID          NUMBER NOT NULL,
    STOCK_DATE          DATE NOT NULL,
    QUANTITY_RECEIVED   NUMBER(12,2),
    QUANTITY_SOLD       NUMBER(12,2),
    QUANTITY_ADJUSTED  NUMBER(12,2),
    CURRENT_QUANTITY    NUMBER(12,2),
    DAMAGED_QUANTITY    NUMBER(12,2),

    CONSTRAINT FK_INVENTORY_STORE
        FOREIGN KEY (STORE_ID)
        REFERENCES STORE(STORE_ID),

    CONSTRAINT FK_INVENTORY_PRODUCT
        FOREIGN KEY (PRODUCT_ID)
        REFERENCES PRODUCTS(PRODUCT_ID)
);

------------------------------------------------------------
-- 8. PURCHASES
------------------------------------------------------------

CREATE TABLE PURCHASES (
    PURCHASE_ID         NUMBER PRIMARY KEY,
    SUPPLIER_ID         NUMBER NOT NULL,
    STORE_ID            NUMBER NOT NULL,
    PURCHASE_DATE       DATE,
    TOTAL_AMOUNT        NUMBER(12,2),
    STATUS              VARCHAR2(30),
    EXPECTED_DATE       DATE,

    CONSTRAINT FK_PURCHASE_SUPPLIER
        FOREIGN KEY (SUPPLIER_ID)
        REFERENCES SUPPLIERS(SUPPLIER_ID),

    CONSTRAINT FK_PURCHASE_STORE
        FOREIGN KEY (STORE_ID)
        REFERENCES STORE(STORE_ID)
);

------------------------------------------------------------
-- 9. PURCHASE ITEMS
------------------------------------------------------------

CREATE TABLE PURCHASE_ITEMS (
    PURCHASE_ITEM_ID    NUMBER PRIMARY KEY,
    PURCHASE_ID         NUMBER NOT NULL,
    PRODUCT_ID          NUMBER NOT NULL,
    QUANTITY            NUMBER(12,2),
    UNIT_COST           NUMBER(10,2),
    TOTAL_COST          NUMBER(12,2),

    CONSTRAINT FK_PURCHASE_ITEM_PURCHASE
        FOREIGN KEY (PURCHASE_ID)
        REFERENCES PURCHASES(PURCHASE_ID),

    CONSTRAINT FK_PURCHASE_ITEM_PRODUCT
        FOREIGN KEY (PRODUCT_ID)
        REFERENCES PRODUCTS(PRODUCT_ID)
);

------------------------------------------------------------
-- 10. EXPIRY TRACKING
------------------------------------------------------------

CREATE TABLE EXPIRY_TRACKING (
    EXPIRY_ID           NUMBER PRIMARY KEY,
    PRODUCT_ID          NUMBER NOT NULL,
    BATCH_NUMBER        VARCHAR2(50),
    QUANTITY            NUMBER(12,2),
    EXPIRY_DATE         DATE,
    STATUS              VARCHAR2(30),

    CONSTRAINT FK_EXPIRY_PRODUCT
        FOREIGN KEY (PRODUCT_ID)
        REFERENCES PRODUCTS(PRODUCT_ID)
);

------------------------------------------------------------
-- 11. PAYROLL
------------------------------------------------------------

CREATE TABLE PAYROLL (
    PAYROLL_ID          NUMBER PRIMARY KEY,
    EMPLOYEE_ID         NUMBER NOT NULL,
    PAY_PERIOD_START    DATE,
    PAY_PERIOD_END      DATE,
    REGULAR_HOURS       NUMBER(10,2),
    OVERTIME_HOURS      NUMBER(10,2),
    GROSS_PAY           NUMBER(12,2),
    DEDUCTIONS          NUMBER(12,2),
    NET_PAY             NUMBER(12,2),

    CONSTRAINT FK_PAYROLL_EMPLOYEE
        FOREIGN KEY (EMPLOYEE_ID)
        REFERENCES EMPLOYEES(EMPLOYEE_ID)
);

------------------------------------------------------------
-- 12. EXPENSES
------------------------------------------------------------

CREATE TABLE EXPENSES (
    EXPENSE_ID          NUMBER PRIMARY KEY,
    STORE_ID            NUMBER NOT NULL,
    EXPENSE_DATE        DATE,
    EXPENSE_CATEGORY    VARCHAR2(50),
    DESCRIPTION         VARCHAR2(200),
    AMOUNT              NUMBER(12,2),
    PAYMENT_METHOD      VARCHAR2(30),

    CONSTRAINT FK_EXPENSE_STORE
        FOREIGN KEY (STORE_ID)
        REFERENCES STORE(STORE_ID)
);