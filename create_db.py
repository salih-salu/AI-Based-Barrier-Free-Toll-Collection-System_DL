import sqlite3

conn = sqlite3.connect("toll.db")

cursor = conn.cursor()

# cursor.execute("""
# CREATE TABLE IF NOT EXISTS vehicles (
# id INTEGER PRIMARY KEY AUTOINCREMENT,
# plate_number TEXT UNIQUE,
# owner_name TEXT,
# fastag_account TEXT,
# balance REAL
# )
# """)

# cursor.execute("""
# INSERT OR IGNORE INTO vehicles
# (plate_number, owner_name, fastag_account, balance)
# VALUES
# ('KL07AB1234', 'Rahul Kumar', 'FT10001', 500.00)
# """)

# cursor.execute("""
# INSERT OR IGNORE INTO vehicles
# (plate_number, owner_name, fastag_account, balance)
# VALUES
# ('KL58CD5678', 'Arun Nair', 'FT10002', 350.00)
# """)

# cursor.execute("""
# INSERT OR IGNORE INTO vehicles
# (plate_number, owner_name, fastag_account, balance)
# VALUES
# ('TN10XY9999', 'John Mathew', 'FT10003', 800.00)
# """)

# cursor.execute("""
# INSERT OR IGNORE INTO vehicles
# (plate_number, owner_name, fastag_account, balance)
# VALUES
# ('MH20EE7602', 'Salih CK', 'FT10004', 3500.00)
# """)

# cursor.execute("""
# INSERT OR IGNORE INTO vehicles
# (plate_number, owner_name, fastag_account, balance)
# VALUES
# ('J389NLT', 'jomon IPS', 'FT10005', 730.00)
# """)

# cursor.execute("""
# ALTER TABLE vehicles
# ADD COLUMN toll_at DATETIME
# """)

# cursor.execute("""
# CREATE TABLE toll_plaza_details (
#     table_id INTEGER PRIMARY KEY AUTOINCREMENT,
#     vehicle_id INTEGER,
#     time_at TEXT,
#     FOREIGN KEY(vehicle_id) REFERENCES vehicles(id)
# );
# """)

# cursor.execute("""
#     ALTER TABLE toll_plaza_details
#     ADD COLUMN toll_amount REAL
# """)

# cursor.execute("""
#     DELETE FROM toll_plaza_details
# """)

# cursor.execute("""
#     DELETE FROM toll_plaza_details;

#     DELETE FROM sqlite_sequence
#     WHERE name = 'toll_plaza_details';
# """)

# cursor.execute("""
#     PRAGMA table_info(vehicles)
# """)

# columns = cursor.fetchall()
# print(columns)


# cursor.execute("""
#     ALTER TABLE vehicles
#     ADD COLUMN phone_number TEXT
# """)


# cursor.execute("""
#     UPDATE vehicles
#     SET owner_name = ?
#     WHERE id = ?
# """, ("Kevin Mathew", 8))


# cursor.execute("""
#     ALTER TABLE toll_plaza_details
#     DROP COLUMN telegram_chat_id
# """)
# conn.commit()

# cursor.execute("""
#     ALTER TABLE vehicles
#     ADD COLUMN telegram_chat_id TEXT
# """)


cursor.execute("""
    UPDATE vehicles
    SET balance = ?
    WHERE id = ?
""", (100, 7))


conn.commit()
conn.close()

print("Database created successfully")
