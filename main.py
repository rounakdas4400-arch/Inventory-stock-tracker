"""Menu-driven Inventory Stock Tracker. Run: python main.py"""
from inventory import Inventory

MENU = """
===== INVENTORY STOCK TRACKER =====
1. Add product         6. Delete product
2. View all products   7. Low stock alert
3. Search product      8. Total stock value
4. Stock IN            9. Transaction history
5. Stock OUT          10. Export to CSV
11. Update price       0. Exit"""


def ask_number(prompt, kind=int):
    """Keep asking until the user types a valid number (0 or more)."""
    while True:
        try:
            value = kind(input(prompt))
            if 0 <= value < float("inf"):
                return value
        except ValueError:
            pass
        print("Please enter a valid number (0 or more).")


def show(rows):
    if not rows:
        print("No products found.")
        return
    print(f"{'ID':<4}{'Name':<18}{'Category':<14}{'Qty':>5}{'Price':>10}")
    print("-" * 51)
    for pid, name, category, qty, price, level in rows:
        flag = "  LOW" if qty <= level else ""
        print(f"{pid:<4}{name:<18}{category:<14}{qty:>5}{price:>10.2f}{flag}")


def main():
    store = Inventory()
    while True:
        print(MENU)
        choice = input("Enter your choice: ").strip()
        try:
            if choice == "1":
                store.add_product(
                    input("Name: "), input("Category: "),
                    ask_number("Quantity: "), ask_number("Price: ", float),
                    ask_number("Reorder level: "))
                print("Product added successfully.")
            elif choice == "2":
                show(store.all_products())
            elif choice == "3":
                show(store.search(input("Name or category: ")))
            elif choice in ("4", "5"):
                pid = ask_number("Product ID: ")
                qty = ask_number("Quantity: ")
                store.change_stock(pid, qty if choice == "4" else -qty)
                print("Stock updated.")
            elif choice == "6":
                pid = ask_number("Product ID: ")
                name = store.get(pid)[1]
                if input(f"Delete {name}? (y/n): ").lower() == "y":
                    store.delete_product(pid)
                    print("Product deleted.")
            elif choice == "7":
                show(store.low_stock())
            elif choice == "8":
                print(f"Total stock value: Rs. {store.total_value():.2f}")
            elif choice == "9":
                for name, kind, qty, date in store.history():
                    print(f"{date}  {kind:<8}{name:<18}{qty}")
            elif choice == "10":
                print("Saved to", store.export_csv())
            elif choice == "11":
                pid = ask_number("Product ID: ")
                store.update_price(pid, ask_number("New price: ", float))
                print("Price updated.")
            elif choice == "0":
                print("Thank you!")
                break
            else:
                print("Invalid choice.")
        except ValueError as error:
            print("Error:", error)
    store.close()


if __name__ == "__main__":
    main()
