# WashWise - Laundry Order Manager (Console)

**CS 26 - 2nd Laboratory Examination: Software Development**
**Authors:** Docdocil, Adriane Gabriel; Olarte, Arnold Jr

WashWise is a console program for a small laundry shop. The owner or counter staff can record orders, compute prices, search, correct and delete orders, mark them as picked up, and see the sales. All data is saved in a CSV file, so it is still there the next time the program runs. It builds on our earlier WashWise project and adds search, update, delete, pick-up status, a sales summary, and a safer data file.

## How to run

Requires Python 3.8 or newer. No extra packages are needed.

```
python main.py
```

Optional: use a different data file with `python main.py myfile.csv`. The default data file is `orders.csv`, created automatically next to `main.py` on the first save.

Run the automated tests with:

```
python -m unittest -v
```

## Menu

| Choice | Feature |
|---|---|
| 1 | Add order (name, service, weight) |
| 2 | View all orders and total sales |
| 3 | Search orders by customer name (ignores upper/lower case) |
| 4 | Update an order's weight (total is recalculated) |
| 5 | Mark an order as picked up |
| 6 | Delete an order (asks for confirmation) |
| 7 | Sales summary by service and order status |
| 8 | Exit |

Services (PHP per kg): Wash & Fold 40, Wash & Iron 60, Dry Clean 120. Weight must be from 1 to 20 kg.

## Where each required concept is used

| Requirement | Where |
|---|---|
| **Tuple** | `SERVICES` and `STATUSES` in `laundry.py` (fixed menu data that must not change while running) |
| **Dictionary** | Each order is a dictionary (`order["total"]`); `MENU` in `main.py` maps a choice to a function; `sales_by_service()` and `count_by_status()` return dictionaries |
| **List** | The list of all orders; search results; the list of skipped bad lines |
| **Functions** | One job per function: `check_weight()`, `calculate_total()`, `make_order()`, `search_orders()`, `save_orders()`, ... Each has parameters and return values and no `input()`/`print()` in the business logic |
| **Modular programming** | `main.py` (menu and input/output), `laundry.py` (rules and calculations), `storage.py` (file handling) |
| **File handling** | `storage.py` reads and writes `orders.csv` with the `csv` module and `with open(...)`. It saves to a temporary file and then replaces the real file, so a failed save does not destroy the data |
| **Error handling** | Specific exceptions only: `ValueError` for invalid input, `FileNotFoundError` for a missing file, `OSError` for unreadable/unwritable files, `EOFError`/`KeyboardInterrupt` for Ctrl+D / Ctrl+C. No bare `except:` |

## Project structure

```
washwise-console/
├── main.py             # menu loop and user input/output
├── laundry.py          # services, validation, calculations, reports
├── storage.py          # load and save the CSV file
├── test_washwise.py    # 15 automated unit tests
├── TESTING.md          # test cases with expected and actual results
└── README.md
```

## Data file format

`orders.csv` is a CSV file with a header row:

```
id,customer,service,weight,total,status
1,Ana,Wash & Fold,3.0,120.0,Pending
2,"Santos, Ana",Wash & Fold,2.0,80.0,Pending
```

The `csv` module quotes values automatically, so a customer name with a comma (for example `Santos, Ana`) is stored and read back correctly. When the file is loaded, each line is checked on its own: a bad line is skipped with a message and the good lines still load.

## Limitations

- Prices are fixed in `laundry.py`.
- If the highest-numbered order is deleted, its number is used again by the next new order.
- If saving fails (for example, the folder is not writable), the change stays in memory only for update/delete, and a message is shown.
- No login and no multi-user support.
