import tkinter as tk
from tkinter import messagebox
import psycopg2

# -------------------- PostgreSQL Connection --------------------

conn = psycopg2.connect(
    host="localhost",
    database="bankdb",
    user="postgres",
    password="gopal"
)

cur = conn.cursor()

# -------------------- Global Variables --------------------

current_user = ""

# -------------------- Functions --------------------

def signup():
    username = signup_username.get()
    password = signup_password.get()

    if username == "" or password == "":
        messagebox.showerror("Error", "All fields are required")
        return

    try:
        cur.execute(
            "INSERT INTO users (username, password) VALUES (%s, %s)",
            (username, password)
        )

        conn.commit()

        messagebox.showinfo("Success", "Account Created Successfully")
        signup_window.destroy()

    except Exception as e:
        conn.rollback()
        messagebox.showerror("Error", f"User already exists\n{e}")


def login():
    global current_user

    username = login_username.get()
    password = login_password.get()

    cur.execute(
        "SELECT * FROM users WHERE username=%s AND password=%s",
        (username, password)
    )

    user = cur.fetchone()

    if user:
        current_user = username
        messagebox.showinfo("Success", "Login Successful")
        login_window.destroy()
        main_screen()

    else:
        messagebox.showerror("Error", "Invalid Username or Password")


def check_balance():

    cur.execute(
        "SELECT balance FROM users WHERE username=%s",
        (current_user,)
    )

    balance = cur.fetchone()[0]

    messagebox.showinfo(
        "Balance",
        f"Your Current Balance is ₹ {balance}"
    )


def deposit():

    try:
        amount = float(amount_entry.get())

        if amount <= 0:
            messagebox.showerror("Error", "Enter Positive Amount")
            return

        cur.execute(
            "UPDATE users SET balance = balance + %s WHERE username=%s",
            (amount, current_user)
        )

        conn.commit()

        messagebox.showinfo(
            "Success",
            "Amount Deposited Successfully"
        )

    except:
        conn.rollback()
        messagebox.showerror("Error", "Invalid Amount")


def withdraw():

    try:
        amount = float(amount_entry.get())

        cur.execute(
            "SELECT balance FROM users WHERE username=%s",
            (current_user,)
        )

        balance = float(cur.fetchone()[0])

        if amount <= 0:
            messagebox.showerror("Error", "Enter Positive Amount")

        elif amount > balance:
            messagebox.showerror("Error", "Insufficient Balance")

        else:

            cur.execute(
                "UPDATE users SET balance = balance - %s WHERE username=%s",
                (amount, current_user)
            )

            conn.commit()

            messagebox.showinfo(
                "Success",
                "Amount Withdrawn Successfully"
            )

    except:
        conn.rollback()
        messagebox.showerror("Error", "Invalid Amount")


def upload_kyc():

    doc_type = kyc_type_entry.get()
    doc_id = kyc_id_entry.get()

    if doc_type == "" or doc_id == "":
        messagebox.showerror("Error", "Enter Document Details")
        return

    cur.execute(
        """
        INSERT INTO kyc (username, document_type, document_id)
        VALUES (%s, %s, %s)
        """,
        (current_user, doc_type, doc_id)
    )

    conn.commit()

    messagebox.showinfo(
        "Success",
        "KYC Updated Successfully"
    )


def check_kyc():

    cur.execute(
        "SELECT document_type, document_id FROM kyc WHERE username=%s",
        (current_user,)
    )

    records = cur.fetchall()

    if not records:
        messagebox.showinfo("KYC Status", "No KYC Uploaded")

    else:

        docs = ""

        for doc in records:
            docs += f"{doc[0]} : {doc[1]}\n"

        messagebox.showinfo("KYC Documents", docs)


# -------------------- Windows --------------------

def open_signup():

    global signup_window, signup_username, signup_password

    signup_window = tk.Toplevel(root)
    signup_window.title("Signup")
    signup_window.minsize(width=600, height=400)

    tk.Label(signup_window, text="Username").pack()

    signup_username = tk.Entry(signup_window)
    signup_username.pack()

    tk.Label(signup_window, text="Password").pack()

    signup_password = tk.Entry(signup_window, show="*")
    signup_password.pack()

    tk.Button(
        signup_window,
        text="Create Account",
        command=signup
    ).pack(pady=10)


def open_login():

    global login_window, login_username, login_password

    login_window = tk.Toplevel(root)
    login_window.title("Login")
    login_window.minsize(width=600, height=400)

    tk.Label(login_window, text="Username").pack()

    login_username = tk.Entry(login_window)
    login_username.pack()

    tk.Label(login_window, text="Password").pack()

    login_password = tk.Entry(login_window, show="*")
    login_password.pack()

    tk.Button(
        login_window,
        text="Login",
        command=login
    ).pack(pady=10)


def main_screen():

    global amount_entry, kyc_type_entry, kyc_id_entry

    main_window = tk.Toplevel(root)
    main_window.title("ABC Bank Dashboard")
    main_window.minsize(width=600, height=500)

    tk.Label(
        main_window,
        text=f"Welcome {current_user}",
        font=("Arial", 14)
    ).pack(pady=10)

    tk.Button(
        main_window,
        text="Check Balance",
        command=check_balance
    ).pack(fill="x")

    tk.Label(main_window, text="Enter Amount").pack()

    amount_entry = tk.Entry(main_window)
    amount_entry.pack()

    tk.Button(
        main_window,
        text="Deposit",
        command=deposit
    ).pack(fill="x")

    tk.Button(
        main_window,
        text="Withdraw",
        command=withdraw
    ).pack(fill="x")

    tk.Label(
        main_window,
        text="KYC Document Type"
    ).pack()

    kyc_type_entry = tk.Entry(main_window)
    kyc_type_entry.pack()

    tk.Label(
        main_window,
        text="KYC Document ID"
    ).pack()

    kyc_id_entry = tk.Entry(main_window)
    kyc_id_entry.pack()

    tk.Button(
        main_window,
        text="Upload KYC",
        command=upload_kyc
    ).pack(fill="x")

    tk.Button(
        main_window,
        text="Check KYC Status",
        command=check_kyc
    ).pack(fill="x")


# -------------------- Main App --------------------

root = tk.Tk()

root.title("ABC Bank")

root.geometry("500x400")

tk.Label(
    root,
    text="Welcome to ABC Bank",
    font=("Arial", 16)
).pack(pady=20)

tk.Button(
    root,
    text="Signup",
    width=20,
    command=open_signup
).pack(pady=5)

tk.Button(
    root,
    text="Login",
    width=20,
    command=open_login
).pack(pady=5)

root.mainloop()

# -------------------- Close Connection --------------------

cur.close()
conn.close()