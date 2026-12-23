
import os
import time
import mysql.connector

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

app = Flask(__name__)

app.secret_key = os.getenv("FLASK_SECRET_KEY", "development-key")

# Database configuration
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "user": os.getenv("DB_USER", "appuser"),
    "password": os.getenv("DB_PASSWORD", "apppassword"),
    "database": os.getenv("DB_NAME", "contact_db"),
    "port": int(os.getenv("DB_PORT", "3306"))
}


# Database connection
def get_connection():

    for attempt in range(15):

        try:
            connection = mysql.connector.connect(**DB_CONFIG)
            return connection

        except mysql.connector.Error as error:
            print(f"Waiting for MySQL: {error}")
            time.sleep(2)

    raise RuntimeError("Could not connect to MySQL")


# Initialize database
def initialize_database():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(150) NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()

    cursor.close()
    connection.close()


# Homepage: Display and search contacts
@app.route("/")
def home():

    search = request.args.get("search", "").strip()

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    if search:

        query = """
            SELECT * FROM contacts
            WHERE name LIKE %s OR email LIKE %s
            ORDER BY id DESC
        """

        keyword = f"%{search}%"

        cursor.execute(query, (keyword, keyword))

    else:

        cursor.execute(
            "SELECT * FROM contacts ORDER BY id DESC"
        )

    contacts = cursor.fetchall()

    # Dashboard statistics
    cursor.execute("SELECT COUNT(*) AS total FROM contacts")

    total_contacts = cursor.fetchone()["total"]

    cursor.close()
    connection.close()

    return render_template(
        "index.html",
        contacts=contacts,
        total_contacts=total_contacts,
        search=search
    )


# Add contact
@app.route("/add", methods=["POST"])
def add_contact():

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    message = request.form.get("message", "").strip()

    if not name or not email or not message:

        flash("Please complete all fields.")
        return redirect(url_for("home"))

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO contacts (name, email, message)
        VALUES (%s, %s, %s)
        """,
        (name, email, message)
    )

    connection.commit()

    cursor.close()
    connection.close()

    flash("Contact added successfully!")

    return redirect(url_for("home"))


# Edit contact: Display edit form
@app.route("/edit/<int:contact_id>", methods=["GET"])
def edit_contact(contact_id):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM contacts WHERE id = %s",
        (contact_id,)
    )

    contact = cursor.fetchone()

    cursor.close()
    connection.close()

    if contact is None:
        flash("Contact not found.")
        return redirect(url_for("home"))

    return render_template(
        "edit.html",
        contact=contact
    )


# Edit contact: Update database
@app.route("/update/<int:contact_id>", methods=["POST"])
def update_contact(contact_id):

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    message = request.form.get("message", "").strip()

    if not name or not email or not message:

        flash("Please complete all fields.")

        return redirect(
            url_for("edit_contact", contact_id=contact_id)
        )

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        UPDATE contacts
        SET name = %s, email = %s, message = %s
        WHERE id = %s
        """,
        (name, email, message, contact_id)
    )

    connection.commit()

    updated = cursor.rowcount

    cursor.close()
    connection.close()

    if updated:
        flash("Contact updated successfully!")
    else:
        flash("No contact was updated.")

    return redirect(url_for("home"))


# Delete contact
@app.route("/delete/<int:contact_id>", methods=["POST"])
def delete_contact(contact_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM contacts WHERE id = %s",
        (contact_id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    flash("Contact deleted successfully!")

    return redirect(url_for("home"))


# Health check
@app.route("/health")
def health():

    try:
        connection = get_connection()
        connection.close()

        return {
            "status": "healthy",
            "database": "connected"
        }, 200

    except Exception:

        return {
            "status": "unhealthy"
        }, 503


if __name__ == "__main__":

    initialize_database()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
