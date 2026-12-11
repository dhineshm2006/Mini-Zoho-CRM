from flask import Flask, request, redirect
import sqlite3

app = Flask(__name__)

def connect_db():
    return sqlite3.connect("crm.db")


@app.route("/")
def home():
    con = connect_db()

    customers = con.execute(
        "SELECT * FROM customers"
    ).fetchall()

    total = con.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
    con.close()

    html = """
    <link rel="stylesheet" href="/static/style.css">
        <h2>Total Customers: {{ customers|length }}</h2>
        <h2>Add New Customer</h2>
        <h1>Mini Zoho CRM</h1>
<div class="dashboard">
    <h2>CRM Dashboard</h2>
    <div class="dashboard-card">
        <h3>Total Customers</h3>
        <p>Total Customers: {{ total }}</p>
    </div>
</div>
<div class="dashboard-card">
    <h3>Customer Management</h3>
    <p>Manage your customers easily</p>
</div>

<div class="dashboard-card">
    <h3>Search Customers</h3>
    <p>Find customer details quickly</p>
</div>
    <h2>Add New Customer</h2>

    <form action="/add" method="POST">
        <input name="name" placeholder="Customer Name" required>
        <input name="email" placeholder="Email">
        <input name="phone" placeholder="Phone">
        <button type="submit">Add Customer</button>
    </form>

    <h2>Customer List</h2>
<form action="/search" method="GET">
    <input name="name" placeholder="Search customer">
    <button type="submit">Search</button>
</form>
        """

    for c in customers:
        html += f"""
        <p>
            {c[1]} | {c[2]} | {c[3]}
            <a href="/delete/{c[0]}">Delete</a>
        <a href="/edit/{c[0]}">Edit</a>
        </p>
        """

    return html.replace("{{ total }}", str(total))


@app.route("/add", methods=["POST"])
def add_customer():
    con = connect_db()

    con.execute(
        "INSERT INTO customers (name, email, phone) VALUES (?, ?, ?)",
        (
            request.form["name"],
            request.form["email"],
            request.form["phone"]
        )
    )

    con.commit()
    con.close()

    return redirect("/")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_customer(id):
    con = connect_db()

    if request.method == "POST":
        con.execute(
            "UPDATE customers SET name=?, email=?, phone=? WHERE id=?",
            (request.form["name"], request.form["email"],
             request.form["phone"], id)
        )
        con.commit()
        con.close()
        return redirect("/")

    customer = con.execute(
        "SELECT * FROM customers WHERE id=?", (id,)
    ).fetchone()
    con.close()

    return f"""
    <h2>Edit Customer</h2>
    <form method="POST">
        <input name="name" value="{customer[1]}" required>
        <input name="email" value="{customer[2]}">
        <input name="phone" value="{customer[3]}">
        <button type="submit">Update</button>
    </form>
    """
@app.route("/delete/<int:id>")
def delete_customer(id):
    con = connect_db()

    con.execute(
        "DELETE FROM customers WHERE id = ?",
        (id,)
    )

    con.commit()
    con.close()

    return redirect("/")


@app.route("/count")
def count():
    con = connect_db()
    total = con.execute(
        "SELECT COUNT(*) FROM customers"
    ).fetchone()[0]
    con.close()
    return f"Total Customers: {total}"
@app.route("/search")
def search_customer():
    name = request.args.get("name", "")
    con = connect_db()
    customers = con.execute(
        "SELECT * FROM customers WHERE name LIKE ?",
        ("%" + name + "%",)
    ).fetchall()
    con.close()

    return "<h2>Search Results</h2>" + "".join(
        f"<p>{c[1]} | {c[2]} | {c[3]}</p>"
        for c in customers
    )
if __name__ == "__main__":
    con = connect_db()

    con.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT
        )
    """)

    con.commit()
    con.close()

    app.run(host="0.0.0.0", port=5000, debug=True)@app.route("/count")
def count():
    con = connect_db() 
    total = con.execute(
        "SELECT COUNT(*) FROM customers"
    ).fetchone()[0]
    con.close()
    return f"Total Customers: {total}"