
from getpass import getpass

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


def banking_menu(user):
    user_id = user["id"]

    while True:
        print("\n===================================")
        print(f"Welcome, {user['full_name']}")
        print("===================================")
        print("1. View bank account")
        print("2. Deposit money")
        print("3. Withdraw money")
        print("4. Transfer money")
        print("5. Transaction history")
        print("0. Logout")

        choice = input("Select an option: ")

        try:
            if choice == "1":
                account = get_account(user_id)

                print("\nAccount number:", account["account_number"])

                print(
                    "Available balance:",
                    format_amount(account["balance_cents"])
                )

            elif choice == "2":
                amount = input("Deposit amount: ")
                print(deposit(user_id, amount))

            elif choice == "3":
                amount = input("Withdrawal amount: ")
                print(withdraw(user_id, amount))

            elif choice == "4":
                receiver = input("Receiver account number: ")
                amount = input("Transfer amount: ")

                print(transfer(user_id, receiver, amount))

            elif choice == "5":
                transactions = get_transaction_history(user_id)

                if not transactions:
                    print("No transactions available.")

                for transaction in transactions:
                    print(
                        transaction["created_at"],
                        "|",
                        transaction["type"],
                        "|",
                        transaction["direction"],
                        "|",
                        format_amount(transaction["amount_cents"])
                    )

            elif choice == "0":
                print("Logged out successfully.")
                break

            else:
                print("Invalid option.")

        except BankingError as error:
            print(f"Operation failed: {error}")


def main():
    initialize_database()

    while True:
        print("\n===================================")
        print("     BANKING MANAGEMENT SYSTEM")
        print("===================================")
        print("1. Create an account")
        print("2. Login")
        print("0. Exit")

        choice = input("Select an option: ")

        if choice == "1":
            full_name = input("Full name: ")
            username = input("Username: ")
            password = getpass("Password: ")

            success, message = register_user(
                full_name,
                username,
                password
            )

            print(message)

        elif choice == "2":
            username = input("Username: ")
            password = getpass("Password: ")

            user = login_user(username, password)

            if user:
                banking_menu(user)
            else:
                print("Invalid username or password.")

        elif choice == "0":
            print("Thank you for using our banking system!")
            break

        else:
            print("Invalid option.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nApplication closed.")
