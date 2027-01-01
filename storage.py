import os

import psycopg

from psycopg.rows import dict_row

from dotenv import load_dotenv
load_dotenv()


def get_connection():
    password = os.getenv("DB_PASSWORD")
    db_name = os.getenv("DB_NAME")

    conn = psycopg.connect(
        dbname=db_name,
        user="postgres",
        password=password,
        host="localhost"
    )

    print(f"Connected to database: {conn.info.dbname}")

    return conn


#transactions
def load_transactions(
        txn_type = None,
        category = None,
        search = None,
        project_id = None,
        min_amount = None,
        max_amount = None,
        start_date = None,
        end_date = None,
        sort_by = None,
        sort_order = None,
        limit=20,
        offset=0):
        
    sort_columns = {
    "date": "date",
    "amount": "amount"
    }
    sort_directions = {
    "asc": "ASC",
    "desc": "DESC"
    }
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            query = "SELECT * FROM transactions WHERE TRUE"
            params = []

            if txn_type is not None:
                query += " AND type = %s"
                params.append(txn_type)

            if category is not None:
                query += " AND category = %s"
                params.append(category)

            if search is not None:
                query += " AND (description ILIKE %s OR category ILIKE %s)"
                params.extend([f"%{search}%", f"%{search}%"])

            if project_id is not None:
                query += " AND project_id = %s"
                params.append(project_id)

            if min_amount is not None:
                query += " AND amount >= %s"
                params.append(min_amount)

            if max_amount is not None:
                query += " AND amount <= %s"
                params.append(max_amount)

            if start_date is not None:
                query += " AND date >= %s"
                params.append(start_date)

            if end_date is not None:
                query += " AND date <= %s"
                params.append(end_date)

            count_query = query.replace("SELECT *", "SELECT COUNT(*) as count")
            cur.execute(count_query, params)
            txn_count = cur.fetchone()

            column = sort_columns.get(sort_by, "date")
            direction = sort_directions.get(sort_order, "DESC")
            query += f" ORDER BY {column} {direction}, id ASC"

            query += " LIMIT %s OFFSET %s"
            params.extend([limit, offset])

            cur.execute(query, params)
            transactions = cur.fetchall()

            return transactions, txn_count["count"]


def load_one_transaction(txn_id):
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT * FROM transactions " \
                        "WHERE id = %s",
                        (txn_id, )
            )
            result = cur.fetchone()
            return result
        


def save_transaction(txn_type, category, description, date, amount, project_id):
    with get_connection() as conn:
        print("SAVE TRANSACTION DATABASE:", conn.info.dbname)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO transactions(type, category, description, date, amount, project_id) " \
                "VALUES(%s, %s, %s, %s, %s, %s) "
                "RETURNING id",
                (txn_type, category, description, date, amount, project_id )
                )
            result = cur.fetchone()
            return result[0]

def update_transaction(txn_type, category, description, date, amount, project_id, edit_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE transactions " \
                "SET type = %s, " \
                "category = %s, " \
                "description = %s, " \
                "date = %s, " \
                "amount = %s, " \
                "project_id = %s " \
                "WHERE id = %s" ,
                (txn_type, category, description, date, amount, project_id, edit_id)
            )
            return cur.rowcount



def delete_transaction(del_id):
    with get_connection() as conn:
        with conn.cursor() as cur: 
            cur.execute(
                "DELETE FROM transactions " \
                "WHERE id = %s",
                (del_id, )
            )
            return cur.rowcount


def load_transactions_with_project_names():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT transactions.* , projects.name as project_name " \
                        "FROM transactions " \
                        "LEFT JOIN projects ON transactions.project_id = projects.id" \
            )
            result = cur.fetchall()
            return result



#===========================================

#Projects

def load_projects():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT * FROM projects")
            projects = cur.fetchall()
            return projects 


def load_one_project(project_id):
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute("SELECT * FROM projects " \
                        "WHERE id = %s",
                        (project_id, )
            )
            project = cur.fetchone()
            return project


def save_project(project_name, description, client_id, start_date, end_date, estimated_revenue):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO projects (name, description, client_id, start_date, end_date, estimated_revenue) " \
                "VALUES(%s, %s, %s, %s, %s, %s) " \
                "RETURNING id",
                (project_name, description, client_id, start_date, end_date, estimated_revenue)
                )
            result = cur.fetchone()
            return result[0]


def update_project(project_name, description, client_id, start_date, end_date, estimated_revenue, edit_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE projects " \
                "SET name = %s, " \
                "description = %s, " \
                "client_id = %s, " \
                "start_date = %s, " \
                "end_date = %s, " \
                "estimated_revenue = %s " \
                "WHERE id = %s" ,
                (project_name, description, client_id, start_date, end_date, estimated_revenue, edit_id)
            )
            return cur.rowcount


def delete_project(project_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM projects " \
                        "WHERE id = %s",
                        (project_id, )
            )
            return cur.rowcount




def get_project_stats(project_id):

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    p.id,
                    COUNT(t.id),
                    COALESCE(SUM(CASE
                        WHEN t.type = 'income' THEN t.amount
                        ELSE 0
                    END), 0),
                    COALESCE(SUM(CASE
                        WHEN t.type = 'expense' THEN t.amount
                        ELSE 0
                    END), 0)
                FROM projects p
                LEFT JOIN transactions t
                    ON p.id = t.project_id
                WHERE p.id = %s
                GROUP BY p.id
                """,
                (project_id, )
            )

            result = cur.fetchone()

            if result is None:
                return None

            return {
                "project_id": result[0],
                "transaction_count": result[1],
                "income": result[2],
                "expense": result[3]
            }


def get_project_transaction_ids(project_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id " \
                        "FROM transactions " \
                        "WHERE project_id = %s",
                        (project_id, )
            )
            res = cur.fetchall()
            txn_ids = [row[0] for row in res]

            return txn_ids

###CLIENTS#######

def save_client(client_name, gstin, address, phone, email):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO clients(name, gstin, address, phone, email) " \
                "VALUES(%s, %s, %s, %s, %s) " \
                "RETURNING id",
                (client_name, gstin, address, phone, email)
            )
            result = cur.fetchone()
            return result[0]

def load_clients():
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT * FROM clients"
            )
            clients = cur.fetchall()
            return clients

def load_one_client(client_id):
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT * FROM clients " \
                "WHERE id = %s",
                (client_id, )
            )
            client = cur.fetchone()
            return client

def update_client(client_name, gstin, address, phone, email, edit_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE clients " \
                "SET name = %s, " \
                "gstin = %s, " \
                "address = %s, " \
                "phone = %s, " \
                "email = %s " \
                "WHERE id = %s",
                (client_name, gstin, address, phone, email, edit_id)
            )
            return cur.rowcount

def delete_client(del_id):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM clients " \
                "WHERE id = %s",
                (del_id, )
            )

            return cur.rowcount

def load_client_with_projects(client_id):
    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "SELECT "
                "c.id AS client_id, "
                "c.name AS client_name, "
                "c.gstin, "
                "c.address, "
                "c.phone, "
                "c.email, "
                "p.id AS project_id, "
                "p.name AS project_name, "
                "p.start_date, "
                "p.end_date, "
                "p.estimated_revenue "
                "FROM clients AS c "
                "LEFT JOIN projects AS p "
                "ON c.id = p.client_id "
                "WHERE c.id = %s",
                (client_id,)
            )   
            return cur.fetchall()