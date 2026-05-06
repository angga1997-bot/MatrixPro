import sqlite3

def clear_machines():
    conn = sqlite3.connect('database/machines.db')
    try:
        conn.execute('DELETE FROM operator_skills')
        conn.execute('DELETE FROM machines')
        conn.commit()
        print("Successfully deleted all machine data.")
    finally:
        conn.close()

if __name__ == "__main__":
    clear_machines()
