from pathlib import Path
from cafe import MenuItem, CATEGORIES

DATA = Path(__file__).resolve().parent / "data"
MENU_FILE = DATA / "menu.txt"
ORDERS_FILE = DATA / "orders.txt"
REPORT_FILE = DATA / "report.txt"


def load_menu():
    menu = {}
    with MENU_FILE.open("r", encoding="utf-8") as file:
        for number, raw_line in enumerate(file, start=1):
            line = raw_line.strip()
            parts = line.split("|")
            try:
                if len(parts) != 5:
                    raise ValueError
                code, name, category, price_text, stock_text = parts
                category = category.lower()
                if category not in CATEGORIES:
                    raise ValueError
                price = float(price_text)
                stock = int(stock_text)
                if not code.strip() or not name.strip() or price < 0 or stock < 0:
                    raise ValueError
                item = MenuItem(code.strip().upper(), name.strip(), category, price, stock)
                menu[item.code] = item
            except (ValueError, TypeError):
                print(f"Skipped line {number}: {line}")
    return menu


def save_menu(menu):
    DATA.mkdir(parents=True, exist_ok=True)
    with MENU_FILE.open("w", encoding="utf-8") as file:
        for item in menu.values():
            file.write(item.to_line() + "\n")


def append_order(order):
    DATA.mkdir(parents=True, exist_ok=True)
    with ORDERS_FILE.open("a", encoding="utf-8") as file:
        file.write(order.to_line() + "\n")


def load_orders():
    orders = []
    if not ORDERS_FILE.exists():
        return orders

    with ORDERS_FILE.open("r", encoding="utf-8") as file:
        for raw_line in file:
            parts = raw_line.strip().split("|")
            if len(parts) != 4:
                continue
            order_id, customer, items_text, total_text = parts
            try:
                items = {}
                if items_text:
                    for pair in items_text.split(","):
                        code, quantity = pair.split(":")
                        items[code.upper()] = items.get(code.upper(), 0) + int(quantity)
                total = float(total_text)
                orders.append((int(order_id), customer, items, total))
            except (ValueError, TypeError):
                continue
    return orders


def write_report(lines):
    DATA.mkdir(parents=True, exist_ok=True)
    with REPORT_FILE.open("w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")
