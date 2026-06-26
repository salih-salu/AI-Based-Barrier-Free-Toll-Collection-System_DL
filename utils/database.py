import sqlite3
import datetime



def get_vehicle_details(plate_number):

    conn = sqlite3.connect("toll.db")

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id,
        plate_number,
        owner_name,
        fastag_account,
        balance,
        telegram_chat_id
        FROM vehicles
        WHERE plate_number = ?
        """,
        (plate_number,)
    )

    result = cursor.fetchone()

    conn.close()

    return result

def deduct_toll(plate_number, toll_amount):

    conn = sqlite3.connect("toll.db")

    cursor = conn.cursor()

    cursor.execute(
        """
        UPDATE vehicles
        SET balance = balance - ?
        WHERE plate_number = ?
        """,
        (toll_amount, plate_number)
    )
    

    conn.commit()

    conn.close()
    
    



def save_toll_entry(vehicle_id, toll_amount, t_status):
    # print(t_status)
    conn = sqlite3.connect("toll.db")

    cursor = conn.cursor()

    current_time = datetime.datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute(
        """
        INSERT INTO toll_plaza_details
        (
            vehicle_id,
            time_at,
            toll_amount,
            toll_status
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            vehicle_id,
            current_time,
            toll_amount,
            t_status
        )
    )

    conn.commit()

    conn.close()
    
    
def get_toll_history():

    conn = sqlite3.connect("toll.db")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            t.table_id,
            v.plate_number,
            v.owner_name,
            t.time_at,
            v.fastag_account,
            t.toll_amount,
            t.toll_status 
        FROM toll_plaza_details t
        JOIN vehicles v
        ON t.vehicle_id = v.id
        ORDER BY t.table_id DESC
    """)

    data = cursor.fetchall()

    conn.close()

    return data


def get_total_collection():

    conn = sqlite3.connect("toll.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT SUM(toll_amount)
        FROM toll_plaza_details
    """)

    total = cursor.fetchone()[0]

    conn.close()

    return total if total else 0
