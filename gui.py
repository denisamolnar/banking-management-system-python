
import tkinter as tk

from tkinter import ttk, messagebox, simpledialog

from database import initialize_database
from auth import register_user, login_user

from banking import (
    BankingError,
    get_account,
    deposit,
    withdraw,
    transfer,
    get_transaction_history,
    format_amount
)


BACKGROUND = "#F5F7FB"
NAVY = "#142944"
BLUE = "#2563EB"
WHITE = "#FFFFFF"
TEXT = "#172033"
MUTED = "#64748B"


class BankingApp(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("Banking Management System")
        self.geometry("1000x700")
        self.minsize(800, 600)
        self.configure(bg=BACKGROUND)

        self.current_user = None

        self.configure_styles()
        self.show_login()

    def configure_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(
            "Primary.TButton",
            background=BLUE,
            foreground=WHITE,
            font=("Arial", 12),
            padding=12
        )

        style.map(
            "Primary.TButton",
            background=[("active", "#1D4ED8")]
        )

        style.configure(
            "Secondary.TButton",
            font=("Arial", 11),
            padding=10
        )

        style.configure(
            "Treeview",
            background=WHITE,
            foreground=TEXT,
            fieldbackground=WHITE,
            rowheight=34,
            font=("Arial", 11)
        )

        style.configure(
            "Treeview.Heading",
            font=("Arial", 11, "bold"),
            padding=8
        )

    def clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def create_entry(self, parent, label, password=False):
        tk.Label(
            parent,
            text=label,
            bg=WHITE,
            fg=TEXT,
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=(15, 5))

        entry = ttk.Entry(
            parent,
            font=("Arial", 14),
            show="*" if password else ""
        )

        entry.pack(fill="x", ipady=7)

        return entry

    def create_auth_card(self, title, subtitle):
        self.clear_window()

        card = tk.Frame(
            self,
            bg=WHITE,
            padx=40,
            pady=35
        )

        card.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
            width=440
        )

        tk.Label(
            card,
            text=title,
            bg=WHITE,
            fg=NAVY,
            font=("Arial", 24, "bold")
        ).pack(pady=(0, 10))

        tk.Label(
            card,
            text=subtitle,
            bg=WHITE,
            fg=MUTED,
            font=("Arial", 11)
        ).pack()

        return card

    def show_login(self):
        card = self.create_auth_card(
            "Welcome back",
            "Sign in to your banking account"
        )

        username_entry = self.create_entry(
            card,
            "Username"
        )

        password_entry = self.create_entry(
            card,
            "Password",
            password=True
        )

        def login():
            user = login_user(
                username_entry.get(),
                password_entry.get()
            )

            if user is None:
                messagebox.showerror(
                    "Login failed",
                    "Invalid username or password."
                )
                return

            self.current_user = user
            self.show_dashboard()

        ttk.Button(
            card,
            text="Sign in",
            style="Primary.TButton",
            command=login
        ).pack(fill="x", pady=(25, 10))

        ttk.Button(
            card,
            text="Create an account",
            style="Secondary.TButton",
            command=self.show_register
        ).pack(fill="x")

        password_entry.bind("<Return>", lambda event: login())

        username_entry.focus_set()

    def show_register(self):
        card = self.create_auth_card(
            "Create an account",
            "Open your simulated bank account"
        )

        name_entry = self.create_entry(
            card,
            "Full name"
        )

        username_entry = self.create_entry(
            card,
            "Username"
        )

        password_entry = self.create_entry(
            card,
            "Password",
            password=True
        )

        confirm_entry = self.create_entry(
            card,
            "Confirm password",
            password=True
        )

        def register():
            if password_entry.get() != confirm_entry.get():
                messagebox.showerror(
                    "Registration failed",
                    "Passwords do not match."
                )
                return

            success, message = register_user(
                name_entry.get(),
                username_entry.get(),
                password_entry.get()
            )

            if success:
                messagebox.showinfo("Success", message)
                self.show_login()
            else:
                messagebox.showerror("Error", message)

        ttk.Button(
            card,
            text="Create account",
            style="Primary.TButton",
            command=register
        ).pack(fill="x", pady=(25, 10))

        ttk.Button(
            card,
            text="Back to login",
            style="Secondary.TButton",
            command=self.show_login
        ).pack(fill="x")

    def show_dashboard(self):
        self.clear_window()

        user_id = self.current_user["id"]
        account = get_account(user_id)

        header = tk.Frame(
            self,
            bg=NAVY,
            padx=25,
            pady=16
        )

        header.pack(fill="x")

        tk.Label(
            header,
            text="Banking Management System",
            bg=NAVY,
            fg=WHITE,
            font=("Arial", 18, "bold")
        ).pack(side="left")

        ttk.Button(
            header,
            text="Logout",
            command=self.logout
        ).pack(side="right")

        content = tk.Frame(
            self,
            bg=BACKGROUND
        )

        content.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=25
        )

        tk.Label(
            content,
            text=f"Welcome, {self.current_user['full_name']}",
            bg=BACKGROUND,
            fg=NAVY,
            font=("Arial", 23, "bold")
        ).pack(anchor="w", pady=(0, 15))

        balance_card = tk.Frame(
            content,
            bg=NAVY,
            padx=25,
            pady=22
        )

        balance_card.pack(fill="x")

        tk.Label(
            balance_card,
            text="Available balance",
            bg=NAVY,
            fg="#B9C9DE",
            font=("Arial", 12)
        ).pack(anchor="w")

        tk.Label(
            balance_card,
            text=format_amount(account["balance_cents"]),
            bg=NAVY,
            fg=WHITE,
            font=("Arial", 32, "bold")
        ).pack(anchor="w", pady=8)

        tk.Label(
            balance_card,
            text=account["account_number"],
            bg=NAVY,
            fg="#B9C9DE",
            font=("Arial", 11)
        ).pack(side="left")

        ttk.Button(
            balance_card,
            text="Copy account number",
            command=lambda: self.copy_account(
                account["account_number"]
            )
        ).pack(side="right")

        actions = tk.Frame(
            content,
            bg=BACKGROUND
        )

        actions.pack(fill="x", pady=18)

        for text, command in [
            ("Deposit", self.deposit_money),
            ("Withdraw", self.withdraw_money),
            ("Transfer", self.transfer_money)
        ]:
            ttk.Button(
                actions,
                text=text,
                style="Primary.TButton",
                command=command
            ).pack(
                side="left",
                fill="x",
                expand=True,
                padx=5
            )

        tk.Label(
            content,
            text="Transaction history",
            bg=BACKGROUND,
            fg=NAVY,
            font=("Arial", 17, "bold")
        ).pack(anchor="w", pady=(0, 12))

        table_frame = tk.Frame(content)
        table_frame.pack(fill="both", expand=True)

        columns = ("date", "type", "direction", "amount")

        table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        table.heading("date", text="Date")
        table.heading("type", text="Transaction")
        table.heading("direction", text="Direction")
        table.heading("amount", text="Amount")

        table.column("date", width=190)
        table.column("type", width=150)
        table.column("direction", width=130)
        table.column("amount", width=150, anchor="e")

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=table.yview
        )

        table.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        table.pack(side="left", fill="both", expand=True)

        table.tag_configure(
            "incoming",
            foreground="#159447"
        )

        table.tag_configure(
            "outgoing",
            foreground="#C0392B"
        )

        transactions = get_transaction_history(user_id)

        for transaction in transactions:
            incoming = transaction["direction"] == "Incoming"

            sign = "+" if incoming else "-"

            table.insert(
                "",
                "end",
                values=(
                    transaction["created_at"],
                    transaction["type"].capitalize(),
                    transaction["direction"],
                    sign + format_amount(
                        transaction["amount_cents"]
                    )
                ),
                tags=("incoming" if incoming else "outgoing",)
            )

    def copy_account(self, account_number):
        self.clipboard_clear()
        self.clipboard_append(account_number)

        messagebox.showinfo(
            "Copied",
            "Account number copied to clipboard."
        )

    def deposit_money(self):
        amount = simpledialog.askstring(
            "Deposit money",
            "Enter the amount in CHF:",
            parent=self
        )

        if amount is not None:
            self.execute_operation(
                deposit,
                self.current_user["id"],
                amount
            )

    def withdraw_money(self):
        amount = simpledialog.askstring(
            "Withdraw money",
            "Enter the amount in CHF:",
            parent=self
        )

        if amount is not None:
            self.execute_operation(
                withdraw,
                self.current_user["id"],
                amount
            )

    def transfer_money(self):
        receiver = simpledialog.askstring(
            "Transfer money",
            "Receiver account number:",
            parent=self
        )

        if receiver is None:
            return

        amount = simpledialog.askstring(
            "Transfer money",
            "Enter the amount in CHF:",
            parent=self
        )

        if amount is not None:
            self.execute_operation(
                transfer,
                self.current_user["id"],
                receiver,
                amount
            )

    def execute_operation(self, operation, *args):
        try:
            message = operation(*args)

            messagebox.showinfo(
                "Success",
                message
            )

            self.show_dashboard()

        except BankingError as error:
            messagebox.showerror(
                "Operation failed",
                str(error)
            )

    def logout(self):
        self.current_user = None
        self.show_login()


if __name__ == "__main__":
    initialize_database()

    app = BankingApp()
    app.mainloop()
