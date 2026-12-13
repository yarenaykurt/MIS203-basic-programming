from pathlib import Path
from cafe import Order, CATEGORIES
from storage import load_menu, save_menu, append_order, load_orders, write_report, MENU_FILE


def make_report(menu, orders):
    order_count = len(orders)
    revenue = sum(order[3] for order in orders)
    average = revenue / order_count if order_count else 0.0

    sold_by_code = {}
    for order_id, customer, items, total in orders:
        for code, quantity in items.items():
            sold_by_code[code] = sold_by_code.get(code, 0) + quantity

    category_totals = {category: 0 for category in CATEGORIES}
    for code, quantity in sold_by_code.items():
        item = menu.get(code)
        if item is not None:
            category_totals[item.category] += quantity

    if sold_by_code:
        best_code = max(sold_by_code, key=sold_by_code.get)
        best_name = menu[best_code].name if best_code in menu else best_code
        best_seller_line = f"Best seller: {best_name} ({sold_by_code[best_code]})"
    else:
        best_seller_line = "Best seller: none"

    low_stock = [f"{item.name} ({item.stock})" for item in menu.values() if item.stock < 5]
    low_stock_line = "Low stock: " + (", ".join(low_stock) if low_stock else "none")

    lines = [
        f"Orders: {order_count}",
        f"Revenue: {revenue:.2f} TRY",
        f"Average order: {average:.2f} TRY",
        best_seller_line,
        "Items sold by category:",
    ]
    lines.extend(f"  {category}: {category_totals[category]}" for category in CATEGORIES)
    lines.append(low_stock_line)
    return lines


def main():
    if not MENU_FILE.exists():
        print("data/menu.txt not found. Create it first.")
        return

    menu = load_menu()
    print(f"Campus Cafe Order Desk - {len(menu)} items loaded")

    while True:
        command = input("\nmenu / order / history / report / quit: ").strip().lower()

        if command == "menu":
            for item in menu.values():
                print(item)

        elif command == "order":
            customer = input("Customer name: ").strip()
            if not customer:
                print("Customer name cannot be empty.")
                continue

            previous_orders = load_orders()
            next_id = max((order[0] for order in previous_orders), default=0) + 1
            order = Order(next_id, customer)

            while True:
                code = input("Item code (or done): ").strip().upper()
                if code == "DONE":
                    break
                if code not in menu:
                    print("Unknown code.")
                    continue

                try:
                    quantity = int(input("Quantity: ").strip())
                except ValueError:
                    print("Enter a whole number.")
                    continue

                if quantity < 1:
                    print("Quantity must be at least 1.")
                    continue

                item = menu[code]
                if quantity > item.stock:
                    print(f"Not enough stock. Available: {item.stock}")
                    continue

                if order.add(item, quantity):
                    print(f"Added: {quantity} x {item.name}")

            if not order.lines:
                print("Order cancelled (no items).")
            else:
                print(order.receipt())
                append_order(order)
                save_menu(menu)

        elif command == "history":
            orders = load_orders()
            if not orders:
                print("No orders yet.")
            else:
                for order_id, customer, items, total in orders:
                    item_count = sum(items.values())
                    print(f"{order_id} | {customer} | {item_count} items | {total:.2f} TRY")

        elif command == "report":
            lines = make_report(menu, load_orders())
            for line in lines:
                print(line)
            write_report(lines)
            print("Report saved to data/report.txt")

        elif command == "quit":
            print("Goodbye.")
            break

        else:
            print("Unknown command.")


if __name__ == "__main__":
    main()
