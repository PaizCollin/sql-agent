import sqlite3

DB_PATH = "company.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def setup_sample_database():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            budget REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            department_id INTEGER REFERENCES departments(id),
            salary REAL NOT NULL,
            hire_date TEXT NOT NULL,
            role TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY,
            employee_id INTEGER REFERENCES employees(id),
            amount REAL NOT NULL,
            sale_date TEXT NOT NULL,
            product TEXT NOT NULL
        );

        INSERT OR IGNORE INTO departments VALUES
            (1, 'Engineering', 2000000),
            (2, 'Sales', 1500000),
            (3, 'Marketing', 800000),
            (4, 'HR', 500000);

        INSERT OR IGNORE INTO employees VALUES
            (1, 'Alice Chen', 1, 120000, '2020-03-15', 'Senior Engineer'),
            (2, 'Bob Smith', 2, 85000, '2019-07-01', 'Sales Rep'),
            (3, 'Carol White', 1, 95000, '2021-01-10', 'Engineer'),
            (4, 'David Lee', 2, 92000, '2018-11-20', 'Senior Sales Rep'),
            (5, 'Eve Johnson', 3, 78000, '2022-04-05', 'Marketing Manager'),
            (6, 'Frank Brown', 4, 72000, '2020-09-30', 'HR Specialist'),
            (7, 'Grace Kim', 1, 140000, '2017-06-12', 'Staff Engineer'),
            (8, 'Henry Davis', 2, 88000, '2021-08-15', 'Sales Rep');

        INSERT OR IGNORE INTO sales VALUES
            (1, 2, 45000, '2024-01-15', 'Enterprise License'),
            (2, 4, 72000, '2024-01-20', 'Professional License'),
            (3, 2, 38000, '2024-02-10', 'Enterprise License'),
            (4, 8, 29000, '2024-02-14', 'Standard License'),
            (5, 4, 95000, '2024-03-01', 'Enterprise License'),
            (6, 2, 41000, '2024-03-15', 'Professional License'),
            (7, 8, 55000, '2024-04-02', 'Enterprise License'),
            (8, 4, 68000, '2024-04-18', 'Professional License');
    """)
    conn.commit()
    conn.close()


def list_tables() -> list[str]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [row[0] for row in cursor.fetchall()]
    conn.close()
    return tables


def describe_table(table_name: str) -> list[dict] | None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns = cursor.fetchall()
    conn.close()
    if not columns:
        return None
    return [
        {
            "name": col[1],
            "type": col[2],
            "not_null": bool(col[3]),
            "primary_key": bool(col[5]),
        }
        for col in columns
    ]


def execute_query(query: str) -> dict:
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(query)
        rows = cursor.fetchmany(100)  # cap results at 100 rows
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        conn.close()
        return {"columns": columns, "rows": rows, "row_count": len(rows)}
    except Exception as e:
        conn.close()
        return {"error": str(e)}
