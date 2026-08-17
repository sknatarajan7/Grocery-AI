import oracledb


# ============================================================
# ORACLE DATABASE CONFIGURATION
# ============================================================

DB_USER = "your schema here"
DB_PASSWORD = "Your password here"

DB_HOST = "localhost"
DB_PORT = 1521
DB_SERVICE = "FREEPDB1"


def get_connection():
    """
    Create and return an Oracle database connection.
    """

    dsn = f"{DB_HOST}:{DB_PORT}/{DB_SERVICE}"

    connection = oracledb.connect(
        user=DB_USER,
        password=DB_PASSWORD,
        dsn=dsn
    )

    return connection


def test_connection():
    """
    Test Oracle connectivity and verify COOLPRO data.
    """

    connection = None

    try:
        connection = get_connection()

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                SYS_CONTEXT('USERENV', 'CURRENT_SCHEMA')
            FROM DUAL
        """)

        schema = cursor.fetchone()[0]

        print("========================================")
        print("Oracle Connection Successful")
        print("========================================")
        print(f"Current Schema: {schema}")

        cursor.execute("""
            SELECT COUNT(*)
            FROM SALES
        """)

        sales_count = cursor.fetchone()[0]

        print(f"Sales Records: {sales_count}")

        cursor.execute("""
            SELECT COUNT(*)
            FROM PRODUCTS
        """)

        product_count = cursor.fetchone()[0]

        print(f"Products: {product_count}")

        cursor.close()

    except Exception as e:

        print("========================================")
        print("Oracle Connection Failed")
        print("========================================")
        print(f"Error: {e}")

    finally:

        if connection:
            connection.close()


if __name__ == "__main__":
    test_connection()