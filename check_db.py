import sqlite3

conn = sqlite3.connect("authentication.db")
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")

tables = cursor.fetchall()

for table in tables:
    table_name = table[0]

    print("\nTABLE:", table_name)

    cursor.execute(f'PRAGMA table_info("{table_name}")')
    columns = cursor.fetchall()

    print("COLUMNS:", [col[1] for col in columns])

    cursor.execute(f'SELECT * FROM "{table_name}"')
    rows = cursor.fetchall()

    for row in rows:
        print(row)

conn.close()