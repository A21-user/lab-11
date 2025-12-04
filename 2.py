import psycopg2
import csv
import re

# Connect to the database
conn = psycopg2.connect(dbname="lab10", user="arina", host="localhost", port=5432)
cur = conn.cursor()

# Create table if not exists
cur.execute("""
CREATE TABLE IF NOT EXISTS phonebook (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50),
    phone VARCHAR(20) NOT NULL UNIQUE
);
""")
conn.commit()

# Function to search by pattern
def search_pattern():
    pat = input("Enter pattern: ")
    pattern = "%" + pat + "%"
    cur.execute("""
        SELECT * FROM phonebook
        WHERE first_name ILIKE %s 
           OR last_name ILIKE %s
           OR phone LIKE %s
    """, (pattern, pattern, pattern))
    for row in cur.fetchall():
        print(row)

# Function to add or update user
def add_or_update():
    fn = input("First name: ")
    ln = input("Last name: ")
    ph = input("Phone: ")

    # Update existing user if phone number exists
    cur.execute("UPDATE phonebook SET phone=%s, last_name=%s WHERE first_name=%s", (ph, ln, fn))

    if cur.rowcount == 0:  # No matching user found, so add new user
        cur.execute(
            "INSERT INTO phonebook (first_name, last_name, phone) VALUES (%s,%s,%s)",
            (fn, ln, ph)
        )
        print(f"New user {fn} {ln} added.")
    else:
        print(f"User {fn} updated.")

    conn.commit()

# Function to add multiple users with validation
def add_many():
    bad_numbers = []
    print("Enter many contacts. Write 'stop' to finish.")

    while True:
        fn = input("First name: ")
        if fn == "stop":
            break

        ln = input("Last name: ")
        ph = input("Phone: ")

        # Validate phone number format
        if not re.fullmatch(r"\d{10,12}", ph):
            bad_numbers.append((fn, ln, ph))
            continue

        cur.execute("UPDATE phonebook SET phone=%s, last_name=%s WHERE first_name=%s", (ph, ln, fn))

        if cur.rowcount == 0:
            cur.execute(
                "INSERT INTO phonebook (first_name, last_name, phone) VALUES (%s,%s,%s)",
                (fn, ln, ph)
            )

        conn.commit()

    print("Incorrect phone numbers:")
    for b in bad_numbers:
        print(b)

# Pagination for showing records in chunks
def pagination():
    limit = int(input("Limit: "))
    offset = int(input("Offset: "))

    cur.execute("SELECT * FROM phonebook ORDER BY id LIMIT %s OFFSET %s", (limit, offset))

    for row in cur.fetchall():
        print(row)

# Function to delete a user by name or phone
def delete_user():
    k = input("Enter name or phone to remove: ")
    cur.execute("DELETE FROM phonebook WHERE first_name=%s OR phone=%s", (k, k))
    conn.commit()
    if cur.rowcount > 0:
        print("User removed.")
    else:
        print("No user found with that name or phone.")

# Main menu for interaction
while True:
    print("\nPhoneBook Menu")
    print("1. Search by pattern")
    print("2. Add or update user")
    print("3. Add MANY users (with validation)")
    print("4. Show paginated")
    print("5. Delete")
    print("0. Exit")

    choice = input("Choose: ")

    if choice == "1":
        search_pattern()
    elif choice == "2":
        add_or_update()
    elif choice == "3":
        add_many()
    elif choice == "4":
        pagination()
    elif choice == "5":
        delete_user()
    elif choice == "0":
        break
    else:
        print("Invalid choice.")

# Close the cursor and connection
cur.close()
conn.close()
print("Goodbye!")
