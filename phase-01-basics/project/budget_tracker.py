# ============================================================
# PHASE 1 PROJECT — CLI Budget Tracker
# ============================================================
# A command-line budget tracker that:
#   - Stores transactions in a JSON file
#   - Supports: add, list, summary, filter-by-category, delete
#
# Run: python budget_tracker.py
# ============================================================
import json
import os

DATA_FILE = "transactions.json"


def load_transactions() -> list[dict]:
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_transactions(transactions: list[dict]) -> None:
    with open(DATA_FILE, "w") as f:
        json.dump(transactions, f, indent=2)


def add_transaction(description: str, amount: float, category: str) -> dict:
    transactions = load_transactions()
    transaction = {
        "id": len(transactions) + 1,
        "description": description,
        "amount": amount,       # positive = income, negative = expense
        "category": category,
    }
    transactions.append(transaction)
    save_transactions(transactions)
    return transaction


def list_transactions(category: str = None) -> list[dict]:
    transactions = load_transactions()
    if category:
        return [t for t in transactions if t["category"].lower() == category.lower()]
    return transactions


def get_summary() -> dict:
    transactions = load_transactions()
    if not transactions:
        return {"total": 0, "income": 0, "expenses": 0, "by_category": {}}

    income   = sum(t["amount"] for t in transactions if t["amount"] > 0)
    expenses = sum(t["amount"] for t in transactions if t["amount"] < 0)

    by_category = {}
    for t in transactions:
        cat = t["category"]
        by_category[cat] = by_category.get(cat, 0) + t["amount"]

    return {
        "total": income + expenses,
        "income": income,
        "expenses": expenses,
        "by_category": by_category,
    }


def delete_transaction(transaction_id: int) -> bool:
    transactions = load_transactions()
    original_count = len(transactions)
    transactions = [t for t in transactions if t["id"] != transaction_id]
    if len(transactions) < original_count:
        save_transactions(transactions)
        return True
    return False


def print_transaction(t: dict) -> None:
    sign = "+" if t["amount"] >= 0 else ""
    print(f"  [{t['id']:3d}] {t['description']:<25} {sign}{t['amount']:>8.2f}  ({t['category']})")


def main():
    print("=" * 50)
    print("        BUDGET TRACKER")
    print("=" * 50)

    while True:
        print("\nCommands: add | list | summary | filter | delete | quit")
        command = input("> ").strip().lower()

        if command == "quit":
            print("Goodbye!")
            break

        elif command == "add":
            description = input("Description: ").strip()
            amount_str  = input("Amount (negative for expense): ").strip()
            category    = input("Category: ").strip()

            try:
                amount = float(amount_str)
            except ValueError:
                print("Invalid amount — enter a number like 50 or -12.50")
                continue

            t = add_transaction(description, amount, category)
            print(f"Added: #{t['id']} {description}")

        elif command == "list":
            transactions = list_transactions()
            if not transactions:
                print("No transactions yet.")
            else:
                for t in transactions:
                    print_transaction(t)

        elif command == "filter":
            category = input("Category to filter: ").strip()
            results = list_transactions(category)
            if not results:
                print(f"No transactions in category '{category}'")
            else:
                for t in results:
                    print_transaction(t)

        elif command == "summary":
            s = get_summary()
            print(f"\n  Income:    +{s['income']:.2f}")
            print(f"  Expenses:   {s['expenses']:.2f}")
            print(f"  Net Total:  {s['total']:.2f}")
            print("\n  By Category:")
            for cat, total in s["by_category"].items():
                sign = "+" if total >= 0 else ""
                print(f"    {cat:<20} {sign}{total:.2f}")

        elif command == "delete":
            id_str = input("Transaction ID to delete: ").strip()
            try:
                tx_id = int(id_str)
            except ValueError:
                print("Invalid ID.")
                continue
            if delete_transaction(tx_id):
                print(f"Deleted transaction #{tx_id}")
            else:
                print(f"Transaction #{tx_id} not found.")

        else:
            print(f"Unknown command: '{command}'")


if __name__ == "__main__":
    main()
