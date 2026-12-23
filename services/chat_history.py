import sqlite3


# -------------------------------
# DATABASE CONNECTION
# -------------------------------

def get_connection():

    connection = sqlite3.connect("chat_history.db")

    return connection


# -------------------------------
# CREATE DATABASE TABLE
# -------------------------------

def create_table():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            thread_id TEXT,
            role TEXT,
            message TEXT,
            title TEXT
        )
    """)

    # Check existing columns
    cursor.execute("PRAGMA table_info(conversations)")

    columns = [column[1] for column in cursor.fetchall()]

    # Add title column if missing
    if "title" not in columns:
        cursor.execute(
            "ALTER TABLE conversations ADD COLUMN title TEXT"
        )

    connection.commit()

    connection.close()

# -------------------------------
# SAVE MESSAGE
# -------------------------------

def save_message(thread_id, role, message):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO conversations (thread_id, role, message)
        VALUES (?, ?, ?)
        """,
        (thread_id, role, message)
    )

    connection.commit()

    connection.close()

def save_chat_title(thread_id, title):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE conversations
        SET title = ?
        WHERE thread_id = ?
        """,
        (title, thread_id)
    )

    connection.commit()

    connection.close()

# -------------------------------
# CLEAR CHAT
# -------------------------------

def clear_chat(thread_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM conversations WHERE thread_id = ?",
        (thread_id,)
    )

    connection.commit()

    connection.close()


# -------------------------------
# GET CHAT HISTORY
# -------------------------------

def get_chat_history(thread_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT role, message
        FROM conversations
        WHERE thread_id = ?
        ORDER BY id
        """,
        (thread_id,)
    )

    messages = cursor.fetchall()

    connection.close()

    return messages


# -------------------------------
# GET ALL CHATS
# -------------------------------

def get_all_chats():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT thread_id, MAX(title)
        FROM conversations
        GROUP BY thread_id
        ORDER BY MAX(id) DESC
        """
    )

    chats = cursor.fetchall()

    connection.close()

    return chats