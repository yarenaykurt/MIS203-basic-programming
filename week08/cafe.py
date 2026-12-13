CATEGORIES = ("coffee", "tea", "food")


class MenuItem:
    def __init__(self, code, name, category, price, stock):
        self.code = code.upper()
        self.name = name
        self.category = category
        self.price = float(price)
        self.stock = int(stock)

    def can_sell(self, quantity):
        return quantity >= 1 and quantity <= self.stock

    def sell(self, quantity):
        if not self.can_sell(quantity):
            return False
        self.stock -= quantity
        return True

    def to_line(self):
        return f"{self.code}|{self.name}|{self.category}|{self.price:.2f}|{self.stock}"

    def __str__(self):
        return f"{self.code:<4} {self.name:<15} {self.category:<8} {self.price:>7.2f} TRY   stock: {self.stock}"


class Order:
    def __init__(self, order_id, customer):
        self.order_id = int(order_id)
        self.customer = customer
        self.lines = []

    def add(self, item, quantity):
        if not item.sell(quantity):
            return False
        line_total = item.price * quantity
        self.lines.append((item.code, item.name, quantity, line_total))
        return True

    def subtotal(self):
        return sum(line[3] for line in self.lines)

    def discount(self):
        return self.subtotal() * 0.10 if self.subtotal() >= 300 else 0.0

    def total(self):
        return self.subtotal() - self.discount()

    def to_line(self):
        items = ",".join(f"{code}:{quantity}" for code, name, quantity, line_total in self.lines)
        return f"{self.order_id}|{self.customer}|{items}|{self.total():.2f}"

    def receipt(self):
        result = [f"--- Order {self.order_id}: {self.customer} ---"]
        for code, name, quantity, line_total in self.lines:
            result.append(f"{quantity} x {name:<16} {line_total:>7.2f} TRY")
        result.extend([
            f"Subtotal: {self.subtotal():.2f} TRY",
            f"Discount: {self.discount():.2f} TRY",
            f"Total: {self.total():.2f} TRY",
        ])
        return "\n".join(result)
