# main.py - WashWise console menu (run with:  python main.py [datafile])
import os
import sys

import laundry
import storage

DEFAULT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), storage.FILENAME)


# ------------------------------------------------------------------ helpers
def format_order(order):
    return (f"#{order['id']:<3} {order['customer']:<16} | {order['service']:<11} | "
            f"{order['weight']:>4g} kg | PHP {order['total']:>8.2f} | {order['status']}")


def print_orders(orders):
    for order in orders:
        print(format_order(order))


def ask_order(orders):
    """Ask for an order number and return that order (ValueError if invalid)."""
    text = input("Order number: ").strip()
    try:
        order_id = int(text)
    except ValueError:
        raise ValueError("Order number must be a whole number.")
    order = laundry.find_order(orders, order_id)
    if order is None:
        raise ValueError(f"No order with number {order_id}.")
    return order


def save(orders, filename):
    """Save to the file. Return True on success, False (with a message) on failure."""
    try:
        storage.save_orders(orders, filename)
        return True
    except OSError as error:
        print("File error: could not save the data:", error)
        return False


# ------------------------------------------------------------------ actions
# Every action takes (orders, filename). A ValueError raised inside is shown by main().
def add_order(orders, filename):
    customer = laundry.check_name(input("Customer name: "))
    for number, (name, rate) in enumerate(laundry.SERVICES, start=1):
        print(f"  {number}. {name} - PHP {rate}/kg")
    service = laundry.check_service(input("Service number: "))
    weight = laundry.check_weight(input("Weight (kg): "))
    order = laundry.make_order(laundry.next_id(orders), customer, service, weight)
    orders.append(order)
    if save(orders, filename):
        print(f"Saved order #{order['id']}. Total: PHP {order['total']:.2f}")
    else:
        orders.remove(order)          # keep memory and file in agreement


def view_orders(orders, filename):
    if not orders:
        print("No orders yet.")
        return
    print_orders(orders)
    print(f"Total sales: PHP {laundry.total_sales(orders):.2f}")


def search_orders(orders, filename):
    keyword = input("Search customer name: ")
    found = laundry.search_orders(orders, keyword)
    if not found:
        print("No matching orders.")
        return
    print_orders(found)
    print(f"{len(found)} order(s) found.")


def update_weight(orders, filename):
    order = ask_order(orders)
    print("Current:", format_order(order))
    weight = laundry.check_weight(input("New weight (kg): "))
    laundry.update_weight(order, weight)
    if save(orders, filename):
        print(f"Updated order #{order['id']}. New total: PHP {order['total']:.2f}")


def mark_picked_up(orders, filename):
    order = ask_order(orders)
    laundry.mark_picked_up(order)
    if save(orders, filename):
        print(f"Order #{order['id']} marked as picked up.")


def delete_order(orders, filename):
    order = ask_order(orders)
    answer = input(f"Delete order #{order['id']} ({order['customer']})? (y/n): ")
    if answer.strip().lower() != "y":
        print("Delete cancelled.")
        return
    laundry.delete_order(orders, order["id"])
    if save(orders, filename):
        print(f"Deleted order #{order['id']}.")


def sales_summary(orders, filename):
    print("Sales by service:")
    for name, amount in laundry.sales_by_service(orders).items():
        print(f"  {name:<12} PHP {amount:>9.2f}")
    counts = laundry.count_by_status(orders)
    print(f"Orders: {len(orders)} total, {counts['Pending']} pending, "
          f"{counts['Picked up']} picked up")
    print(f"Total sales: PHP {laundry.total_sales(orders):.2f}")


# Dictionary of menu choice -> (label, function): avoids a long if/elif chain
MENU = {
    "1": ("Add order", add_order),
    "2": ("View all orders", view_orders),
    "3": ("Search by customer", search_orders),
    "4": ("Update weight", update_weight),
    "5": ("Mark as picked up", mark_picked_up),
    "6": ("Delete order", delete_order),
    "7": ("Sales summary", sales_summary),
    "8": ("Exit", None),
}


def main():
    filename = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_FILE
    try:
        orders, skipped = storage.load_orders(filename)
    except OSError as error:
        print("File error: could not read the data file:", error)
        return
    for message in skipped:
        print("Skipped bad", message)

    while True:
        print("\n=== WashWise ===")
        for key, (label, _action) in MENU.items():
            print(f"{key}. {label}")
        try:
            choice = input("Choice: ").strip()
            if choice == "8":
                print("Goodbye!")
                break
            if choice not in MENU:
                print("Invalid choice. Enter a number from 1 to 8.")
                continue
            MENU[choice][1](orders, filename)
        except ValueError as error:
            print("Invalid input:", error)
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
