from oracle_connection import get_connection


# ============================================================
# INVENTORY & EXPIRY ANALYTICS
# ============================================================

def get_inventory_analytics():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        query = """
            SELECT
                p.PRODUCT_ID,
                p.PRODUCT_NAME,
                p.CATEGORY,
                p.SELLING_PRICE,
                p.COST_PRICE,
                p.REORDER_LEVEL,
                i.CURRENT_QUANTITY,
                NVL(i.DAMAGED_QUANTITY, 0) AS DAMAGED_QUANTITY,

                NVL(e.EXPIRING_QUANTITY, 0)
                    AS EXPIRING_QUANTITY,

                e.NEXT_EXPIRY_DATE,

                CASE
                    WHEN i.CURRENT_QUANTITY <= p.REORDER_LEVEL
                        THEN 'REORDER'

                    WHEN e.NEXT_EXPIRY_DATE IS NOT NULL
                         AND e.NEXT_EXPIRY_DATE <= TRUNC(SYSDATE) + 3
                        THEN 'EXPIRING_CRITICAL'

                    WHEN e.NEXT_EXPIRY_DATE IS NOT NULL
                         AND e.NEXT_EXPIRY_DATE <= TRUNC(SYSDATE) + 7
                        THEN 'EXPIRING_SOON'

                    ELSE 'OK'
                END AS ACTION_STATUS

            FROM PRODUCTS p

            LEFT JOIN INVENTORY i
                ON p.PRODUCT_ID = i.PRODUCT_ID

            LEFT JOIN (
                SELECT
                    PRODUCT_ID,
                    SUM(
                        CASE
                            WHEN EXPIRY_DATE <= TRUNC(SYSDATE) + 7
                            THEN QUANTITY
                            ELSE 0
                        END
                    ) AS EXPIRING_QUANTITY,

                    MIN(EXPIRY_DATE) AS NEXT_EXPIRY_DATE

                FROM EXPIRY_TRACKING

                WHERE STATUS IN (
                    'ACTIVE',
                    'EXPIRING_SOON'
                )

                GROUP BY PRODUCT_ID

            ) e
                ON p.PRODUCT_ID = e.PRODUCT_ID

            ORDER BY
                CASE
                    WHEN i.CURRENT_QUANTITY <= p.REORDER_LEVEL
                        THEN 1

                    WHEN e.NEXT_EXPIRY_DATE <= TRUNC(SYSDATE) + 3
                        THEN 2

                    WHEN e.NEXT_EXPIRY_DATE <= TRUNC(SYSDATE) + 7
                        THEN 3

                    ELSE 4
                END,

                p.PRODUCT_NAME
        """

        cursor.execute(query)

        rows = cursor.fetchall()

        results = []

        for row in rows:

            results.append({
                "product_id": row[0],
                "product_name": row[1],
                "category": row[2],
                "selling_price": float(row[3] or 0),
                "cost_price": float(row[4] or 0),
                "reorder_level": float(row[5] or 0),
                "current_quantity": float(row[6] or 0),
                "damaged_quantity": float(row[7] or 0),
                "expiring_quantity": float(row[8] or 0),
                "next_expiry_date": (
                    row[9].strftime("%Y-%m-%d")
                    if row[9]
                    else None
                ),
                "action_status": row[10]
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
    print("INVENTORY & EXPIRY ANALYTICS")
    print("=" * 70)

    results = get_inventory_analytics()

    for product in results:

        print()
        print(
            f"{product['product_name']}"
        )

        print(
            f"   Current Stock: "
            f"{product['current_quantity']:.2f}"
        )

        print(
            f"   Reorder Level: "
            f"{product['reorder_level']:.2f}"
        )

        print(
            f"   Expiring Quantity: "
            f"{product['expiring_quantity']:.2f}"
        )

        print(
            f"   Next Expiry: "
            f"{product['next_expiry_date']}"
        )

        print(
            f"   Damaged Quantity: "
            f"{product['damaged_quantity']:.2f}"
        )

        print(
            f"   ACTION: "
            f"{product['action_status']}"
        )