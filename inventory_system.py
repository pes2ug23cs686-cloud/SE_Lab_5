"""Simple inventory system utilities.

Provides functions to add, remove, query, persist, and report inventory
stored in the module-level `stock_data` dictionary.
"""
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variable
stock_data: Dict[str, int] = {}


def add_item(item: str = "default", qty: int = 0,
             logs: Optional[List[str]] = None) -> None:
    """Add qty of item to stock_data and optionally append a log entry."""
    if logs is None:
        logs = []
    if not isinstance(item, str) or not item:
        raise ValueError("item must be a non-empty string")
    if not isinstance(qty, int):
        raise ValueError("qty must be an integer")
    if qty <= 0:
        raise ValueError("qty must be a positive integer")
    stock_data[item] = stock_data.get(item, 0) + qty
    logs.append(f"{datetime.now()}: Added {qty} of {item}")
    logger.debug("add_item: %s=%d", item, stock_data[item])


def remove_item(item: str, qty: int) -> bool:
    """Remove qty of item from stock_data; return True on success."""
    if not isinstance(item, str) or not item:
        raise ValueError("item must be a non-empty string")
    if not isinstance(qty, int) or qty <= 0:
        raise ValueError("qty must be a positive integer")
    current = stock_data.get(item, 0)
    if current < qty:
        logger.warning(
            "remove_item: not enough stock for %s (have %d, req %d)",
            item,
            current,
            qty,
        )
        return False
    stock_data[item] = current - qty
    if stock_data[item] == 0:
        del stock_data[item]
    logger.debug("remove_item: %s=%d", item, stock_data.get(item, 0))
    return True


def get_qty(item: str) -> int:
    """Return current quantity for item (0 if missing)."""
    if not isinstance(item, str) or not item:
        raise ValueError("item must be a non-empty string")
    return stock_data.get(item, 0)


def load_data(file: str = "inventory.json") -> None:
    """Load inventory from JSON file into the module-level stock_data dict."""
    try:
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)
        # normalize loaded data to {str: int}
        new_data: Dict[str, int] = {}
        for k, v in data.items():
            if not isinstance(k, str):
                logger.debug("load_data: skipping non-string key %r", k)
                continue
            try:
                new_data[k] = int(v)
            except (ValueError, TypeError):
                logger.debug(
                    "load_data: skipping key %r with non-int value %r", k, v
                )
        # update dict in-place to avoid 'global' assignment
        stock_data.clear()
        stock_data.update(new_data)
        logger.info("Loaded %d items from %s", len(stock_data), file)
    except FileNotFoundError:
        logger.info(
            "load_data: file %s not found, starting with empty inventory", file
        )
    except json.JSONDecodeError as e:
        logger.error("load_data: failed to parse %s: %s", file, e)


def save_data(file: str = "inventory.json") -> None:
    """Save the current stock_data to a JSON file."""
    try:
        with open(file, "w", encoding="utf-8") as f:
            json.dump(stock_data, f, indent=2)
        logger.info("Saved %d items to %s", len(stock_data), file)
    except OSError as e:
        logger.error("save_data: failed to write %s: %s", file, e)


def print_data() -> None:
    """Print a simple items report to stdout."""
    print("Items Report")
    for i in sorted(stock_data.keys()):
        print(i, "->", stock_data[i])


def check_low_items(threshold: int = 5) -> List[str]:
    """Return list of items with quantity below threshold."""
    if not isinstance(threshold, int):
        raise ValueError("threshold must be an integer")
    return [i for i, q in stock_data.items() if q < threshold]


def main() -> None:
    """Demo main: perform a few inventory operations and persist state."""
    # configure logging for script execution
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    try:
        add_item("apple", 10)
        # do not add negative qty; use remove_item instead
        add_item("banana", 2)
        # invalid calls will raise exceptions; keep calls valid for demo
        remove_item("apple", 3)
        remove_item("orange", 1)  # returns False if not present
        print(f"Apple stock: {get_qty('apple')}")
        print(f"Low items: {check_low_items()}")
        save_data()
        load_data()
        print_data()
    except (ValueError, OSError) as e:
        logger.exception("Error in main: %s", e)


if __name__ == "__main__":
    main()
