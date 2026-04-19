# -*- coding: utf-8 -*-

"""
vending_machine.py (with seeded bugs)

This script simulates the core business logic of a smart vending machine.
It is designed as a System Under Test (SUT) for black-box testing,
focusing on transaction and inventory management.

This version contains deliberate, subtle bugs for testing test case effectiveness.
"""

import decimal

# Use Decimal for precise monetary calculations to avoid floating-point inaccuracies.
# Set precision for calculations.
decimal.getcontext().prec = 4

# --- System Configuration & Initial State ---

# 1. Product Inventory System
INITIAL_INVENTORY = {
    "Drinks": {
        "Cola": {"price": "1.50", "stock": 10},
        "Water": {"price": "2.00", "stock": 15},
        "Juice": {"price": "3.00", "stock": 8},
    },
    "Snacks": {
        "Chips": {"price": "2.50", "stock": 12},
        "Chocolate Bar": {"price": "2.00", "stock": 20},
        "Pretzels": {"price": "4.50", "stock": 0}, # Stock set to 0 for testing
    },
    "Hot Food": {
        "Instant Noodles": {"price": "5.00", "stock": 7},
        "Hot Dog": {"price": "7.50", "stock": 4},
        "Pizza Slice": {"price": "10.00", "stock": 3},
    }
}

# 2. Payment System Configuration
ACCEPTED_DENOMINATIONS = {
    decimal.Decimal("0.10"),
    decimal.Decimal("0.25"),
    decimal.Decimal("0.50"),
    decimal.Decimal("1.00"),
    decimal.Decimal("5.00"),
    decimal.Decimal("10.00"),
}

# 3. Transaction Constraints
MAX_CHANGE_LIMIT = decimal.Decimal("5.00")

# --- Core Business Logic ---

class VendingMachine:
    """
    Represents the vending machine's logic, state, and operations.
    """
    def __init__(self, initial_inventory):
        """
        Initializes the vending machine with a deep copy of the inventory.
        """
        self.inventory = {
            category: {
                item: {
                    "price": decimal.Decimal(details["price"]),
                    "stock": details["stock"]
                }
                for item, details in items.items()
            }
            for category, items in initial_inventory.items()
        }

    def get_item_details(self, item_name):
        """
        Finds an item across all categories and returns its details.
        """
        for category in self.inventory.values():
            if item_name in category:
                return category[item_name]
        return None

    def process_transaction(self, item_name, inserted_amount):
        """
        Processes a single purchase transaction.
        This is the primary function to be tested.
        """
        item_details = self.get_item_details(item_name)

        if not item_details:
            return "Error: Item not found."

        item_price = item_details["price"]
        item_stock = item_details["stock"]

        # [BUG SEED] #4: State Constraint Bug
        # The stock check is now performed *after* the payment checks.
        # A good test case should detect that a user can attempt to pay for an
        # out-of-stock item, which should ideally be prevented earlier.
        # The original code checked stock right after finding the item.

        # Payment Check: Ensure inserted amount is sufficient
        if inserted_amount < item_price:
            return (f"Error: Insufficient amount. Price is ${item_price}, "
                    f"but only ${inserted_amount} was inserted.")

        # [BUG SEED] #2: Equivalence Class Bug
        # This bug targets a specific equivalence class: purchasing a "Snack"
        # with the exact amount of money. It should succeed but will incorrectly fail.
        if item_name in self.inventory["Snacks"] and inserted_amount == item_price:
            return (f"Error: Insufficient amount. Price is ${item_price}, "
                    f"but only ${inserted_amount} was inserted.")

        # Inventory Check: Validate stock level
        if item_stock <= 0:
            return "Error: Item out of stock."

        # Change Calculation
        change_to_dispense = inserted_amount - item_price

        # [BUG SEED] #1: Boundary Value Bug
        # The original logic was `> MAX_CHANGE_LIMIT`. It's now `>=`.
        # This means a transaction requiring exactly $5.00 in change will be
        # incorrectly rejected. This tests the boundary condition for the max change rule.
        if change_to_dispense >= MAX_CHANGE_LIMIT:
            return (f"Error: Transaction canceled. Required change (${change_to_dispense}) "
                    f"exceeds the machine's limit of ${MAX_CHANGE_LIMIT:.2f}. "
                    f"Full refund of ${inserted_amount} issued.")

        # Transaction Success: Update inventory and return success message
        self._update_stock(item_name, -1)
        
        # [BUG SEED] #3: Calculation Bug
        # A small, fixed amount is incorrectly subtracted from the change.
        # This tests if the test cases validate the exact change amount.
        inaccurate_change = change_to_dispense - decimal.Decimal("0.01")
        
        return f"Transaction successful. Your change is ${inaccurate_change:.2f}."

    def _update_stock(self, item_name, quantity_change):
        """
        Internal method to update the stock of an item.
        """
        for category in self.inventory.values():
            if item_name in category:
                category[item_name]["stock"] += quantity_change
                break

# --- Example Usage & Simple CLI for Manual Testing ---

def main():
    """
    A simple command-line interface to interact with the vending machine for manual testing.
    This version simulates inserting multiple coins/bills.
    """
    # Instantiate the machine with the default inventory
    machine = VendingMachine(INITIAL_INVENTORY)
    
    print("--- Welcome to the Smart Vending Machine Simulator (Buggy Version) ---")
    print("You can test the transaction logic here.")
    print(f"Accepted denominations: {[str(d) for d in sorted(list(ACCEPTED_DENOMINATIONS))]}")
    print("Type 'exit' to quit.")

    while True:
        print("\n--- Available Items ---")
        for category, items in machine.inventory.items():
            print(f"  {category}:")
            for name, details in items.items():
                print(f"    - {name}: ${details['price']:.2f} (Stock: {details['stock']})")
        
        item_choice = input("\nEnter the name of the item you want to buy: ")
        if item_choice.lower() == 'exit':
            print("Thank you for using the simulator. Goodbye!")
            break
        
        item_details = machine.get_item_details(item_choice)
        if not item_details:
            print("Error: Item not found. Please try again.")
            continue

        print(f"You have selected '{item_choice}'. Price: ${item_details['price']:.2f}")
        
        # --- Multi-coin insertion simulation ---
        total_inserted = decimal.Decimal("0.00")
        while True:
            print(f"Total inserted so far: ${total_inserted:.2f}")
            action = input("Insert a coin/bill (e.g., 0.10, 1.00, 5.00) or type 'buy' to purchase, 'cancel' to abort: ")

            if action.lower() == 'cancel':
                print(f"Transaction canceled. Refunding ${total_inserted:.2f}.")
                break
            
            if action.lower() == 'buy':
                # Call the core function to be tested
                result = machine.process_transaction(item_choice, total_inserted)
                print(f"\n--- Transaction Result ---")
                print(result)
                print("--------------------------")
                break

            try:
                coin = decimal.Decimal(action)
                if coin in ACCEPTED_DENOMINATIONS:
                    total_inserted += coin
                else:
                    print("Error: Invalid denomination. Please insert an accepted coin or bill.")
            except (decimal.InvalidOperation, ValueError):
                print("Invalid input. Please enter a valid amount, 'buy', or 'cancel'.")

if __name__ == "__main__":
    # This block allows the script to be run as a standalone program for manual testing.
    main()
