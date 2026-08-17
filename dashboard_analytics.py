from datetime import date, timedelta
from oracle_connection import get_connection


# ============================================================
# GROCERY AI - DASHBOARD ANALYTICS
# ============================================================

from datetime import date, timedelta
from oracle_connection import get_connection


def get_dashboard_data():

    conn = get_connection()

    try:

        cursor = conn.cursor()

        # =====================================================
        # CURRENT MONTH-TO-DATE
        # =====================================================

        today = date.today()

        month_start = today.replace(day=1)

        tomorrow = today + timedelta(days=1)

        # =====================================================
        # KEY PERFORMANCE INDICATORS
        # =====================================================

        cursor.execute("""
            SELECT
                NVL(SUM(si.TOTAL_AMOUNT), 0) AS TOTAL_REVENUE,

                COUNT(DISTINCT s.SALE_ID) AS TOTAL_TRANSACTIONS,

                NVL(SUM(si.QUANTITY), 0) AS TOTAL_UNITS_SOLD,

                NVL(
                    SUM(si.TOTAL_AMOUNT)
                    - SUM(si.QUANTITY * p.COST_PRICE),
                    0
                ) AS GROSS_PROFIT

            FROM SALES s

            JOIN SALE_ITEMS si
                ON s.SALE_ID = si.SALE_ID

            JOIN PRODUCTS p
                ON si.PRODUCT_ID = p.PRODUCT_ID

            WHERE s.SALE_DATE >= :month_start
              AND s.SALE_DATE < :tomorrow
        """, {
            "month_start": month_start,
            "tomorrow": tomorrow
        })

        row = cursor.fetchone()

        total_revenue = float(row[0] or 0)
        transactions = int(row[1] or 0)
        units_sold = float(row[2] or 0)
        gross_profit = float(row[3] or 0)

        # =====================================================
        # GROSS MARGIN
        # =====================================================

        if total_revenue > 0:

            gross_margin = (
                gross_profit /
                total_revenue
            ) * 100

        else:

            gross_margin = 0

        # =====================================================
        # TOP PRODUCTS BY REVENUE
        # =====================================================

        cursor.execute("""
            SELECT
                p.PRODUCT_NAME,
                SUM(si.TOTAL_AMOUNT) AS REVENUE

            FROM SALES s

            JOIN SALE_ITEMS si
                ON s.SALE_ID = si.SALE_ID

            JOIN PRODUCTS p
                ON si.PRODUCT_ID = p.PRODUCT_ID

            WHERE s.SALE_DATE >= :month_start
              AND s.SALE_DATE < :tomorrow

            GROUP BY
                p.PRODUCT_NAME

            ORDER BY
                REVENUE DESC

            FETCH FIRST 5 ROWS ONLY
        """, {
            "month_start": month_start,
            "tomorrow": tomorrow
        })

        top_products = cursor.fetchall()

        # =====================================================
        # RETURN DASHBOARD DATA
        # =====================================================

        return {

            "period_start": month_start,
            "period_end": today,

            "total_revenue": total_revenue,

            "total_transactions": transactions,

            "total_units_sold": units_sold,

            "gross_profit": gross_profit,

            "gross_margin": gross_margin,

            "top_products": top_products
        }

    finally:

        cursor.close()
        conn.close()


# ============================================================
# TEST DASHBOARD
# ============================================================

def print_dashboard():

    print("=" * 70)
    print("GROCERY AI EXECUTIVE DASHBOARD")
    print("=" * 70)

    data = get_dashboard_data()

    # --------------------------------------------------------
    # KPIs
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("KEY PERFORMANCE INDICATORS")
    print("=" * 70)

    print(
        f"\nTotal Revenue: "
        f"${data['total_revenue']:,.2f}"
    )

    print(
        f"Total Transactions: "
        f"{data['total_transactions']:,}"
    )

    print(
        f"Total Units Sold: "
        f"{data['total_units_sold']:,.2f}"
    )

    print(
        f"Gross Profit: "
        f"${data['gross_profit']:,.2f}"
    )

    print(
        f"Gross Margin: "
        f"{data['gross_margin']:.2f}%"
    )

    # --------------------------------------------------------
    # TOP PRODUCTS
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("TOP 5 PRODUCTS BY REVENUE")
    print("=" * 70)

    for index, item in enumerate(
        data["top_products"],
        start=1
    ):

        print(
            f"{index}. "
            f"{item['product']} - "
            f"${item['revenue']:,.2f}"
        )

    # --------------------------------------------------------
    # CATEGORIES
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("REVENUE BY CATEGORY")
    print("=" * 70)

    for item in data["categories"]:

        print(
            f"{item['category']}: "
            f"${item['revenue']:,.2f}"
        )

    # --------------------------------------------------------
    # EXPIRY
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("EXPIRING PRODUCTS")
    print("=" * 70)

    if data["expiring_products"]:

        for item in data["expiring_products"]:

            print(
                f"{item['product']} | "
                f"Expiry: {item['expiry_date']} | "
                f"Quantity: {item['quantity']}"
            )

    else:

        print("No products expiring within 10 days.")

    # --------------------------------------------------------
    # REORDER
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("REORDER ALERTS")
    print("=" * 70)

    if data["reorder_products"]:

        for item in data["reorder_products"]:

            print(
                f"{item['product']} | "
                f"Stock: {item['current_stock']} | "
                f"Reorder Level: {item['reorder_level']}"
            )

    else:

        print("No immediate reorder alerts.")

    # --------------------------------------------------------
    # HIGH MARGIN
    # --------------------------------------------------------

    print("\n" + "=" * 70)
    print("TOP 5 HIGH-MARGIN PRODUCTS")
    print("=" * 70)

    for index, item in enumerate(
        data["high_margin_products"],
        start=1
    ):

        print(
            f"{index}. "
            f"{item['product']} | "
            f"Margin: {item['margin']:.2f}%"
        )

    print("\n" + "=" * 70)
    print("DASHBOARD ANALYTICS COMPLETE")
    print("=" * 70)

def get_dashboard_summary():
    """
    Return dashboard data for the Gradio UI.
    """

    return get_dashboard_data()

# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    print_dashboard()