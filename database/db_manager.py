"""
Database Manager - Updated Schema (No Photo Required)
"""
import sqlite3
import os
import json


class DatabaseManager:
    DB_PATH = os.path.join(os.path.dirname(__file__), "machines.db")

    def __init__(self):
        self._init_database()

    def _get_connection(self):
        conn = sqlite3.connect(self.DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_database(self):
        with self._get_connection() as conn:
            # ── MACHINES ────────────────────────────────────────────────────
            conn.execute("""
                CREATE TABLE IF NOT EXISTS machines (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    machine_id    TEXT    UNIQUE NOT NULL,
                    name          TEXT    NOT NULL,
                    process_name  TEXT    DEFAULT '',
                    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # ── OPERATORS ───────────────────────────────────────────────────
            conn.execute("""
                CREATE TABLE IF NOT EXISTS operators (
                    id           INTEGER PRIMARY KEY AUTOINCREMENT,
                    operator_id  TEXT    UNIQUE NOT NULL,
                    name         TEXT    NOT NULL,
                    photo_path   TEXT,
                    created_at   DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # ── SKILL CATEGORIES ────────────────────────────────────────────
            conn.execute("""
                CREATE TABLE IF NOT EXISTS skill_categories (
                    id       INTEGER PRIMARY KEY AUTOINCREMENT,
                    name     TEXT    UNIQUE NOT NULL
                )
            """)

            # Default skills
            default_skills = ["Process"]
            for skill in default_skills:
                conn.execute("INSERT OR IGNORE INTO skill_categories (name) VALUES (?)", (skill,))

            # ── OPERATOR-SKILL ASSIGNMENTS (new schema) ──────────────────────
            conn.execute("""
                CREATE TABLE IF NOT EXISTS operator_skills_new (
                    id              INTEGER PRIMARY KEY AUTOINCREMENT,
                    operator_id     TEXT    NOT NULL,
                    machine_id      TEXT    NOT NULL,
                    category_name   TEXT    NOT NULL,
                    value           INTEGER DEFAULT 0,
                    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(operator_id, machine_id, category_name)
                )
            """)
            conn.commit()

        # Run migration after initial table creation
        self._migrate_database()

    def _migrate_database(self):
        """Migrate old schema to new schema if needed."""
        import json as _json
        with self._get_connection() as conn:
            # Check if old operator_skills table exists (has 'skills' JSON column)
            cols = {r[1] for r in conn.execute("PRAGMA table_info(operator_skills)").fetchall()}
            new_cols = {r[1] for r in conn.execute("PRAGMA table_info(operator_skills_new)").fetchall()}

            # If old table exists with JSON skills column, migrate it
            if "skills" in cols:
                rows = conn.execute("SELECT operator_id, machine_id, skills FROM operator_skills").fetchall()
                for row in rows:
                    try:
                        skills_dict = _json.loads(row[2]) if row[2] else {}
                        for cat, val in skills_dict.items():
                            conn.execute("""
                                INSERT OR IGNORE INTO operator_skills_new
                                (operator_id, machine_id, category_name, value)
                                VALUES (?, ?, ?, ?)
                            """, (row[0], row[1], cat, int(val)))
                    except Exception:
                        pass
                conn.execute("DROP TABLE IF EXISTS operator_skills")
                conn.commit()

            # Rename new table to canonical name if needed
            tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
            if "operator_skills" not in tables and "operator_skills_new" in tables:
                conn.execute("ALTER TABLE operator_skills_new RENAME TO operator_skills")
                conn.commit()
            elif "operator_skills" in tables and "operator_skills_new" in tables:
                # Both exist — drop the _new one
                conn.execute("DROP TABLE IF EXISTS operator_skills_new")
                conn.commit()

            # Add process_name to machines if missing
            m_cols = {r[1] for r in conn.execute("PRAGMA table_info(machines)").fetchall()}
            if "process_name" not in m_cols:
                conn.execute("ALTER TABLE machines ADD COLUMN process_name TEXT DEFAULT ''")
                conn.commit()

            # Migrate machines: copy old rows into new table (without photo_path)
            m_cols = {r[1] for r in conn.execute("PRAGMA table_info(machines)").fetchall()}
            if "photo_path" in m_cols:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS machines_new (
                        id          INTEGER PRIMARY KEY AUTOINCREMENT,
                        machine_id  TEXT    UNIQUE NOT NULL,
                        name        TEXT    NOT NULL,
                        created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.execute("""
                    INSERT OR IGNORE INTO machines_new (machine_id, name, created_at)
                    SELECT machine_id, name, created_at FROM machines
                """)
                conn.execute("DROP TABLE machines")
                conn.execute("ALTER TABLE machines_new RENAME TO machines")
                conn.commit()


    # ── MACHINE CRUD ────────────────────────────────────────────────────────

    def register_machine(self, machine_id, name, process_name=""):
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "INSERT INTO machines (machine_id, name, process_name) VALUES (?,?,?)",
                    (machine_id, name, process_name)
                )
                conn.commit()
            return True, "Machine/Process registered successfully!"
        except sqlite3.IntegrityError:
            return False, f"ID '{machine_id}' already exists!"
        except Exception as e:
            return False, str(e)

    def update_machine(self, machine_id, name, process_name=""):
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "UPDATE machines SET name=?, process_name=? WHERE machine_id=?",
                    (name, process_name, machine_id)
                )
                conn.commit()
            return True, "Machine/Process updated successfully!"
        except Exception as e:
            return False, str(e)

    def delete_machine(self, machine_id):
        try:
            with self._get_connection() as conn:
                conn.execute("DELETE FROM operator_skills WHERE machine_id=?", (machine_id,))
                conn.execute("DELETE FROM machines WHERE machine_id=?", (machine_id,))
                conn.commit()
            return True, "Machine deleted successfully!"
        except Exception as e:
            return False, str(e)

    def get_machine(self, machine_id):
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM machines WHERE machine_id=?", (machine_id,)
            ).fetchone()
        return dict(row) if row else None

    def get_all_machines(self):
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM machines ORDER BY created_at DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    def get_all_machine_ids(self):
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT machine_id FROM machines ORDER BY machine_id"
            ).fetchall()
        return [r["machine_id"] for r in rows]

    # ── OPERATOR CRUD ───────────────────────────────────────────────────────

    def register_operator(self, operator_id, name, photo_path=""):
        """Operator WITH photo"""
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "INSERT INTO operators (operator_id, name, photo_path) VALUES (?,?,?)",
                    (operator_id, name, photo_path)
                )
                conn.commit()
            return True, "Operator registered successfully!"
        except sqlite3.IntegrityError:
            return False, f"Operator ID '{operator_id}' already exists!"
        except Exception as e:
            return False, str(e)

    def update_operator(self, operator_id, name, photo_path=""):
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "UPDATE operators SET name=?, photo_path=? WHERE operator_id=?",
                    (name, photo_path, operator_id)
                )
                conn.commit()
            return True, "Operator updated successfully!"
        except Exception as e:
            return False, str(e)

    def delete_operator(self, operator_id):
        try:
            with self._get_connection() as conn:
                conn.execute("DELETE FROM operator_skills WHERE operator_id=?", (operator_id,))
                conn.execute("DELETE FROM operators WHERE operator_id=?", (operator_id,))
                conn.commit()
            return True, "Operator deleted successfully!"
        except Exception as e:
            return False, str(e)

    def get_operator(self, operator_id):
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM operators WHERE operator_id=?", (operator_id,)
            ).fetchone()
        return dict(row) if row else None

    def get_all_operators(self):
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM operators ORDER BY created_at DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    def search_operator(self, query):
        """Search operator by ID or name"""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM operators WHERE operator_id LIKE ? OR name LIKE ? ORDER BY operator_id",
                (f"%{query}%", f"%{query}%")
            ).fetchall()
        return [dict(r) for r in rows]

    def operator_exists(self, operator_id):
        with self._get_connection() as conn:
            r = conn.execute(
                "SELECT 1 FROM operators WHERE operator_id=?", (operator_id,)
            ).fetchone()
        return r is not None

    # ── SKILL CATEGORIES ────────────────────────────────────────────────────

    def get_skill_categories(self):
        """Get all skill category names"""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT name FROM skill_categories ORDER BY name"
            ).fetchall()
        return [r["name"] for r in rows]

    def add_skill_category(self, name):
        """Add new skill category"""
        try:
            with self._get_connection() as conn:
                conn.execute(
                    "INSERT INTO skill_categories (name) VALUES (?)", (name,)
                )
                conn.commit()
            return True, f"Skill '{name}' added!"
        except sqlite3.IntegrityError:
            return False, f"Skill '{name}' already exists!"
        except Exception as e:
            return False, str(e)

    def delete_skill_category(self, name):
        """
        Delete a skill category and ALL its assignments.
        Returns (success: bool, message: str)
        """
        try:
            with self._get_connection() as conn:
                # First delete all operator skills with this category
                conn.execute(
                    "DELETE FROM operator_skills WHERE category_name=?", (name,)
                )
                # Then delete the category itself
                conn.execute(
                    "DELETE FROM skill_categories WHERE name=?", (name,)
                )
                conn.commit()
            return True, f"Skill '{name}' and all its assignments removed!"
        except Exception as e:
            return False, str(e)

    # ── OPERATOR-SKILL ASSIGNMENT ───────────────────────────────────────────

    def save_operator_skill(self, operator_id, machine_id, category_name, value):
        """
        Save one skill value for one operator on one machine.
        Creates or updates automatically.
        """
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    INSERT INTO operator_skills 
                    (operator_id, machine_id, category_name, value, updated_at)
                    VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(operator_id, machine_id, category_name)
                    DO UPDATE SET value=excluded.value,
                                  updated_at=CURRENT_TIMESTAMP
                """, (operator_id, machine_id, category_name, value))
                conn.commit()
            return True, f"Skill '{category_name}' saved successfully!"
        except Exception as e:
            return False, str(e)

    def save_operator_skills_batch(self, operator_id, machine_id, skills_dict):
        """
        Save MULTIPLE skills at once.
        skills_dict = {category_name: value, ...}
        """
        try:
            with self._get_connection() as conn:
                for category_name, value in skills_dict.items():
                    conn.execute("""
                        INSERT INTO operator_skills 
                        (operator_id, machine_id, category_name, value, updated_at)
                        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                        ON CONFLICT(operator_id, machine_id, category_name)
                        DO UPDATE SET value=excluded.value,
                                      updated_at=CURRENT_TIMESTAMP
                    """, (operator_id, machine_id, category_name, value))
                conn.commit()
            return True, f"{len(skills_dict)} skills saved successfully!"
        except Exception as e:
            return False, str(e)

    def get_operator_skill(self, operator_id, machine_id, category_name):
        """Get single skill value for operator on machine"""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT value FROM operator_skills "
                "WHERE operator_id=? AND machine_id=? AND category_name=?",
                (operator_id, machine_id, category_name)
            ).fetchone()
        return row["value"] if row else None

    def get_operator_skills_by_machine(self, operator_id, machine_id):
        """
        Get ALL skills for one operator on one machine.
        Returns dict {category_name: value, ...}
        """
        with self._get_connection() as conn:
            rows = conn.execute("""
                SELECT os.category_name, os.value
                FROM operator_skills os
                WHERE os.operator_id=? AND os.machine_id=?
                ORDER BY os.category_name
            """, (operator_id, machine_id)).fetchall()
        return {r["category_name"]: r["value"] for r in rows}

    def delete_operator_skill(self, operator_id, machine_id, category_name):
        """
        Delete ONE specific skill assignment.
        Returns (success: bool, message: str)
        """
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    DELETE FROM operator_skills
                    WHERE operator_id=? AND machine_id=? AND category_name=?
                """, (operator_id, machine_id, category_name))
                conn.commit()
            return True, f"Skill '{category_name}' removed from assignment!"
        except Exception as e:
            return False, str(e)

    def delete_operator_all_skills(self, operator_id, machine_id):
        """
        Delete ALL skill assignments for one operator on one machine.
        Returns (success: bool, message: str)
        """
        try:
            with self._get_connection() as conn:
                conn.execute("""
                    DELETE FROM operator_skills
                    WHERE operator_id=? AND machine_id=?
                """, (operator_id, machine_id))
                conn.commit()
            return True, "All skills removed from assignment!"
        except Exception as e:
            return False, str(e)

    def get_machine_all_operators(self, machine_id):
        """Get all operators assigned to a machine"""
        with self._get_connection() as conn:
            rows = conn.execute("""
                SELECT DISTINCT o.operator_id, o.name AS operator_name
                FROM operators o
                JOIN operator_skills os ON os.operator_id = o.operator_id
                WHERE os.machine_id = ?
                ORDER BY o.name
            """, (machine_id,)).fetchall()
        return [dict(r) for r in rows]

    def get_operator_all_machines(self, operator_id):
        """Get all machines assigned to an operator with their skills"""
        with self._get_connection() as conn:
            rows = conn.execute("""
                SELECT m.machine_id, m.name AS machine_name, m.process_name,
                       GROUP_CONCAT(os.category_name || ':' || os.value, ', ') AS skills
                FROM operator_skills os
                JOIN machines m ON m.machine_id = os.machine_id
                WHERE os.operator_id = ?
                GROUP BY m.machine_id, m.name, m.process_name
                ORDER BY os.updated_at DESC
            """, (operator_id,)).fetchall()
        return [dict(r) for r in rows]