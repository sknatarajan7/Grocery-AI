from oracle_connection import get_connection


def execute_query(sql: str):
    """
    Execute a read-only SQL query against the COOLPRO schema.

    Returns:
        list[dict]: Query results as dictionaries.
    """

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute(sql)

        columns = [col[0] for col in cursor.description]

        rows = cursor.fetchall()

        results = [
            dict(zip(columns, row))
            for row in rows
        ]

        return results

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


if __name__ == "__main__":

    sql = """
        SELECT
            COUNT(*) AS TOTAL_SALES
        FROM SALES
    """

    results = execute_query(sql)

    print("========================================")
    print("SQL Execution Test")
    print("========================================")

    for row in results:
        print(row)