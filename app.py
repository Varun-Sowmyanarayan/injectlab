import sqlite3
# Loads Python's built-in tool for using a small database stored in one file.

from flask import Flask, request, jsonify
# Loads 3 things from Flask: Flask builds the website, request reads what the user typed, jsonify sends tidy answers back.

app = Flask(__name__)
# Creates our website and calls it "app".

DB = "users.db"
# Saves the database file name in a variable so we don't retype it.


def setup_db():
    # Starts a small reusable block of code called setup_db.

    con = sqlite3.connect(DB)
    # Opens a connection to the database file (creates the file if it doesn't exist).

    con.execute("DROP TABLE IF EXISTS users")
    # Deletes the old "users" table if there is one, so we always start fresh.

    con.execute("CREATE TABLE users (username TEXT, password TEXT, role TEXT)")
    # Makes a new table (like a spreadsheet) with 3 columns: username, password, role.

    con.execute("INSERT INTO users VALUES ('alice', 'alicepass123', 'user')")
    # Adds one row: a fake normal user called alice.

    con.execute("INSERT INTO users VALUES ('admin', 'S3cretAdminPw', 'admin')")
    # Adds a second row: a fake admin user.

    con.commit()
    # Saves those changes into the database file.

    con.close()
    # Closes the connection, like closing a door behind you.


@app.route("/login_vulnerable", methods=["POST"])
# Says: when someone sends a login to the address /login_vulnerable, run the function below.
def login_vulnerable():
    # Starts the function that handles the vulnerable login.

    username = request.form.get("username", "")
    # Reads the username that was sent (empty text if none was sent).

    password = request.form.get("password", "")
    # Reads the password that was sent (empty text if none was sent).

    query = f"SELECT username, role FROM users WHERE username = '{username}' AND password = '{password}'"
    # Builds the whole SQL sentence on one line. The typed text is pasted straight in. This is the deliberate mistake.

    con = sqlite3.connect(DB)
    # Opens the database.

    try:
        # Tries the next line, and if something breaks it jumps to "except" below.

        row = con.execute(query).fetchone()
        # Runs the SQL sentence and grabs the first matching row (or nothing).

    except sqlite3.Error as e:
        # Runs only if the SQL was broken, for example because of weird typed text.

        con.close()
        # Closes the database before leaving.

        return jsonify(success=False, query=query, error=str(e))
        # Sends back "failed", the SQL that was used, and the error message.

    con.close()
    # Closes the database.

    if row:
        # If a matching user was found...

        return jsonify(success=True, user=row[0], role=row[1], query=query)
        # ...reply "login worked" with the user's name, their role, and the SQL used.

    return jsonify(success=False, query=query)
    # Otherwise reply "login failed" with the SQL used.


@app.route("/login_safe", methods=["POST"])
# Says: when someone sends a login to the address /login_safe, run the function below.
def login_safe():
    # Starts the function that handles the safe login.

    username = request.form.get("username", "")
    # Reads the username that was sent.

    password = request.form.get("password", "")
    # Reads the password that was sent.

    query = "SELECT username, role FROM users WHERE username = ? AND password = ?"
    # Builds the SQL sentence with ? holes instead of pasting the typed text in.

    con = sqlite3.connect(DB)
    # Opens the database.

    row = con.execute(query, (username, password)).fetchone()
    # Runs the sentence and hands the typed text over separately to fill the ? holes. It stays plain data, never instructions.

    con.close()
    # Closes the database.

    if row:
        # If a matching user was found...

        return jsonify(success=True, user=row[0], role=row[1], query=query)
        # ...reply "login worked" with the user's name, role, and the SQL used.

    return jsonify(success=False, query=query)
    # Otherwise reply "login failed".


if __name__ == "__main__":
    # Means: only do the lines below if this file is run directly.

    setup_db()
    # Builds the fresh fake database.

    app.run(host="127.0.0.1", port=5003)
    # Starts the website on 127.0.0.1 (only your own computer can reach it) at port 5003.