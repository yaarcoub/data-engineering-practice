import psycopg2


def main():
    host = "postgres"
    database = "postgres"
    port = 5432
    user = "postgres"
    pas = "postgres"
    conn = psycopg2.connect(host=host,port=port, database=database, user=user, password=pas)
    # your code here
    cursor = conn.cursor()
    # 1. Drop existing tables
    cursor.execute("""
    DROP TABLE IF EXISTS
        transaction,
        product,
        account
        CASCADE;
        """)
    conn.commit()

    with open("script.sql","r") as file :
        sql_script = file.read()
    cursor.execute(sql_script) 
    conn.commit() 

    print(" all table are created successfully ")

    with open("data/accounts.csv", "r", encoding="utf-8") as file:
        cursor.copy_expert(
                """
                COPY account (
                    customer_id,
                    first_name,
                    last_name,
                    address_1,
                    address_2,
                    city,
                    state,
                    zip_code,
                    join_date
                )
                FROM STDIN
                WITH (FORMAT CSV, HEADER TRUE)
                """,
                file
            )

        # 2. Load products
        with open("data/products.csv", "r", encoding="utf-8") as file:
            cursor.copy_expert(
                """
                COPY product (
                    product_id,
                    product_code,
                    product_description
                )
                FROM STDIN
                WITH (FORMAT CSV, HEADER TRUE)
                """,
                file
            )

        # 3. Load transactions
        with open("data/transactions.csv", "r", encoding="utf-8") as file:
            cursor.copy_expert(
                """
                COPY transaction (
                    transaction_id,
                    transaction_date,
                    product_id,
                    product_code,
                    product_description,
                    quantity,
                    account_id
                )
                FROM STDIN
                WITH (FORMAT CSV, HEADER TRUE)
                """,
                file
            )

    conn.commit()    
    print(" all data are inserted successfully ")
    cursor.execute("SELECT COUNT(*) FROM account")
    print("Accounts:", cursor.fetchone()[0])

    cursor.execute("SELECT COUNT(*) FROM product")
    print("Products:", cursor.fetchone()[0])

    cursor.execute("SELECT COUNT(*) FROM transaction")
    print("Transactions:", cursor.fetchone()[0])       
    conn.close
 


if __name__ == "__main__":
    main()
