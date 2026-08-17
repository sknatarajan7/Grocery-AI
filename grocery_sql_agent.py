from langchain_ollama import ChatOllama

from schema_context import GROCERY_SCHEMA
from sql_executor import execute_query


# ============================================================
# LLM
# ============================================================

llm = ChatOllama(
    model="llama3.1:8b",
    temperature=0
)


# ============================================================
# GENERATE SQL
# ============================================================

def generate_sql(question: str) -> str:

    prompt = f"""
You are an expert Oracle SQL developer working with a grocery
store database.

Convert the user's question into ONE correct Oracle SELECT
statement.

DATABASE INFORMATION:

{GROCERY_SCHEMA}


============================================================
GENERAL SQL RULES
============================================================

- Database is Oracle.
- Return exactly ONE SELECT statement.
- Never use LIMIT.
- Never use TOP.
- Never use OFFSET.
- For Top-N queries use FETCH FIRST N ROWS ONLY.
- Use only tables and columns explicitly present in the schema.
- Always use table aliases.
- Never invent table names.
- Never invent column names.
- Never INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE or MERGE.
- Avoid unnecessary joins.
- Make sure every join is logically valid.


============================================================
IMPORTANT SALES RULES
============================================================

The SALES table contains transaction-level information.

Use:

    SALES.TOTAL_AMOUNT

for total store revenue.

The SALE_ITEMS table contains individual product-line amounts.

Use:

    SALE_ITEMS.TOTAL_AMOUNT

for product-level revenue.

DO NOT invent columns such as:

    SALES.TOTAL_REVENUE
    SALES.REVENUE
    SALE_ITEMS.REVENUE


============================================================
TRANSACTION COUNT
============================================================

For transaction volume use:

    COUNT(DISTINCT s.SALE_ID)

When comparing multiple periods, calculate each period
independently using CASE expressions.


============================================================
AVERAGE TRANSACTION VALUE
============================================================

When the user asks for average transaction value, you may
return:

    total revenue
    transaction count

Python can calculate:

    revenue / transaction count

Do not create incorrect formulas based on SALE_ITEMS rows.


============================================================
MONTH FILTERS
============================================================

For July 2026:

    s.SALE_DATE >= DATE '2026-07-01'
    AND s.SALE_DATE < DATE '2026-08-01'


For August 2026 MTD:

    s.SALE_DATE >= DATE '2026-08-01'
    AND s.SALE_DATE < DATE '2026-08-17'


August 2026 should be treated as:

    August 1-16, 2026

because the current project date is August 17, 2026.


============================================================
MONTH COMPARISON
============================================================

When comparing July and August, NEVER join the two periods
together using SALE_ID.

Do NOT do:

    JOIN SALES s2
        ON s1.SALE_ID = s2.SALE_ID

Instead use conditional aggregation.

Example:

SELECT

    SUM(
        CASE
            WHEN s.SALE_DATE >= DATE '2026-07-01'
             AND s.SALE_DATE < DATE '2026-08-01'
            THEN s.TOTAL_AMOUNT
            ELSE 0
        END
    ) AS JULY_REVENUE,

    SUM(
        CASE
            WHEN s.SALE_DATE >= DATE '2026-08-01'
             AND s.SALE_DATE < DATE '2026-08-17'
            THEN s.TOTAL_AMOUNT
            ELSE 0
        END
    ) AS AUGUST_REVENUE,

    COUNT(
        DISTINCT CASE
            WHEN s.SALE_DATE >= DATE '2026-07-01'
             AND s.SALE_DATE < DATE '2026-08-01'
            THEN s.SALE_ID
        END
    ) AS JULY_TRANSACTIONS,

    COUNT(
        DISTINCT CASE
            WHEN s.SALE_DATE >= DATE '2026-08-01'
             AND s.SALE_DATE < DATE '2026-08-17'
            THEN s.SALE_ID
        END
    ) AS AUGUST_TRANSACTIONS

FROM SALES s;


============================================================
PRODUCT REVENUE
============================================================

For product revenue:

    SALES
       ↓
    SALE_ITEMS
       ↓
    PRODUCTS

Use:

    SUM(si.TOTAL_AMOUNT)

for product revenue.

Example:

SELECT
    p.PRODUCT_ID,
    p.PRODUCT_NAME,
    SUM(si.TOTAL_AMOUNT) AS PRODUCT_REVENUE
FROM SALE_ITEMS si
JOIN SALES s
    ON si.SALE_ID = s.SALE_ID
JOIN PRODUCTS p
    ON si.PRODUCT_ID = p.PRODUCT_ID
WHERE s.SALE_DATE >= DATE '2026-07-01'
AND s.SALE_DATE < DATE '2026-08-01'
GROUP BY
    p.PRODUCT_ID,
    p.PRODUCT_NAME
ORDER BY PRODUCT_REVENUE DESC
FETCH FIRST 5 ROWS ONLY;


============================================================
PERCENTAGE OF TOTAL STORE REVENUE
============================================================

If the user asks what percentage of total store revenue a
product contributes, calculate the denominator independently.

Example:

SELECT
    p.PRODUCT_ID,
    p.PRODUCT_NAME,
    SUM(si.TOTAL_AMOUNT) AS PRODUCT_REVENUE,
    ROUND(
        (
            SUM(si.TOTAL_AMOUNT) /
            NULLIF(
                (
                    SELECT SUM(s2.TOTAL_AMOUNT)
                    FROM SALES s2
                    WHERE s2.SALE_DATE >= DATE '2026-07-01'
                    AND s2.SALE_DATE < DATE '2026-08-01'
                ),
                0
            )
        ) * 100,
        2
    ) AS REVENUE_PERCENTAGE
FROM SALE_ITEMS si
JOIN SALES s
    ON si.SALE_ID = s.SALE_ID
JOIN PRODUCTS p
    ON si.PRODUCT_ID = p.PRODUCT_ID
WHERE s.SALE_DATE >= DATE '2026-07-01'
AND s.SALE_DATE < DATE '2026-08-01'
GROUP BY
    p.PRODUCT_ID,
    p.PRODUCT_NAME
ORDER BY PRODUCT_REVENUE DESC
FETCH FIRST 5 ROWS ONLY;


============================================================
WORST SELLING PRODUCT
============================================================

For worst selling product:

1. Join SALES to SALE_ITEMS.
2. Join SALE_ITEMS to PRODUCTS.
3. Filter the requested period.
4. GROUP BY product.
5. SUM SALE_ITEMS.QUANTITY.
6. ORDER BY quantity ascending.
7. FETCH FIRST 1 ROW ONLY.


============================================================
INVENTORY QUESTIONS
============================================================

For inventory questions use the INVENTORY table and only the
columns defined in GROCERY_SCHEMA.

Do not invent inventory quantities or reorder thresholds.


============================================================
EXPIRY QUESTIONS
============================================================

For expiry questions use EXPIRY_TRACKING and the related
PRODUCTS information defined in GROCERY_SCHEMA.

Do not invent expiry dates.


============================================================
CUSTOMER QUESTIONS
============================================================

Do not invent customer information.

Transaction count is NOT the same as customer count.

Do not claim:

- unique customers
- customer acquisition
- customer retention
- repeat customers
- customer demographics

unless the schema explicitly contains customer-level data.


============================================================
OUTPUT
============================================================

Return ONLY ONE Oracle SELECT statement.

Do not return:

- explanations
- markdown
- ```sql
- comments
- multiple queries

USER QUESTION:

{question}

Return the SQL statement.
"""

    response = llm.invoke(prompt)

    raw_response = response.content.strip()


    # ========================================================
    # EXTRACT SQL
    # ========================================================

    if "```sql" in raw_response.lower():

        start = (
            raw_response.lower().find("```sql")
            + len("```sql")
        )

        end = raw_response.find("```", start)

        if end != -1:
            sql = raw_response[start:end].strip()
        else:
            sql = raw_response[start:].strip()

    elif "```" in raw_response:

        parts = raw_response.split("```")

        sql = ""

        for part in parts:

            if "SELECT" in part.upper():

                sql = part.strip()
                break

        if not sql:
            sql = raw_response

    else:

        select_position = raw_response.upper().find("SELECT")

        if select_position >= 0:

            sql = raw_response[select_position:]

        else:

            sql = raw_response


    # ========================================================
    # CLEAN SQL
    # ========================================================

    sql = sql.strip()

    if "```" in sql:

        sql = sql.split("```")[0].strip()

    sql = sql.rstrip(";").strip()

    return sql


# ============================================================
# SQL VALIDATION
# ============================================================

def validate_sql(sql: str) -> bool:

    normalized = sql.strip().upper()


    if not normalized.startswith("SELECT"):

        print("❌ SQL does not start with SELECT.")

        return False


    forbidden = [
        "INSERT ",
        "UPDATE ",
        "DELETE ",
        "DROP ",
        "ALTER ",
        "TRUNCATE ",
        "MERGE ",
        "GRANT ",
        "REVOKE ",
        "LIMIT ",
        "TOP ",
        "OFFSET "
    ]


    for keyword in forbidden:

        if keyword in normalized:

            print(
                f"❌ Forbidden SQL keyword detected: {keyword}"
            )

            return False


    return True


# ============================================================
# SAFE NUMBER CONVERSION
# ============================================================

def to_float(value):

    if value is None:

        return 0.0

    try:

        return float(value)

    except (TypeError, ValueError):

        return 0.0


# ============================================================
# DETECT PERFORMANCE COMPARISON
# ============================================================

def is_performance_comparison(question: str) -> bool:

    q = question.lower()


    performance_terms = [
        "store performing",
        "store performance",
        "sales performance",
        "compare july",
        "compare august",
        "compared with july",
        "compared to july",
        "revenue",
        "transaction volume",
        "average transaction value"
    ]


    # Strong indicator:
    # user is explicitly comparing periods AND
    # asks for store-level metrics.

    has_comparison = (
        "compare" in q
        or "compared" in q
    )


    has_performance_metric = (
        "transaction volume" in q
        or "average transaction value" in q
        or "store performance" in q
        or "store performing" in q
    )


    if has_comparison and has_performance_metric:

        return True


    return False


# ============================================================
# CALCULATE PERFORMANCE METRICS
# ============================================================

def calculate_metrics(results):

    if not results:

        return {}


    row = results[0]


    july_revenue = to_float(
        row.get("JULY_REVENUE", 0)
    )

    august_revenue = to_float(
        row.get("AUGUST_REVENUE", 0)
    )

    july_transactions = int(
        to_float(
            row.get("JULY_TRANSACTIONS", 0)
        )
    )

    august_transactions = int(
        to_float(
            row.get("AUGUST_TRANSACTIONS", 0)
        )
    )


    july_avg_transaction = (

        july_revenue / july_transactions

        if july_transactions > 0

        else 0
    )


    august_avg_transaction = (

        august_revenue / august_transactions

        if august_transactions > 0

        else 0
    )


    revenue_change = (
        august_revenue
        - july_revenue
    )


    revenue_change_percent = (

        (revenue_change / july_revenue) * 100

        if july_revenue != 0

        else 0
    )


    transaction_change = (
        august_transactions
        - july_transactions
    )


    transaction_change_percent = (

        (transaction_change / july_transactions) * 100

        if july_transactions != 0

        else 0
    )


    avg_transaction_change = (
        august_avg_transaction
        - july_avg_transaction
    )


    avg_transaction_change_percent = (

        (avg_transaction_change / july_avg_transaction) * 100

        if july_avg_transaction != 0

        else 0
    )


    return {

        "JULY_REVENUE": round(
            july_revenue,
            2
        ),

        "AUGUST_REVENUE": round(
            august_revenue,
            2
        ),

        "JULY_TRANSACTIONS": july_transactions,

        "AUGUST_TRANSACTIONS": august_transactions,

        "JULY_AVG_TRANSACTION_VALUE": round(
            july_avg_transaction,
            2
        ),

        "AUGUST_AVG_TRANSACTION_VALUE": round(
            august_avg_transaction,
            2
        ),

        "REVENUE_CHANGE": round(
            revenue_change,
            2
        ),

        "REVENUE_CHANGE_PERCENT": round(
            revenue_change_percent,
            2
        ),

        "TRANSACTION_CHANGE": transaction_change,

        "TRANSACTION_CHANGE_PERCENT": round(
            transaction_change_percent,
            2
        ),

        "AVG_TRANSACTION_VALUE_CHANGE": round(
            avg_transaction_change,
            2
        ),

        "AVG_TRANSACTION_VALUE_CHANGE_PERCENT": round(
            avg_transaction_change_percent,
            2
        )
    }


# ============================================================
# GENERATE BUSINESS INSIGHT
# ============================================================

def generate_business_insight(question: str, results):

    prompt = f"""
You are a grocery store business analyst.

USER QUESTION:

{question}


AUTHORITATIVE DATABASE RESULT:

{results}


============================================================
RULES
============================================================

Answer the user's question using ONLY the information contained
in the database result.

Do not invent facts.

Do not invent numbers.

Do not calculate new numbers unless the calculation is directly
obvious from the provided result.

Do not mention SQL.

Do not mention Python.

Do not mention the database.

Do not assume facts that are not present.

Transaction count is NOT the same as customer count.

Do not claim customer growth, customer decline, or customer
acquisition unless actual customer-level information exists.

Use dollar signs for monetary values.

Use commas for large numbers.

Be concise and business-oriented.

If the result contains multiple products, summarize the
important findings clearly.

If the user asks for the highest, lowest, top, or ranking,
respect the ordering in the result.

Return ONLY the business answer.
"""

    response = llm.invoke(prompt)

    return response.content.strip()


# ============================================================
# FORMAT PERFORMANCE ANSWER
# ============================================================

def format_performance_answer(metrics, insight):

    return f"""
### Store Performance

**Revenue**
- July: ${metrics['JULY_REVENUE']:,.2f}
- August MTD (August 1-16, 2026): ${metrics['AUGUST_REVENUE']:,.2f}
- Change: ${metrics['REVENUE_CHANGE']:,.2f} ({metrics['REVENUE_CHANGE_PERCENT']:.2f}%)

**Transaction Volume**
- July: {metrics['JULY_TRANSACTIONS']:,}
- August MTD: {metrics['AUGUST_TRANSACTIONS']:,}
- Change: {metrics['TRANSACTION_CHANGE']:,} ({metrics['TRANSACTION_CHANGE_PERCENT']:.2f}%)

**Average Transaction Value**
- July: ${metrics['JULY_AVG_TRANSACTION_VALUE']:,.2f}
- August MTD: ${metrics['AUGUST_AVG_TRANSACTION_VALUE']:,.2f}
- Change: ${metrics['AVG_TRANSACTION_VALUE_CHANGE']:,.2f} ({metrics['AVG_TRANSACTION_VALUE_CHANGE_PERCENT']:.2f}%)

**Business Insight**

{insight}
""".strip()


# ============================================================
# MAIN GROCERY AI FUNCTION
# ============================================================

def ask_grocery_ai(question: str):

    print("\n========================================")
    print("USER QUESTION")
    print("========================================")

    print(question)


    # --------------------------------------------------------
    # 1. Generate SQL
    # --------------------------------------------------------

    sql = generate_sql(question)


    print("\n========================================")
    print("GENERATED SQL")
    print("========================================")

    print(sql)


    # --------------------------------------------------------
    # 2. Validate SQL
    # --------------------------------------------------------

    if not validate_sql(sql):

        message = "❌ SQL validation failed."

        print("\n" + message)

        return message


    # --------------------------------------------------------
    # 3. Execute SQL
    # --------------------------------------------------------

    try:

        results = execute_query(sql)

    except Exception as e:

        message = f"❌ SQL execution failed:\n\n{e}"

        print("\n" + message)

        return message


    print("\n========================================")
    print("DATABASE RESULT")
    print("========================================")


    for row in results:

        print(row)


    # --------------------------------------------------------
    # 4. HANDLE PERFORMANCE QUESTIONS
    # --------------------------------------------------------

    if is_performance_comparison(question):

        print("\n========================================")
        print("CALCULATED BUSINESS METRICS")
        print("========================================")


        metrics = calculate_metrics(results)


        if not metrics:

            message = (
                "❌ No performance metrics were returned "
                "from the database."
            )

            print(message)

            return message


        for key, value in metrics.items():

            print(
                f"{key}: {value}"
            )


        print("\n========================================")
        print("GENERATING BUSINESS INSIGHT")
        print("========================================")


        try:

            insight = generate_business_insight(
                question,
                metrics
            )

        except Exception as e:

            message = (
                f"❌ Business insight generation failed:\n\n{e}"
            )

            print(message)

            return message


        final_answer = format_performance_answer(
            metrics,
            insight
        )


    # --------------------------------------------------------
    # 5. HANDLE GENERAL ANALYTICAL QUESTIONS
    # --------------------------------------------------------

    else:

        print("\n========================================")
        print("GENERATING BUSINESS ANSWER")
        print("========================================")


        if not results:

            final_answer = (
                "No matching data was found for this question."
            )

        else:

            try:

                final_answer = generate_business_insight(
                    question,
                    results
                )

            except Exception as e:

                final_answer = (
                    f"❌ Business answer generation failed:\n\n{e}"
                )


    # --------------------------------------------------------
    # 6. FINAL ANSWER
    # --------------------------------------------------------

    print("\n========================================")
    print("GROCERY AI ANSWER")
    print("========================================")

    print(final_answer)


    return final_answer


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    question = input("\nEnter your business question: ").strip()

    if not question:
        print("❌ Please enter a question.")
    else:
        ask_grocery_ai(question)