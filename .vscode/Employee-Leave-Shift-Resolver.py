
import sqlite3

# Database connection
con = sqlite3.connect("employee.db")
cur = con.cursor()

# Create tables
cur.execute("""
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    department TEXT NOT NULL
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS shifts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER,
    shift_date TEXT,
    shift_time TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS leaves (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER,
    leave_date TEXT,
    status TEXT DEFAULT 'Pending'
)
""")

con.commit()


# Add employee
def add_employee():
    name = input("Enter employee name: ")
    department = input("Enter department: ")

    cur.execute(
        "INSERT INTO employees (name, department) VALUES (?, ?)",
        (name, department)
    )

    con.commit()
    print("Employee added successfully!")


# Display employees
def view_employees():
    cur.execute("SELECT * FROM employees")
    employees = cur.fetchall()

    print("\n--- Employee List ---")

    if not employees:
        print("No employees found.")

    for emp in employees:
        print(emp)


# Assign shift
def assign_shift():
    employee_id = input("Enter employee ID: ")
    shift_date = input("Enter date (YYYY-MM-DD): ")
    shift_time = input("Enter shift (Morning/Afternoon/Night): ")

    cur.execute(
        "SELECT id FROM employees WHERE id=?",
        (employee_id,)
    )

    if not cur.fetchone():
        print("Employee not found!")
        return

    # Check approved leave
    cur.execute("""
        SELECT id FROM leaves
        WHERE employee_id=?
        AND leave_date=?
        AND status='Approved'
    """, (employee_id, shift_date))

    if cur.fetchone():
        print("CONFLICT! Employee has approved leave.")
        return

    # Check existing shift
    cur.execute("""
        SELECT id FROM shifts
        WHERE employee_id=? AND shift_date=?
    """, (employee_id, shift_date))

    if cur.fetchone():
        print("CONFLICT! Employee already has a shift.")
        return

    cur.execute("""
        INSERT INTO shifts
        (employee_id, shift_date, shift_time)
        VALUES (?, ?, ?)
    """, (employee_id, shift_date, shift_time))

    con.commit()
    print("Shift assigned successfully!")


# Apply leave
def apply_leave():
    employee_id = input("Enter employee ID: ")
    leave_date = input("Enter leave date (YYYY-MM-DD): ")

    cur.execute(
        "SELECT id FROM employees WHERE id=?",
        (employee_id,)
    )

    if not cur.fetchone():
        print("Employee not found!")
        return

    cur.execute("""
        SELECT id FROM leaves
        WHERE employee_id=?
        AND leave_date=?
        AND status IN ('Pending', 'Approved')
    """, (employee_id, leave_date))

    if cur.fetchone():
        print("Leave request already exists!")
        return

    cur.execute("""
        INSERT INTO leaves
        (employee_id, leave_date)
        VALUES (?, ?)
    """, (employee_id, leave_date))

    con.commit()

    # Check shift conflict
    cur.execute("""
        SELECT id FROM shifts
        WHERE employee_id=? AND shift_date=?
    """, (employee_id, leave_date))

    if cur.fetchone():
        print("WARNING! Employee already has a shift on this date.")

    print("Leave request submitted successfully!")


# View shift roster
def view_roster():
    cur.execute("""
        SELECT employees.name,
               employees.department,
               shifts.shift_date,
               shifts.shift_time
        FROM shifts
        JOIN employees
        ON employees.id = shifts.employee_id
        ORDER BY shifts.shift_date
    """)

    records = cur.fetchall()

    print("\n--- Employee Shift Roster ---")

    if not records:
        print("No shifts assigned.")

    for row in records:
        print(
            "Name:", row[0],
            "| Department:", row[1],
            "| Date:", row[2],
            "| Shift:", row[3]
        )


# View leave requests
def view_leaves():
    cur.execute("""
        SELECT leaves.id,
               employees.name,
               leaves.leave_date,
               leaves.status
        FROM leaves
        JOIN employees
        ON employees.id = leaves.employee_id
    """)

    records = cur.fetchall()

    print("\n--- Leave Requests ---")

    if not records:
        print("No leave requests found.")

    for row in records:
        print(
            "ID:", row[0],
            "| Employee:", row[1],
            "| Date:", row[2],
            "| Status:", row[3]
        )


# Approve leave
def approve_leave():
    leave_id = input("Enter leave request ID: ")

    cur.execute("""
        SELECT employee_id, leave_date
        FROM leaves
        WHERE id=? AND status='Pending'
    """, (leave_id,))

    leave = cur.fetchone()

    if not leave:
        print("Pending leave request not found!")
        return

    # Check shift conflict
    cur.execute("""
        SELECT id FROM shifts
        WHERE employee_id=? AND shift_date=?
    """, (leave[0], leave[1]))

    if cur.fetchone():
        print("CONFLICT! Remove or reassign the shift before approval.")
        return

    cur.execute("""
        UPDATE leaves
        SET status='Approved'
        WHERE id=?
    """, (leave_id,))

    con.commit()
    print("Leave approved successfully!")


# Reject leave
def reject_leave():
    leave_id = input("Enter leave request ID: ")

    cur.execute("""
        UPDATE leaves
        SET status='Rejected'
        WHERE id=? AND status='Pending'
    """, (leave_id,))

    con.commit()

    if cur.rowcount:
        print("Leave rejected successfully!")
    else:
        print("Pending leave request not found!")


# Main menu
while True:

    print("\n================================")
    print(" EMPLOYEE LEAVE & SHIFT SYSTEM")
    print("================================")

    print("1. Add Employee")
    print("2. View Employees")
    print("3. Assign Shift")
    print("4. Apply Leave")
    print("5. View Shift Roster")
    print("6. View Leave Requests")
    print("7. Approve Leave")
    print("8. Reject Leave")
    print("9. Exit")

    choice = input("\nEnter your choice: ")

    if choice == "1":
        add_employee()

    elif choice == "2":
        view_employees()

    elif choice == "3":
        assign_shift()

    elif choice == "4":
        apply_leave()

    elif choice == "5":
        view_roster()

    elif choice == "6":
        view_leaves()

    elif choice == "7":
        approve_leave()

    elif choice == "8":
        reject_leave()

    elif choice == "9":
        print("Thank you for using the system!")
        break

    else:
        print("Invalid choice! Try again.")

con.close()

