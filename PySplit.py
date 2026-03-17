
"""
Created on Fri Nov 14 17:46:52 2025

@author: yuvaanshgandhi
"""

# List for group members, expenses, raw_debts,
# Dictionary for balances of each member
# Bool: simplify debts on by default
group_members = []
expenses = []
raw_debts = []  # Stores each individual owing before simplification
balances = {}
simplify_debts = True


# CREATE THE GROUP
def create_group():
    print("Create Group:")
    
    # Ask how many people will be in the group
    number_of_people = int(input("How many people in the group? "))

    # Loop through all people to input names
    for i in range(number_of_people):
        is_valid = False
        
        # Keep asking for the name until it is valid
        while not is_valid:
            name = input("Enter the name of person " + str(i+1) + ": ")

            # Blank name check
            if name == "":
                print("Error: The name cannot be blank. Try again")

            # Duplicate name check
            elif name in group_members:
                print("This name is taken, please choose another name")

            # Valid name, save it
            else:
                group_members.append(name)
                balances[name] = 0.00   # Start with 0 balance
                is_valid = True

    # Once group is created, show menu
    menu()


# ADD EXPENSE
def add_expense():
    print("Add expense:")
    
    # Get amount and payer
    amount = float(input("Enter bill amount ($): "))
    payer_input = input("Who paid for this? ")

    # --- Case-Insensitive Payer Validation and Name Lookup ---
    # Create a temporary list of lowercase member names for case-insensitive check
    group_members_lower = [name.lower() for name in group_members]
    payer_lower = payer_input.lower()
    
    # Find the original, correct-cased name if the lowercase name is found
    original_payer_name = None
    if payer_lower in group_members_lower:
        index = group_members_lower.index(payer_lower)
        original_payer_name = group_members[index]

    # Validate payer and amount
    if original_payer_name is None:
        print("Please enter a valid name. The group members are: ", group_members)

    elif amount <= 0:
        print("Please enter a valid amount.")

    else:
        # Use the original name for all storage and lookups
        payer = original_payer_name 
        
        # Create expense entry
        new_expense = {
            "Paid By": payer,
            "Amount": amount,
            "Split With": group_members
        }
        expenses.append(new_expense)

        # Record raw unsimplified debts:
        # Each person owes the payer their share
        num_people = len(group_members)
        amount_per_person = amount / num_people

        for person in group_members:
            if person != payer:
                # Person owes payer
                raw_debts.append((person, payer, amount_per_person))

        print("")

    menu()



# CALCULATE BALANCES
def calculate_balance():
    print("Calculating Balances")

    # Reset all balances to zero before recalculating
    for name in balances:
        balances[name] = 0.00

    # If no expenses exist, warn user
    if not expenses:
        print("Enter an expense first using add_expense()")

    # Go through each expense and adjust balances
    for expense in expenses:
        payer = expense["Paid By"]
        amount = expense["Amount"]
        split_with = expense["Split With"]

        num_sharing = len(split_with)
        if num_sharing > 0:
            amount_per_person = amount / num_sharing

            # Payer gets full amount added
            balances[payer] += amount

            # Everyone (including payer) gets their share subtracted
            for person in split_with:
                balances[person] -= amount_per_person




# SIMPLIFY DEBTS Merged
def simplify_debts_calc():
    creditors = []
    debtors = []
    settlements = []

    # Separate creditors and debtors from balances
    for name in group_members:
        if balances[name] > 0:
            creditors.append((name, balances[name]))
        elif balances[name] < 0:
            debtors.append((name, -balances[name]))  # use positive amount

    d = 0
    c = 0

    # Match payments between debtors and creditors
    while d < len(debtors) and c < len(creditors):
        debtor, owe_amount = debtors[d]
        creditor, get_amount = creditors[c]

        # Pay the minimum of owed or needed
        pay = min(owe_amount, get_amount)

        # Record settlement
        settlements.append((debtor, creditor, pay))

        # Deduct what was paid
        owe_amount -= pay
        get_amount -= pay

        # Move to next debtor if they are settled
        if owe_amount == 0:
            d += 1
        else:
            debtors[d] = (debtor, owe_amount)

        # Move to next creditor if they are settled
        if get_amount == 0:
            c += 1
        else:
            creditors[c] = (creditor, get_amount)

    return settlements



# COMPLICATED DEBTS simplify debts set to false
def complicated_debts_calc():
    # If raw list is empty, nothing to show
    if not raw_debts:
        print("No debts recorded yet.")
        return []

    print("\nAll individual debts (unsimplified):")

    # Print each recorded raw debt
    for debtor, creditor, amount in raw_debts:
        print(f"{debtor} owes {creditor} ${round(amount, 2)}")

    return raw_debts



# SHOW BALANCES AND DEBTS
def show_balances():
    calculate_balance()

    print("\n--- Balances ---")
    # Print the balance of each person
    for name in group_members:
        amt = balances[name]

        if amt == 0:
            print(f"{name} is settled.")
        elif amt > 0:
            print(f"{name} should receive ${round(amt, 2)}")
        else:
            print(f"{name} owes ${round(-amt, 2)}")

    # If simplify is OFF, show complicated debts (raw)
    if not simplify_debts:
        complicated_debts_calc()
        settlements = complicated_debts_calc()
        # export to file
        write_settlements_to_file(settlements)
        

    else:
        print("\n Simplified Debts")

        settlements = simplify_debts_calc()

        if not settlements:
            print("No settlements required.")
            # export to file
            write_settlements_to_file(settlements)
            menu()
            return

        # Print simplified settlements
        for debtor, creditor, amount in settlements:
            print(f"{debtor} owes {creditor} ${round(amount, 2)}")
            
        # export to file
        write_settlements_to_file(settlements)

    menu()

# WRITE SETTLEMENTS TO FILE
def write_settlements_to_file(settlements):
    # Writes the final simplified debt settlements to a file named settlements.txt.
    # Open the file for writing. 'w' creates the file or overwrites it if it exists.
    # The 'with' statement ensures the file is closed automatically.
    with open("settlements.txt", "w") as f:
        if simplify_debts == True:
            f.write("Final Simplified Settlements\n")
        elif simplify_debts == False:
            f.write("Final Unsimplified Settlements\n")
        
        # Check if there are any settlements to write
        if not settlements:
            f.write("No settlements required.\n")
        else:
            # Iterate through the list of settlements
            for debtor, creditor, amount in settlements:
                # Format the line and write it to the file
                line = f"{debtor} owes {creditor} ${round(amount, 2)}\n"
                f.write(line)
        
    print("\n Settlements saved to settlements.txt\n")

# MAIN MENU
def menu():
    global simplify_debts

    # If group not created yet, force creation
    if not group_members:
        print("Welcome to the group expense tracker. \nSimplify debts is on by default.\n")
        create_group()

    else:
        print("\nWhat would you like to do?")
        print("1. Add an expense")
        print("2. Show balances")
        print("3. Simplify Debts Settings")

        choice = input("\nEnter your choice (1-3): \n")

        # Add expense
        if choice == "1":
            add_expense()

        # See balances and settlements
        elif choice == "2":
            show_balances()

        # Toggle simplify debts
        elif choice == "3":
            if simplify_debts:
                disable_simplify = input("\nSimplify debts is currently enabled. Disable it? (Y/N) \n")
                if disable_simplify.lower() == "y":
                    simplify_debts = False
                    print("\nSimplify debts has been disabled!\n")
                else:
                    print("\nSimplify debts remains enabled.\n")
            else:
                enable_simplify = input("Simplify debts is currently disabled. Enable it? (Y/N) ")
                if enable_simplify.lower() == "y":
                    simplify_debts = True
                    print("\nSimplify debts has been enabled!\n")
                else:
                    print("\nSimplify debts remains disabled.\n")

            menu()


# START PROGRAM
menu()