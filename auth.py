
import sqlite3
import hashlib
import customtkinter as ctk
from tkinter import messagebox
import re


# ==============================
# DATABASE CREATION Change by shreya
# ==============================


def create_database():

    conn = sqlite3.connect("news_insight.db")
    cursor = conn.cursor()

    # USERS TABLE

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # MY NEWS TOPICS TABLE

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS my_news_topics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            topic TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE(user_id, topic)
        )
    """)

    # BOOKMARKS TABLE

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookmarks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            link TEXT NOT NULL,
            description TEXT,
            source TEXT,
            published_time TEXT,
            category TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE(user_id, link)
        )
    """)

    conn.commit()
    conn.close()

#save_bookmark()

create_database()
def save_bookmark(user_id, article):

    conn = sqlite3.connect("news_insight.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO bookmarks
        (user_id, title, link, description, source, published_time, category)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        article.get("title", "No title"),
        article.get("link", ""),
        article.get("description", ""),
        article.get("source", "Google News"),
        article.get("time", "Date unavailable"),
        article.get("category", "World")
    ))

    conn.commit()
    conn.close()


    #get_user_bookmarks()

def get_user_bookmarks(user_id):

    conn = sqlite3.connect("news_insight.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT title, link, description, source, published_time, category
        FROM bookmarks
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,))

    rows = cursor.fetchall()
    conn.close()

    bookmarks = []

    for row in rows:
        article = {
            "title": row[0],
            "link": row[1],
            "description": row[2],
            "source": row[3],
            "time": row[4],
            "category": row[5]
        }

        bookmarks.append(article)

    return bookmarks

      #remove_bookmark()
def remove_bookmark(user_id, article):

    conn = sqlite3.connect("news_insight.db")
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM bookmarks
        WHERE user_id = ? AND link = ?
    """, (user_id, article.get("link", "")))

    conn.commit()
    conn.close()



# SAVE A USER'S NEWS TOPIC

def save_user_topic(user_id, topic):

    conn = sqlite3.connect("news_insight.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id FROM my_news_topics
        WHERE user_id = ? AND topic = ? COLLATE NOCASE
        """,
        (user_id, topic)
    )

    existing_topic = cursor.fetchone()

    if existing_topic:
        conn.close()
        return False

    cursor.execute(
        """
        INSERT INTO my_news_topics (user_id, topic)
        VALUES (?, ?)
        """,
        (user_id, topic)
    )

    conn.commit()
    conn.close()
    
    return True


# GET A USER'S SAVED TOPICS

def get_user_topics(user_id):

    conn = sqlite3.connect("news_insight.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT topic FROM my_news_topics
        WHERE user_id = ?
        ORDER BY id
        """,
        (user_id,)
    )

    topics = cursor.fetchall()

    conn.close()

    return [topic[0] for topic in topics]



# ==============================
# USER REGISTRATION
# ==============================

def register_user(name, email, password):

    conn = sqlite3.connect("news_insight.db")
    cursor = conn.cursor()

    hashed_password = hashlib.sha256(
        password.encode()
    ).hexdigest()

    try:

        cursor.execute(
            """
            INSERT INTO users (name, email, password)
            VALUES (?, ?, ?)
            """,
            (name, email, hashed_password)
        )

        conn.commit()

        return True, "Registration successful!"

    except sqlite3.IntegrityError:

        return False, "Email already registered!"

    finally:

        conn.close()


# ==============================
# USER LOGIN
# ==============================


def login_user(email, password):

    conn = sqlite3.connect("news_insight.db")
    cursor = conn.cursor()

    hashed_password = hashlib.sha256(
        password.encode()
    ).hexdigest()

    cursor.execute(
        """
        SELECT id, name FROM users
        WHERE email = ? AND password = ?
        """,
        (email, hashed_password)
    )

    user = cursor.fetchone()

    conn.close()

    if user:
        return True, user

    return False, "Invalid email or password!"


# ==============================
# REGISTRATION PAGE
# ==============================

def show_register(on_success=None):

    register_window = ctk.CTkToplevel()

    register_window.title("NEWS INSIGHT - Registration")
    register_window.geometry("500x550")
    register_window.resizable(False, False)

    ctk.CTkLabel(
        register_window,
        text="NEWS INSIGHT",
        font=("Arial", 28, "bold")
    ).pack(pady=(30, 10))

    ctk.CTkLabel(
        register_window,
        text="Create Your Account",
        font=("Arial", 20)
    ).pack(pady=10)

    name_entry = ctk.CTkEntry(
        register_window,
        placeholder_text="Enter your name",
        width=300,
        height=40
    )
    name_entry.pack(pady=10)

    email_entry = ctk.CTkEntry(
        register_window,
        placeholder_text="Enter your email address",
        width=300,
        height=40
    )
    email_entry.pack(pady=10)

    password_entry = ctk.CTkEntry(
        register_window,
        placeholder_text="Create password",
        show="*",
        width=300,
        height=40
    )
    password_entry.pack(pady=10)

    def register():

        name = name_entry.get().strip()
        email = email_entry.get().strip()
        password = password_entry.get()

        if not name or not email or not password:

            messagebox.showerror(
                "Error",
                "Please fill all fields."
            )
            return

        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):

            messagebox.showerror(
                "Error",
                "Please enter a valid email address."
            )
            return

        if len(password) < 8:

            messagebox.showerror(
                "Error",
                "Password must contain at least 8 characters."
            )
            return

        success, message = register_user(
            name,
            email,
            password
        )

        if success:

            messagebox.showinfo(
                "Success",
                message
            )

            register_window.destroy()

            show_login(on_success)

        else:

            messagebox.showerror(
                "Registration Error",
                message
            )

    ctk.CTkButton(
        register_window,
        text="Register",
        width=300,
        height=40,
        command=register
    ).pack(pady=15)

    ctk.CTkButton(
        register_window,
        text="Already have an account? Login here",
        width=300,
        height=35,
        fg_color="transparent",
        border_width=1,
        command=lambda: [
            register_window.destroy(),
            show_login(on_success)
        ]
    ).pack(pady=5)


# ==============================
# LOGIN PAGE
# ==============================

def show_login(on_success=None):

    login_window = ctk.CTkToplevel()

    login_window.title("NEWS INSIGHT - Login")
    login_window.geometry("500x500")
    login_window.resizable(False, False)

    ctk.CTkLabel(
        login_window,
        text="NEWS INSIGHT",
        font=("Arial", 28, "bold")
    ).pack(pady=(40, 10))

    ctk.CTkLabel(
        login_window,
        text="Welcome Back!",
        font=("Arial", 20)
    ).pack(pady=10)

    email_entry = ctk.CTkEntry(
        login_window,
        placeholder_text="Enter your email address",
        width=300,
        height=40
    )
    email_entry.pack(pady=12)

    password_entry = ctk.CTkEntry(
        login_window,
        placeholder_text="Enter your password",
        show="*",
        width=300,
        height=40
    )
    password_entry.pack(pady=12)

    def login():

        email = email_entry.get().strip()
        password = password_entry.get()

        if not email or not password:

            messagebox.showerror(
                "Error",
                "Please enter email and password."
            )
            return

        success, result = login_user(
            email,
            password
        )

       
        if success:

            user_id = result[0]
            user_name = result[1]

            messagebox.showinfo(
                "Welcome",
                f"Welcome back, {user_name}!"
            )

            login_window.destroy()

            if on_success:
                on_success((user_id, user_name))

    

        else:

            messagebox.showerror(
                "Login Error",
                result
            )

    ctk.CTkButton(
        login_window,
        text="Login",
        width=300,
        height=40,
        command=login
    ).pack(pady=25)

    ctk.CTkButton(
        login_window,
        text="Register here",
        width=300,
        height=35,
        fg_color="transparent",
        border_width=1,
        command=lambda: [
            login_window.destroy(),
            show_register(on_success)
        ]
    ).pack(pady=5)


# ==============================
# TEST ENTRY POINT
# ==============================

if __name__ == "__main__":

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = ctk.CTk()
    app.withdraw()

    show_login()

    app.mainloop()
