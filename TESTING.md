# WashWise Console - Testing and Debugging

**Environment:** Python 3.12.3, run from a terminal with `python main.py <temporary data file>`.
Each case started from an empty (or newly created) data file unless the precondition says otherwise.
The results below are the exact messages the program printed. Re-run the cases on your own machine to confirm them, and add your own screenshots if your teacher requires them.

## 1. Automated tests

`python -m unittest -v` runs 15 tests of the validation, order, report, and file functions. Result: **15 run, 15 passed**.

## 2. Manual test cases (running the menu program)

| ID | Type | Input / precondition | Expected result | Actual result | Status |
|---|---|---|---|---|---|
| T01 | Normal | Add: `Ana`, service 1, weight `3` | Order saved, total PHP 120.00 | `Saved order #1. Total: PHP 120.00` | Pass |
| T02 | Boundary (max) | Add: `Cy`, service 2, weight `20` | Accepted, total PHP 1200.00 | `Saved order #1. Total: PHP 1200.00` | Pass |
| T03 | Boundary (min) | Add: `Ben`, service 3, weight `1` | Accepted, total PHP 120.00 | `Saved order #1. Total: PHP 120.00` | Pass |
| T04 | Invalid | Weight `21` | Range error, not saved | `Invalid input: Weight must be from 1 to 20 kg.` | Pass |
| T05 | Invalid | Weight `0.5` | Range error, not saved | `Invalid input: Weight must be from 1 to 20 kg.` | Pass |
| T06 | Invalid | Weight `-3` | Range error, not saved | `Invalid input: Weight must be from 1 to 20 kg.` | Pass |
| T07 | Invalid | Weight `abc` | "must be a number", no crash | `Invalid input: Weight must be a number.` | Pass |
| T08 | Invalid | Weight `nan` | Rejected (not accepted as a number) | `Invalid input: Weight must be a number.` | Pass |
| T09 | Invalid | Name of only spaces | Error, not saved | `Invalid input: Customer name cannot be empty.` | Pass |
| T10 | Invalid | Service number `9` | Error, not saved | `Invalid input: Service number must be 1 to 3.` | Pass |
| T11 | Normal | Add `Santos, Ana`, service 1, weight `2`, then View | Saved with the comma; total PHP 80.00 | `Saved order #1. Total: PHP 80.00`; the view listed `#1 Santos, Ana ... PHP 80.00 \| Pending` | Pass |
| T12 | Search | Orders `Ana`, `Santos, Ana`, `Cy`; search `ANA`, then `zzz` | Two matches (ignores case); then "No matching orders." | Listed #1 Ana and #2 Santos, Ana, then `2 order(s) found.`; `zzz` gave `No matching orders.` | Pass |
| T13 | Update | Order #1 `Ana` 3 kg; update weight to `5` | Total recalculated to PHP 200.00 | `Updated order #1. New total: PHP 200.00`; the view showed 5 kg, PHP 200.00 | Pass |
| T14 | Status | Mark order #1 as picked up, then again | First works; second is refused | `Order #1 marked as picked up.` then `Invalid input: Order #1 is already picked up.` | Pass |
| T15 | Delete | Delete order #1, answer `n`; delete again, answer `y`; view | First cancelled; second deletes | `Delete cancelled.`, then `Deleted order #1.`, then `No orders yet.` | Pass |
| T16 | Invalid | Delete with order number `abc`, then `99` | Errors, no crash | `Order number must be a whole number.` and `No order with number 99.` | Pass |
| T17 | Invalid | Menu choices `9` and `abc` | Message, menu shown again | `Invalid choice. Enter a number from 1 to 8.` (both times) | Pass |
| T18 | Report | Orders: Ana 120.00 (Pending), Cy 1200.00 (picked up); Sales summary | Totals per service, counts, total sales | Wash & Fold 120.00; Wash & Iron 1200.00; Dry Clean 0.00; `Orders: 2 total, 1 pending, 1 picked up`; `Total sales: PHP 1320.00` | Pass |
| T19 | Persistence | Add Ana and Cy; close; reopen; View; then add `Ben` | Both orders still listed; new order gets #3 | Listed #1 Ana and #2 Cy, total PHP 1320.00; then `Saved order #3. Total: PHP 120.00` | Pass |
| T20 | File | Data file does not exist; View, then Sales summary | No crash; empty results | `No orders yet.`; summary with all zeros and `Total sales: PHP 0.00` | Pass |
| T21 | File | File contains `abc,xyz` and `2,Ben,Dry Clean,99,999,Pending` plus one good order | Bad lines skipped with a message; good order loads | `Skipped bad line 3 (wrong number of columns)`, `Skipped bad line 4 (Weight must be from 1 to 20 kg.)`, then #1 Ana listed | Pass |
| T22 | File error | Data file is in a folder that does not exist; add an order | Save failure reported, nothing kept | `File error: could not save the data: [Errno 2] No such file or directory ...`; View then showed `No orders yet.` | Pass |
| T23 | File error | Data file path is a folder | Message, no crash | `File error: could not read the data file: [Errno 21] Is a directory: '/tmp'` | Pass |

**Summary: 23 of 23 manual cases passed, after the one correction below.**

## 3. Debugging record

**Problem found.** In test T19 the orders list was printed with the weight column misaligned: `| 3 kg |` and `| 20 kg |` had different widths, so the `PHP` column did not line up. The data was correct; only the display was uneven.

**Investigation.** I compared the output lines of orders with 1-digit and 2-digit weights, then looked at `format_order()` in `main.py`. The weight was printed with `{order['weight']:g}` with no width.

**Cause.** `:g` prints the number with only as many characters as it needs, so shorter weights pushed the rest of the line to the left.

**Fix.** The weight is now right-aligned in a field of 4 characters: `{order['weight']:>4g}`.

**Retest.** Output after the fix, with weights 3, 20 and 2.5 kg:

```
#1   Ana              | Wash & Fold |    3 kg | PHP   120.00 | Pending
#2   Cy               | Wash & Iron |   20 kg | PHP  1200.00 | Pending
#3   Santos, Ana      | Dry Clean   |  2.5 kg | PHP   300.00 | Pending
```

The columns now line up, and the 15 automated tests still pass.

**Carried over from the earlier WashWise version.** The old text file could not store a comma in a name, `nan` was accepted as a weight, a name of spaces was accepted, and order numbers restarted after a reload. T08, T09, T11, and T19 verify that these are fixed here.
