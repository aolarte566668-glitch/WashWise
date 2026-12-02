# laundry.py - business rules: services, validation, and order calculations
import math

# Tuple of tuples: the service menu is fixed while the program runs (name, PHP per kg)
SERVICES = (
    ("Wash & Fold", 40),
    ("Wash & Iron", 60),
    ("Dry Clean", 120),
)
STATUSES = ("Pending", "Picked up")
MIN_WEIGHT = 1
MAX_WEIGHT = 20


# ---------------------------------------------------------------- validation
def check_name(text):
    """Return the trimmed customer name, or raise ValueError if it is empty."""
    name = text.strip()
    if name == "":
        raise ValueError("Customer name cannot be empty.")
    return name


def check_weight(text):
    """Return the weight as a float, or raise ValueError if invalid."""
    try:
        weight = float(text)
    except ValueError:
        raise ValueError("Weight must be a number.")
    if not math.isfinite(weight):          # float() accepts "nan" and "inf"
        raise ValueError("Weight must be a number.")
    if weight < MIN_WEIGHT or weight > MAX_WEIGHT:
        raise ValueError(f"Weight must be from {MIN_WEIGHT} to {MAX_WEIGHT} kg.")
    return weight


def check_service(text):
    """Return the service number (1..len(SERVICES)), or raise ValueError."""
    try:
        number = int(text)
    except ValueError:
        raise ValueError("Service number must be a whole number.")
    if number < 1 or number > len(SERVICES):
        raise ValueError(f"Service number must be 1 to {len(SERVICES)}.")
    return number


# ------------------------------------------------------------------- orders
def get_rate(service_name):
    """Return the price per kg of a service, looked up by its name."""
    for name, rate in SERVICES:
        if name == service_name:
            return rate
    raise ValueError(f"Unknown service: {service_name}")


def calculate_total(weight, rate):
    """Return weight x rate rounded to 2 decimals."""
    return round(weight * rate, 2)


def make_order(order_id, customer, service_number, weight, status="Pending"):
    """Return one order as a dictionary."""
    name, rate = SERVICES[service_number - 1]
    return {
        "id": order_id,
        "customer": customer,
        "service": name,
        "weight": weight,
        "total": calculate_total(weight, rate),
        "status": status,
    }


def next_id(orders):
    """Return the next order number (one more than the highest saved id)."""
    return max((order["id"] for order in orders), default=0) + 1


def find_order(orders, order_id):
    """Return the order with this id, or None."""
    for order in orders:
        if order["id"] == order_id:
            return order
    return None


def search_orders(orders, keyword):
    """Return the orders whose customer name contains keyword (ignores case)."""
    keyword = keyword.strip().lower()
    return [order for order in orders if keyword in order["customer"].lower()]


def update_weight(order, weight):
    """Change an order's weight and recalculate its total."""
    order["weight"] = weight
    order["total"] = calculate_total(weight, get_rate(order["service"]))


def mark_picked_up(order):
    """Set the status to 'Picked up'; raise ValueError if it already is."""
    if order["status"] == "Picked up":
        raise ValueError(f"Order #{order['id']} is already picked up.")
    order["status"] = "Picked up"


def delete_order(orders, order_id):
    """Remove an order from the list. Return True if it existed."""
    order = find_order(orders, order_id)
    if order is None:
        return False
    orders.remove(order)
    return True


# ------------------------------------------------------------------ reports
def total_sales(orders):
    return round(sum(order["total"] for order in orders), 2)


def sales_by_service(orders):
    """Return a dictionary {service name: total sales}, including services with 0."""
    sales = {name: 0.0 for name, _rate in SERVICES}
    for order in orders:
        sales[order["service"]] += order["total"]
    return sales


def count_by_status(orders):
    """Return a dictionary {status: number of orders}."""
    counts = {status: 0 for status in STATUSES}
    for order in orders:
        counts[order["status"]] += 1
    return counts
