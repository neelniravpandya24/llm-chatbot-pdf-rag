
import sqlite3

DB_NAME = "chat_history.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_tables():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (conversation_id)
                REFERENCES conversations(id)
        )
    """)

    connection.commit()
    connection.close()


def create_conversation(title="New Chat"):
    connection = get_connection()

    cursor = connection.execute(
        "INSERT INTO conversations (title) VALUES (?)",
        (title,)
    )

    conversation_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return conversation_id


def get_conversations():
    connection = get_connection()

    rows = connection.execute(
        """
        SELECT id, title, created_at
        FROM conversations
        ORDER BY id DESC
        """
    ).fetchall()

    connection.close()

    return rows


def save_message(conversation_id, role, content):
    connection = get_connection()

    connection.execute(
        """
        INSERT INTO messages (conversation_id, role, content)
        VALUES (?, ?, ?)
        """,
        (conversation_id, role, content)
    )

    connection.commit()
    connection.close()


def get_messages(conversation_id):
    connection = get_connection()

    rows = connection.execute(
        """
        SELECT role, content, created_at
        FROM messages
        WHERE conversation_id = ?
        ORDER BY id ASC
        """,
        (conversation_id,)
    ).fetchall()

    connection.close()

    return rows


def update_title(conversation_id, title):
    connection = get_connection()

    connection.execute(
        "UPDATE conversations SET title = ? WHERE id = ?",
        (title, conversation_id)
    )

    connection.commit()
    connection.close()

def delete_conversation(conversation_id):
    connection = get_connection()

    connection.execute(
        "DELETE FROM messages WHERE conversation_id = ?",
        (conversation_id,)
    )

    connection.execute(
        "DELETE FROM conversations WHERE id = ?",
        (conversation_id,)
    )

    connection.commit()
    connection.close()

def delete_all_conversations():
    connection = get_connection()

    connection.execute("DELETE FROM messages")
    connection.execute("DELETE FROM conversations")

    connection.commit()
    connection.close()

def clear_messages(conversation_id):
    connection = get_connection()

    connection.execute(
        "DELETE FROM messages WHERE conversation_id = ?",
        (conversation_id,)
    )

    connection.commit()
    connection.close()