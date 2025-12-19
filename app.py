from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Database connection
def connect_db():
    return sqlite3.connect("database.db")

# Login Page
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        # Check username & password
        if username == "GOAT" and password == "nothing@24":
            return redirect("/employee")
        else:
            return render_template("login.html", error="Invalid username or password")

    return render_template("login.html")


# ✅ EMPLOYEE PAGE (ADD + SHOW EMPLOYEES)
@app.route("/employee", methods=["GET", "POST"])
def employee():
    con = connect_db()
    cur = con.cursor()

    # ✅ ADD EMPLOYEE
    if request.method == "POST":
        name = request.form["name"]
        role = request.form["role"]
        tier = request.form["tier"]

        cur.execute(
            "INSERT INTO employee (name, role, tier) VALUES (?, ?, ?)",
            (name, role, tier)
        )
        con.commit()
        return redirect("/salary-tier")
    # ✅ SHOW EMPLOYEES
    cur.execute("SELECT * FROM employee")
    data = cur.fetchall()
    con.close()

    return render_template("employee.html", employees=data)

# Salary Tier Page
@app.route("/salary-tier", methods=["GET", "POST"])
def salary_tier():
    if request.method == "POST":
        tier = request.form["tier"]
        basic = request.form["basic"]
        hra = request.form["hra"]
        allowances = request.form["allowances"]

        con = connect_db()
        cur = con.cursor()

        # Check whether this tier already exists
        cur.execute("SELECT * FROM salary_tier WHERE tier = ?", (tier,))
        existing = cur.fetchone()

        if existing:
            # If tier exists → UPDATE only that tier
            cur.execute("""
                UPDATE salary_tier 
                SET basic=?, hra=?, allowances=?
                WHERE tier=?
            """, (basic, hra, allowances, tier))
        else:
            # If new tier → INSERT
            cur.execute("""
                INSERT INTO salary_tier (tier, basic, hra, allowances)
                VALUES (?, ?, ?, ?)
            """, (tier, basic, hra, allowances))

        con.commit()
        con.close()

        return redirect("/salary-summary")

    return render_template("salary-tier.html")

# Salary Summary Page
@app.route("/salary-summary")
def salary_summary():
    con = connect_db()
    cur = con.cursor()
    cur.execute("""
        SELECT employee.id, employee.name, employee.tier,
               salary_tier.basic, salary_tier.hra, salary_tier.allowances
        FROM employee
        JOIN salary_tier
        ON employee.tier = salary_tier.tier
    """)
    data = cur.fetchall()
    con.close()
    return render_template("salary-summary.html", salary=data)

@app.route("/dashboard")
def dashboard():
    con = connect_db()
    cur = con.cursor()

    cur.execute("SELECT COUNT(*) FROM employee")
    total_employees = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM salary_tier")
    total_tiers = cur.fetchone()[0]

    con.close()
    return render_template("dashboard.html",
                           total_employees=total_employees,
                           total_tiers=total_tiers)

@app.route("/logout")
def logout():
    return redirect("/")
@app.route("/forget-password")
def forget_password():
    return render_template("forget_password.html")

@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    if request.method == "POST":
        email = request.form["email"]
        return f"<h1 style='font-size:30px;'>Password reset link sent to: {email}</h1>"
    return render_template("reset_password.html")

@app.route("/delete-employee/<int:id>", methods=["POST"])
def delete_employee(id):
    con = connect_db()
    cur = con.cursor()
    
    cur.execute("DELETE FROM employee WHERE id = ?", (id,))
    con.commit()
    con.close()

    return redirect("/salary-summary")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

