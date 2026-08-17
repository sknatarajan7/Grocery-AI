import oracledb
from datetime import datetime
from oracle_connection import get_connection


def get_market_basket_analysis(start_date, end_date, top_n=20):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        start_date = datetime.strptime(
            start_date, "%Y-%m-%d"
        )

        end_date = datetime.strptime(
            end_date, "%Y-%m-%d"
        )

        # =====================================================
        # 1. TOTAL TRANSACTIONS
        # =====================================================

        cursor.execute("""
            SELECT COUNT(DISTINCT SALE_ID)
            FROM SALES
            WHERE SALE_DATE >= :start_date
              AND SALE_DATE < :end_date
        """, {
            "start_date": start_date,
            "end_date": end_date
        })

        total_transactions = cursor.fetchone()[0]

        # =====================================================
        # 2. PRODUCT TRANSACTIONS
        # =====================================================

        cursor.execute("""
            SELECT
                si.PRODUCT_ID,
                COUNT(DISTINCT si.SALE_ID)
            FROM SALE_ITEMS si
            JOIN SALES s
                ON s.SALE_ID = si.SALE_ID
            WHERE s.SALE_DATE >= :start_date
              AND s.SALE_DATE < :end_date
            GROUP BY si.PRODUCT_ID
        """, {
            "start_date": start_date,
            "end_date": end_date
        })

        product_transactions = {
            row[0]: row[1]
            for row in cursor.fetchall()
        }

        # =====================================================
        # 3. PRODUCT PAIRS
        # =====================================================

        cursor.execute("""
            SELECT
                p1.PRODUCT_ID,
                p1.PRODUCT_NAME,
                p2.PRODUCT_ID,
                p2.PRODUCT_NAME,
                COUNT(DISTINCT si1.SALE_ID)
                    AS PAIR_TRANSACTIONS

            FROM SALE_ITEMS si1

            JOIN SALE_ITEMS si2
                ON si1.SALE_ID = si2.SALE_ID
               AND si1.PRODUCT_ID < si2.PRODUCT_ID

            JOIN SALES s
                ON s.SALE_ID = si1.SALE_ID

            JOIN PRODUCTS p1
                ON p1.PRODUCT_ID = si1.PRODUCT_ID

            JOIN PRODUCTS p2
                ON p2.PRODUCT_ID = si2.PRODUCT_ID

            WHERE s.SALE_DATE >= :start_date
              AND s.SALE_DATE < :end_date

            GROUP BY
                p1.PRODUCT_ID,
                p1.PRODUCT_NAME,
                p2.PRODUCT_ID,
                p2.PRODUCT_NAME

            ORDER BY
                PAIR_TRANSACTIONS DESC
        """, {
            "start_date": start_date,
            "end_date": end_date
        })

        pairs = cursor.fetchall()

        # =====================================================
        # 4. CALCULATE METRICS
        # =====================================================

        results = []

        for row in pairs:

            product_a_id = row[0]
            product_a_name = row[1]

            product_b_id = row[2]
            product_b_name = row[3]

            pair_transactions = row[4]

            a_transactions = product_transactions.get(
                product_a_id, 0
            )

            b_transactions = product_transactions.get(
                product_b_id, 0
            )

            if (
                total_transactions == 0
                or a_transactions == 0
                or b_transactions == 0
            ):
                continue

            # Support
            support = (
                pair_transactions /
                total_transactions
            )

            # Confidence A -> B
            confidence_a_to_b = (
                pair_transactions /
                a_transactions
            )

            # Confidence B -> A
            confidence_b_to_a = (
                pair_transactions /
                b_transactions
            )

            # Lift
            lift = (
                pair_transactions *
                total_transactions
            ) / (
                a_transactions *
                b_transactions
            )

            results.append({
                "product_a": product_a_name,
                "product_b": product_b_name,
                "pair_transactions": pair_transactions,
                "a_transactions": a_transactions,
                "b_transactions": b_transactions,
                "support": round(support, 4),
                "confidence_a_to_b": round(
                    confidence_a_to_b, 4
                ),
                "confidence_b_to_a": round(
                    confidence_b_to_a, 4
                ),
                "lift": round(lift, 4)
            })

        # =====================================================
        # 5. RANK BY LIFT
        # =====================================================

        # Minimum evidence threshold
        MIN_PAIR_TRANSACTIONS = 15
        MIN_LIFT = 1.20

        filtered_results = [
            r for r in results
                if r["pair_transactions"] >= MIN_PAIR_TRANSACTIONS
                and r["lift"] >= MIN_LIFT
        ]

        filtered_results.sort(
            key=lambda x: x["lift"],
            reverse=True
        )

        return filtered_results[:top_n]

    finally:

        cursor.close()
        conn.close()


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    print("=" * 70)
    print("MARKET BASKET ANALYSIS")
    print("=" * 70)

    results = get_market_basket_analysis(
        "2026-07-01",
        "2026-08-01",
        top_n=20
    )

    for i, result in enumerate(results, 1):

        print()
        print(
            f"{i}. "
            f"{result['product_a']} + "
            f"{result['product_b']}"
        )

        print(
            f"   Together: "
            f"{result['pair_transactions']}"
        )

        print(
            f"   Support: "
            f"{result['support']}"
        )

        print(
            f"   Confidence A→B: "
            f"{result['confidence_a_to_b']}"
        )

        print(
            f"   Confidence B→A: "
            f"{result['confidence_b_to_a']}"
        )

        print(
            f"   Lift: "
            f"{result['lift']}"
        )