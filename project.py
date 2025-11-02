import sqlite3
from pathlib import Path

DB_PATH = Path(r"E:\program files\hm\my_database.db")
UID = 1

INPUT_MESSAGE = """
What Do You Want To Do ?
"s" => Show All Skills
"a" => Add New Skill
"d" => Delete A Skill
"u" => Update Skill Progress
"q" => Quit The App
Choose Option: 
"""

def init_db(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            progress INTEGER,
            user_id INTEGER
        )
        """
    )
    conn.commit()

def show_skills(conn, uid):
    cr = conn.cursor()
    cr.execute("SELECT name, progress FROM skills WHERE user_id = ?", (uid,))
    results = cr.fetchall()
    print(f"\nYou have {len(results)} skill(s):")
    if results:
        print("Name\t\tProgress")
        print("-" * 30)
        for name, prog in results:
            print(f"{name}\t\t{prog}%")
    else:
        print("No skills found.")
    print()

def add_skill(conn, uid):
    cr = conn.cursor()
    sk = input("Write skill name: ").strip().capitalize()
    if not sk:
        print("Skill name can't be empty.")
        return
    cr.execute("SELECT id, progress FROM skills WHERE name = ? AND user_id = ?", (sk, uid))
    row = cr.fetchone()
    if row is None:
        prog = input("Write skill progress (0-100): ").strip()
        try:
            prog_int = int(prog)
            if not (0 <= prog_int <= 100):
                raise ValueError
        except ValueError:
            print("Invalid progress value.")
            return
        cr.execute("INSERT INTO skills(name, progress, user_id) VALUES(?, ?, ?)", (sk, prog_int, uid))
        conn.commit()
        print(f"Skill '{sk}' added with progress {prog_int}%.")
    else:
        existing_id, existing_prog = row
        print(f"Skill '{sk}' already exists with progress {existing_prog}%.")
        choice = input("Do you want to update it instead? (y/n): ").strip().lower()
        if choice in ("y", "yes"):
            update_skill(conn, uid, skill_name=sk)
        else:
            print("No changes made.")

def delete_skill(conn, uid):
    cr = conn.cursor()
    sk = input("Write skill name to delete: ").strip().capitalize()
    if not sk:
        print("Skill name can't be empty.")
        return
    cr.execute("SELECT id FROM skills WHERE name = ? AND user_id = ?", (sk, uid))
    row = cr.fetchone()
    if row is None:
        print(f"No skill named '{sk}' found for user {uid}.")
        return
    confirm = input(f"Are you sure you want to delete '{sk}'? (y/n): ").strip().lower()
    if confirm in ("y", "yes"):
        cr.execute("DELETE FROM skills WHERE name = ? AND user_id = ?", (sk, uid))
        conn.commit()
        print(f"Skill '{sk}' deleted.")
    else:
        print("Delete cancelled.")

def update_skill(conn, uid, skill_name=None):
    cr = conn.cursor()
    if skill_name is None:
        sk = input("Write skill name to update: ").strip().capitalize()
    else:
        sk = skill_name
    if not sk:
        print("Skill name can't be empty.")
        return
    cr.execute("SELECT id, progress FROM skills WHERE name = ? AND user_id = ?", (sk, uid))
    row = cr.fetchone()
    if row is None:
        print(f"No skill named '{sk}' found for user {uid}.")
        return
    print(f"Current progress for '{sk}' is {row[1]}%.")
    prog = input("Write the new skill progress (0-100): ").strip()
    try:
        prog_int = int(prog)
        if not (0 <= prog_int <= 100):
            raise ValueError
    except ValueError:
        print("Invalid progress value.")
        return
    cr.execute("UPDATE skills SET progress = ? WHERE name = ? AND user_id = ?", (prog_int, sk, uid))
    conn.commit()
    print(f"Skill '{sk}' updated to {prog_int}%.")

def main():
    conn = sqlite3.connect(str(DB_PATH))
    try:
        init_db(conn)
        while True:
            user_input = input(INPUT_MESSAGE).strip().lower()
            if user_input == "s":
                show_skills(conn, UID)
            elif user_input == "a":
                add_skill(conn, UID)
            elif user_input == "d":
                delete_skill(conn, UID)
            elif user_input == "u":
                update_skill(conn, UID)
            elif user_input == "q":
                print("App is closing. Goodbye!")
                break
            else:
                print(f"Sorry, command '{user_input}' not found.\n")
    except KeyboardInterrupt:
        print("\nInterrupted by user. Exiting.")
    finally:
        conn.close()
        print("Connection to database is closed.")

if __name__ == "__main__":
    main()
