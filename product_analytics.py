from oracle_connection import get_connection


# ============================================================
# PRODUCT ANALYTICS
# ============================================================

def get_product_analytics(start_date, end_date, top_n=20):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT
                p.PRODUCT_ID,
                p.PRODUCT_NAME,
                p.CATEGORY,

                SUM(si.QUANTITY) AS TOTAL_UNITS_SOLD,

                SUM(si.TOTAL_AMOUNT) AS TOTAL_REVENUE,

                SUM(p.COST_PRICE * si.QUANTITY) AS TOTAL_COST,

                SUM(si.TOTAL_AMOUNT)
                    - SUM(p.COST_PRICE * si.QUANTITY)
                    AS GROSS_PROFIT,

                CASE
                    WHEN SUM(si.TOTAL_AMOUNT) = 0
                    THEN 0
                    ELSE
                        (
                            (
                                SUM(si.TOTAL_AMOUNT)
                                - SUM(p.COST_PRICE * si.QUANTITY)
                            )
                            / SUM(si.TOTAL_AMOUNT)
                        ) * 100
                END AS GROSS_MARGIN_PERCENT,

                p.SELLING_PRICE,
                p.COST_PRICE,

                NVL(i.CURRENT_QUANTITY, 0)
                    AS CURRENT_QUANTITY,

                p.REORDER_LEVEL

            FROM SALE_ITEMS si

            JOIN SALES s
                ON si.SALE_ID = s.SALE_ID

            JOIN PRODUCTS p
                ON si.PRODUCT_ID = p.PRODUCT_ID

            LEFT JOIN INVENTORY i
                ON p.PRODUCT_ID = i.PRODUCT_ID

            WHERE s.SALE_DATE >= TO_DATE(
                :start_date,
                'YYYY-MM-DD'
            )

            AND s.SALE_DATE < TO_DATE(
                :end_date,
                'YYYY-MM-DD'
            )

            GROUP BY
                p.PRODUCT_ID,
                p.PRODUCT_NAME,
                p.CATEGORY,
                p.SELLING_PRICE,
                p.COST_PRICE,
                i.CURRENT_QUANTITY,
                p.REORDER_LEVEL

            ORDER BY
                TOTAL_REVENUE DESC

            FETCH FIRST :top_n ROWS ONLY
        """

        cursor.execute(
            query,
            {
                "start_date": start_date,
                "end_date": end_date,
                "top_n": top_n
            }
        )

        rows = cursor.fetchall()

        results = []

        for row in rows:

            results.append({
                "product_id": row[0],
                "product_name": row[1],
                "category": row[2],

                "units_sold": float(row[3] or 0),

                "revenue": float(row[4] or 0),

                "cost": float(row[5] or 0),

                "gross_profit": float(row[6] or 0),

                "gross_margin_percent": float(row[7] or 0),

                "selling_price": float(row[8] or 0),

                "cost_price": float(row[9] or 0),

                "current_quantity": float(row[10] or 0),

                "reorder_level": float(row[11] or 0)
            })

        return results

    finally:

        cursor.close()
        connection.close()


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    print("=" * 70)
    print("PRODUCT ANALYTICS")
    print("=" * 70)

    results = get_product_analytics(
        "2026-07-01",
        "2026-08-01",
        top_n=10
    )

    for i, product in enumerate(results, 1):

        print()
        print(
            f"{i}. {product['product_name']}"
        )

        print(
            f"   Category: "
            f"{product['category']}"
        )

        print(
            f"   Units Sold: "
            f"{product['units_sold']:.2f}"
        )

        print(
            f"   Revenue: "
            f"${product['revenue']:,.2f}"
        )

        print(
            f"   Cost: "
            f"${product['cost']:,.2f}"
        )

        print(
            f"   Gross Profit: "
            f"${product['gross_profit']:,.2f}"
        )

        print(
            f"   Gross Margin: "
            f"{product['gross_margin_percent']:.2f}%"
        )

        print(
            f"   Selling Price: "
            f"${product['selling_price']:.2f}"
        )

        print(
            f"   Current Inventory: "
            f"{product['current_quantity']:.2f}"
        )

        print(
            f"   Reorder Level: "
            f"{product['reorder_level']:.2f}"
        )