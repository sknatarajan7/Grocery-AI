from datetime import date, datetime
from oracle_connection import get_connection


# ============================================================
# BUSINESS DECISION ENGINE
# ============================================================

def get_expiry_actions(connection):
    """
    Identify products that need immediate attention because
    of upcoming expiry dates.
    """

    cursor = connection.cursor()

    sql = """
        SELECT
            p.PRODUCT_NAME,
            i.CURRENT_QUANTITY,
            p.SELLING_PRICE,
            et.QUANTITY AS EXPIRING_QUANTITY,
            et.EXPIRY_DATE
        FROM EXPIRY_TRACKING et
        JOIN PRODUCTS p
            ON et.PRODUCT_ID = p.PRODUCT_ID
        JOIN INVENTORY i
            ON i.PRODUCT_ID = p.PRODUCT_ID
        WHERE et.EXPIRY_DATE <= TRUNC(SYSDATE) + 7
        ORDER BY et.EXPIRY_DATE ASC
    """

    cursor.execute(sql)

    results = []

    for row in cursor.fetchall():

        product_name = row[0]
        current_stock = float(row[1] or 0)
        selling_price = float(row[2] or 0)
        expiring_quantity = float(row[3] or 0)
        expiry_date = row[4]

        days_to_expiry = (expiry_date.date() - date.today()).days

        if days_to_expiry <= 0:
            action = "CLEARANCE TODAY"
        elif days_to_expiry <= 1:
            action = "URGENT PROMOTION"
        elif days_to_expiry <= 3:
            action = "PROMOTE"
        else:
            action = "MONITOR"

        results.append({
            "product": product_name,
            "current_stock": current_stock,
            "selling_price": selling_price,
            "expiring_quantity": expiring_quantity,
            "expiry_date": expiry_date,
            "days_to_expiry": days_to_expiry,
            "action": action
        })

    cursor.close()

    return results


def get_top_products(connection):
    """
    Find high-performing products based on July 2026 sales.
    """

    cursor = connection.cursor()

    sql = """
        SELECT
            p.PRODUCT_NAME,
            SUM(si.QUANTITY) AS UNITS_SOLD,
            SUM(si.TOTAL_AMOUNT) AS REVENUE,
            SUM(p.COST_PRICE * si.QUANTITY) AS COST,
            SUM(si.TOTAL_AMOUNT)
                - SUM(p.COST_PRICE * si.QUANTITY) AS GROSS_PROFIT
        FROM SALE_ITEMS si
        JOIN SALES s
            ON si.SALE_ID = s.SALE_ID
        JOIN PRODUCTS p
            ON si.PRODUCT_ID = p.PRODUCT_ID
        WHERE s.SALE_DATE >= DATE '2026-07-01'
        AND s.SALE_DATE < DATE '2026-08-01'
        GROUP BY
            p.PRODUCT_NAME
        ORDER BY
            REVENUE DESC
        FETCH FIRST 10 ROWS ONLY
    """

    cursor.execute(sql)

    results = []

    for row in cursor.fetchall():

        results.append({
            "product": row[0],
            "units_sold": float(row[1] or 0),
            "revenue": float(row[2] or 0),
            "cost": float(row[3] or 0),
            "gross_profit": float(row[4] or 0)
        })

    cursor.close()

    return results


def get_high_margin_products(connection):
    """
    Find products with strong gross margins.
    """

    cursor = connection.cursor()

    sql = """
        SELECT
            p.PRODUCT_NAME,
            p.SELLING_PRICE,
            p.COST_PRICE,
            ROUND(
                ((p.SELLING_PRICE - p.COST_PRICE)
                / p.SELLING_PRICE) * 100,
                2
            ) AS GROSS_MARGIN
        FROM PRODUCTS p
        WHERE p.SELLING_PRICE > 0
        ORDER BY GROSS_MARGIN DESC
        FETCH FIRST 10 ROWS ONLY
    """

    cursor.execute(sql)

    results = []

    for row in cursor.fetchall():

        results.append({
            "product": row[0],
            "selling_price": float(row[1] or 0),
            "cost_price": float(row[2] or 0),
            "gross_margin": float(row[3] or 0)
        })

    cursor.close()

    return results


def get_inventory_risks(connection):
    """
    Identify inventory that is getting close to reorder level.
    """

    cursor = connection.cursor()

    sql = """
        SELECT
            p.PRODUCT_NAME,
            i.CURRENT_QUANTITY,
            p.REORDER_LEVEL
        FROM INVENTORY i
        JOIN PRODUCTS p
            ON i.PRODUCT_ID = p.PRODUCT_ID
        WHERE i.CURRENT_QUANTITY <=
              p.REORDER_LEVEL * 1.25
        ORDER BY i.CURRENT_QUANTITY ASC
    """

    cursor.execute(sql)

    results = []

    for row in cursor.fetchall():

        product = row[0]
        current_quantity = float(row[1] or 0)
        reorder_level = float(row[2] or 0)

        if current_quantity <= reorder_level:
            action = "REORDER"
        else:
            action = "MONITOR"

        results.append({
            "product": product,
            "current_quantity": current_quantity,
            "reorder_level": reorder_level,
            "action": action
        })

    cursor.close()

    return results


def generate_business_decisions():

    connection = None

    try:

        connection = get_connection()

        expiry_actions = get_expiry_actions(connection)
        top_products = get_top_products(connection)
        margin_products = get_high_margin_products(connection)
        inventory_risks = get_inventory_risks(connection)

        print("=" * 70)
        print("GROCERY AI BUSINESS DECISION ENGINE")
        print("=" * 70)

        # ====================================================
        # URGENT EXPIRY ACTIONS
        # ====================================================

        print("\n" + "=" * 70)
        print("🚨 URGENT EXPIRY ACTIONS")
        print("=" * 70)

        for item in expiry_actions:

            print(f"""
{item['product']}
   Stock: {item['current_stock']}
   Expiring: {item['expiring_quantity']}
   Expiry Date: {item['expiry_date'].strftime('%Y-%m-%d')}
   Days Remaining: {item['days_to_expiry']}
   ACTION: {item['action']}
""")

        # ====================================================
        # TOP REVENUE PRODUCTS
        # ====================================================

        print("\n" + "=" * 70)
        print("💰 TOP REVENUE PRODUCTS")
        print("=" * 70)

        for index, product in enumerate(top_products, start=1):

            print(
                f"{index}. {product['product']}\n"
                f"   Revenue: ${product['revenue']:,.2f}\n"
                f"   Gross Profit: ${product['gross_profit']:,.2f}\n"
                f"   Units Sold: {product['units_sold']:,.2f}\n"
            )

        # ====================================================
        # HIGH MARGIN PRODUCTS
        # ====================================================

        print("\n" + "=" * 70)
        print("📈 HIGH MARGIN PRODUCTS")
        print("=" * 70)

        for index, product in enumerate(margin_products, start=1):

            print(
                f"{index}. {product['product']}\n"
                f"   Selling Price: ${product['selling_price']:.2f}\n"
                f"   Cost Price: ${product['cost_price']:.2f}\n"
                f"   Gross Margin: {product['gross_margin']:.2f}%\n"
            )

        # ====================================================
        # INVENTORY RISKS
        # ====================================================

        print("\n" + "=" * 70)
        print("📦 INVENTORY ACTIONS")
        print("=" * 70)

        if not inventory_risks:

            print("No immediate inventory risks detected.")

        else:

            for item in inventory_risks:

                print(
                    f"{item['product']}\n"
                    f"   Current Stock: {item['current_quantity']}\n"
                    f"   Reorder Level: {item['reorder_level']}\n"
                    f"   ACTION: {item['action']}\n"
                )

        print("\n" + "=" * 70)
        print("BUSINESS DECISION ENGINE COMPLETE")
        print("=" * 70)

    except Exception as e:

        print("\n❌ Business Decision Engine failed:")
        print(e)

    finally:

        if connection:
            connection.close()


if __name__ == "__main__":
    generate_business_decisions()