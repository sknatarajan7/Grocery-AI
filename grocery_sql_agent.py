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

Convert the user's question into ONE Oracle SELECT statement.

DATABASE INFORMATION:

{GROCERY_SCHEMA}

IMPORTANT:

- Database is Oracle.
- Generate one SELECT statement.
- Never use LIMIT.
- Never use TOP.
- Never use OFFSET.
- For Top-N queries use FETCH FIRST N ROWS ONLY.
- Use only tables and columns in the schema.
- Always use table aliases.
- Never INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE or MERGE.

MONTH RULE:

If the user asks about a month, use a complete date range.

Example:

July 2026:

WHERE s.SALE_DATE >= DATE '2026-07-01'
AND s.SALE_DATE < DATE '2026-08-01'

WORST SELLING PRODUCT:

For worst selling product during a period:

1. Join SALES to SALE_ITEMS.
2. Join SALE_ITEMS to PRODUCTS.
3. Filter the requested date range.
4. GROUP BY PRODUCT_ID and PRODUCT_NAME.
5. SUM(SALE_ITEMS.QUANTITY).
6. ORDER BY total units ascending.
7. Use FETCH FIRST 1 ROW ONLY.

Example:

SELECT
    p.PRODUCT_ID,
    p.PRODUCT_NAME,
    SUM(si.QUANTITY) AS TOTAL_UNITS_SOLD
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
ORDER BY TOTAL_UNITS_SOLD ASC
FETCH FIRST 1 ROW ONLY

USER QUESTION:

{question}

Return the SQL statement.
"""

    response = llm.invoke(prompt)

    raw_response = response.content.strip()

    # ========================================================
    # EXTRACT SQL FROM LLM RESPONSE
    # ========================================================

    # If the model returned a markdown SQL block
    if "```sql" in raw_response.lower():

        start = raw_response.lower().find("```sql") + len("```sql")

        end = raw_response.find("```", start)

        if end != -1:
            sql = raw_response[start:end].strip()
        else:
            sql = raw_response[start:].strip()

    # If the model returned a generic code block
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

        # Find the SELECT statement inside explanatory text
        select_position = raw_response.upper().find("SELECT")

        if select_position >= 0:

            sql = raw_response[select_position:]

        else:

            sql = raw_response

    # ========================================================
    # CLEAN SQL
    # ========================================================

    sql = sql.strip()

    # Remove trailing markdown fence if present
    if "```" in sql:
        sql = sql.split("```")[0].strip()

    return sql

# ============================================================
# SQL VALIDATION
# ============================================================
def validate_sql(sql: str) -> bool:

    normalized = sql.strip().upper()

    # Must start with SELECT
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
# GENERATE BUSINESS ANSWER
# ============================================================

def generate_answer(question: str, results):

    prompt = f"""
You are a grocery store business analyst.

USER QUESTION:

{question}

DATABASE RESULT:

{results}

Answer the user's question using ONLY the information
contained in the database result.

Rules:

- Do not invent facts.
- Do not speculate.
- Do not make assumptions about seasonal factors.
- Do not invent causes or explanations.
- Do not mention SQL.
- Do not mention the database.
- Use dollar signs for monetary values.
- Use commas for large numbers.
- Be concise.
- Clearly state the answer to the user's question.
"""

    response = llm.invoke(prompt)

    return response.content.strip()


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
    # 4. Generate Business Answer
    # --------------------------------------------------------

    print("\n========================================")
    print("GENERATING BUSINESS ANSWER")
    print("========================================")

    try:

        answer = generate_answer(
            question,
            results
        )

    except Exception as e:

        message = f"❌ Answer generation failed:\n\n{e}"

        print("\n" + message)

        return message

    # --------------------------------------------------------
    # 5. Print AND RETURN answer
    # --------------------------------------------------------

    print("\n========================================")
    print("GROCERY AI ANSWER")
    print("========================================")

    print(answer)

    return answer

# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    question = "What products are expiring in the next 10 days?"

    ask_grocery_ai(question)