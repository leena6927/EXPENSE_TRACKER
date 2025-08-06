import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
import json, os, csv
from datetime import datetime
from collections import defaultdict
import matplotlib.pyplot as plt  # For chart

# ---------- Globals ----------
users_file = "users.json"
current_user = None
expenses = []
theme_mode = "light"

# ---------- User Auth Functions ----------
def load_users():
    if os.path.exists(users_file):
        with open(users_file, "r") as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(users_file, "w") as f:
        json.dump(users, f, indent=4)

def login_user():
    uname = login_username.get().strip()
    pwd = login_password.get().strip()
    users = load_users()
    if uname in users and users[uname] == pwd:
        global current_user
        current_user = uname
        login_window.destroy()
        open_expense_tracker()
    else:
        messagebox.showerror("Login Failed", "Invalid username or password!")

def register_user():
    uname = login_username.get().strip()
    pwd = login_password.get().strip()
    users = load_users()
    if uname in users:
        messagebox.showerror("Registration Failed", " ℹ️ Username already exists!")
    elif uname and pwd:
        users[uname] = pwd
        save_users(users)
        messagebox.showinfo("Success", "User registered successfully...👍!")
    else:
        messagebox.showwarning("Invalid", "Enter valid username and password!")

# ---------- Expense Functions ----------
def get_expense_file():
    return f"expenses_{current_user}.json"

def load_expenses():
    path = get_expense_file()
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return []

def save_expenses():
    with open(get_expense_file(), "w") as f:
        json.dump(expenses, f, indent=4)

def add_expense():
    try:
        amt = float(amount_var.get().strip())
        cat = category_var.get().strip()
        note = note_var.get().strip()
        if amt <= 0 or not cat:
            raise ValueError
        now = datetime.now()
        expense = {
            "amount": amt,
            "category": cat,
            "note": note,
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S")
        }
        expenses.append(expense)
        save_expenses()
        update_table()
        update_total()
        amount_var.set("")
        note_var.set("")
    except ValueError:
        messagebox.showwarning("Invalid", "Please enter a valid positive amount and category.")

def delete_selected():
    selected_items = [tree.item(child)["values"] for child in tree.selection()]
    if selected_items:
        global expenses
        for item in selected_items:
            expenses = [e for e in expenses if not (
                float(f"{e['amount']:.2f}") == float(item[0]) and
                e["category"] == item[1] and
                e["note"] == item[2] and
                e["date"] == item[3] and
                e["time"] == item[4]
            )]
        save_expenses()
        update_table()
        update_total()

def edit_expense():
    selected = tree.selection()
    if len(selected) != 1:
        messagebox.showinfo("Edit", "Please select exactly one expense to edit.")
        return
    idx = tree.index(selected[0])
    exp = expenses[idx]
    try:
        new_amt = simpledialog.askfloat("Amount", "Enter new amount:", initialvalue=exp["amount"])
        new_cat = simpledialog.askstring("Category", "Enter new category:", initialvalue=exp["category"])
        new_note = simpledialog.askstring("Note", "Edit note:", initialvalue=exp["note"])
        if new_amt is not None and new_cat:
            expenses[idx]["amount"] = float(new_amt)
            expenses[idx]["category"] = new_cat
            expenses[idx]["note"] = new_note or ""
            save_expenses()
            update_table()
            update_total()
    except ValueError:
        messagebox.showwarning("Invalid", "Please enter a valid amount.")

def update_table(data=None):
    tree.delete(*tree.get_children())
    for exp in data if data else expenses:
        tree.insert("", tk.END, values=(f"{exp['amount']:.2f}", exp["category"], exp["note"], exp["date"], exp["time"]))

def update_total():
    total = sum(exp["amount"] for exp in expenses)
    total_label.config(text=f"Total: ₹ {total:.2f}")

def search_expenses():
    query = search_var.get().strip().lower()
    filtered = [e for e in expenses if query in e["category"].lower() or query in e["note"].lower()]
    update_table(filtered)

def export_csv():
    path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV Files", "*.csv")])
    if path:
        with open(path, "w", newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Amount", "Category", "Note", "Date", "Time"])
            for exp in expenses:
                writer.writerow([exp["amount"], exp["category"], exp["note"], exp["date"], exp["time"]])
        messagebox.showinfo("Exported", f"Data exported to {path}")

def sort_by_amount():
    update_table(sorted(expenses, key=lambda x: x["amount"]))

def sort_by_date():
    update_table(sorted(expenses, key=lambda x: (x["date"], x["time"])))

def show_about():
    total = sum(exp["amount"] for exp in expenses)
    count = len(expenses)
    messagebox.showinfo("Profile Info", f"👤 User: {current_user}\n\n💰 Total Expenses: ₹ {total:.2f}\n🧾 Total Entries: {count}")

def toggle_theme():
    global theme_mode
    theme_mode = "dark" if theme_mode == "light" else "light"
    apply_theme()

def apply_theme():
    bg = "#2e2e2e" if theme_mode == "dark" else "#f0f7f4"
    fg = "white" if theme_mode == "dark" else "black"
    root.configure(bg=bg)
    for widget in root.winfo_children():
        try:
            widget.configure(bg=bg, fg=fg)
        except:
            pass

# ---------- 📊 Chart Function ----------
def show_expense_chart():
    if not expenses:
        messagebox.showinfo("No Data", "No expenses to show in the chart.")
        return

    category_totals = defaultdict(float)
    for exp in expenses:
        category_totals[exp["category"]] += exp["amount"]

    categories = list(category_totals.keys())
    amounts = list(category_totals.values())

    plt.figure(figsize=(6, 6))
    plt.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=140)
    plt.title(f"Expense Breakdown for {current_user}")
    plt.axis("equal")
    plt.show()

# ---------- GUI Layout ----------
def open_expense_tracker():
    global expenses, tree, total_label, amount_var, category_var, note_var, search_var, root, cat_menu

    root = tk.Tk()
    root.title(f"📒 Expense Tracker - {current_user}")
    root.geometry("780x680")
    apply_theme()

    menu = tk.Menu(root)
    root.config(menu=menu)

    file_menu = tk.Menu(menu, tearoff=0)
    file_menu.add_command(label="Export to CSV", command=export_csv)
    file_menu.add_command(label="Exit", command=root.quit)
    menu.add_cascade(label="📁 File", menu=file_menu)

    view_menu = tk.Menu(menu, tearoff=0)
    view_menu.add_command(label="Sort by Amount", command=sort_by_amount)
    view_menu.add_command(label="Sort by Date", command=sort_by_date)
    menu.add_cascade(label="👁 View", menu=view_menu)

    theme_menu = tk.Menu(menu, tearoff=0)
    theme_menu.add_command(label="Toggle Theme", command=toggle_theme)
    menu.add_cascade(label="🌗 Theme", menu=theme_menu)

    help_menu = tk.Menu(menu, tearoff=0)
    help_menu.add_command(label="About", command=show_about)
    menu.add_cascade(label="❓ Help", menu=help_menu)

    profile_menu = tk.Menu(menu, tearoff=0)
    profile_menu.add_command(label="Information", command=show_about)
    menu.add_cascade(label="📷 Profile", menu=profile_menu)

    chart_menu = tk.Menu(menu, tearoff=0)
    chart_menu.add_command(label="Show Expense Chart", command=show_expense_chart)
    menu.add_cascade(label="📊 Charts", menu=chart_menu)

    form = tk.Frame(root)
    form.pack(pady=10)

    amount_var = tk.StringVar()
    category_var = tk.StringVar()
    note_var = tk.StringVar()

    tk.Label(form, text="💰 Amount:").grid(row=0, column=0)
    tk.Entry(form, textvariable=amount_var).grid(row=0, column=1)

    tk.Label(form, text="📂 Category:").grid(row=1, column=0)
    cat_menu = ttk.Combobox(form, textvariable=category_var, values=["Food", "Travel", "Bills", "Shopping", "Other"], state="readonly")
    cat_menu.grid(row=1, column=1)

    def on_category_select(event):
        if category_var.get() == "Other":
            custom = simpledialog.askstring("Custom Category", "Enter your own category:")
            if custom:
                current = list(cat_menu['values'])
                if custom not in current:
                    current.insert(-1, custom)
                    cat_menu['values'] = current
                category_var.set(custom)

    cat_menu.bind("<<ComboboxSelected>>", on_category_select)

    tk.Label(form, text="📝 Note:").grid(row=2, column=0)
    tk.Entry(form, textvariable=note_var).grid(row=2, column=1)

    tk.Button(form, text="➕ Add Expense", bg="#4caf50", fg="white", command=add_expense).grid(row=3, columnspan=2, pady=5)

    search_frame = tk.Frame(root)
    search_frame.pack(pady=5)

    search_var = tk.StringVar()
    tk.Entry(search_frame, textvariable=search_var, width=30).grid(row=0, column=0, padx=5)
    tk.Button(search_frame, text="🔍 Search", bg="#2196f3", fg="white", command=search_expenses).grid(row=0, column=1)

    cols = ("Amount", "Category", "Note", "Date", "Time")
    tree = ttk.Treeview(root, columns=cols, show="headings", selectmode="extended")
    for col in cols:
        tree.heading(col, text=col)
    tree.pack(pady=10, fill=tk.BOTH, expand=True, padx=10)

    btns = tk.Frame(root)
    btns.pack(pady=5)

    tk.Button(btns, text="✏ Edit", width=15, bg="#ff9800", fg="white", command=edit_expense).grid(row=0, column=0, padx=5)
    tk.Button(btns, text="🗑 Delete Selected", width=15, bg="#f44336", fg="white", command=delete_selected).grid(row=0, column=1, padx=5)
    tk.Button(btns, text="📤 Export CSV", width=15, bg="#9c27b0", fg="white", command=export_csv).grid(row=0, column=2, padx=5)

    sort_frame = tk.Frame(root)
    sort_frame.pack(pady=5)
    tk.Button(sort_frame, text="🔢 Sort by Amount", bg="#009688", fg="white", command=sort_by_amount).grid(row=0, column=0, padx=5)
    tk.Button(sort_frame, text="📆 Sort by Date", bg="#3f51b5", fg="white", command=sort_by_date).grid(row=0, column=1, padx=5)

    total_label = tk.Label(root, text="Total: ₹ 0.00", font=("Arial", 14))
    total_label.pack(pady=10)

    expenses = load_expenses()
    update_table()
    update_total()
    root.mainloop()

# ---------- Login Window ----------
login_window = tk.Tk()
login_window.title("Login - Expense Tracker")
login_window.geometry("350x250")
login_window.configure(bg="#e3f2fd")

login_username = tk.StringVar()
login_password = tk.StringVar()

tk.Label(login_window, text="👤 Username:", bg="#e3f2fd").pack(pady=5)
username_entry = tk.Entry(login_window, textvariable=login_username)
username_entry.pack()
username_entry.bind("<Return>", lambda e: login_password_entry.focus_set())

tk.Label(login_window, text="🔒 Password:", bg="#e3f2fd").pack(pady=5)
login_password_entry = tk.Entry(login_window, textvariable=login_password, show="*")
login_password_entry.pack()
login_password_entry.bind("<Return>", lambda e: login_user())

tk.Button(login_window, text="🔐 Login", bg="#4caf50", fg="white", command=login_user).pack(pady=10)
tk.Button(login_window, text="🆕 Register", bg="#2196f3", fg="white", command=register_user).pack()

login_window.mainloop()
