from menu import resources, Menu

choices = ["espresso", "latte", "cappuccino"]

def print_report(include_money=True):
    for item, amount in resources.items():
        if not include_money and item == "money":
            continue
        print(f"{item}: {amount}")

def process_payment(drink_cost):
    print("Great! Please insert your money!")
    print(f"Cost: ${drink_cost:.2f}")
    money_given = float(input("How many dollars? $").strip().lstrip('$'))

    if money_given < drink_cost:
        print("You have given less money, please give more!")
        return False
    elif money_given > drink_cost:
        change = money_given - drink_cost
        print(f"Here is your change of ${change:.2f}!")
    return True

def make_coffee(drink_name):
    for item, amount in Menu[drink_name]["ingredients"].items():
        resources[item] -= amount
    print(f"Here is your {drink_name}! ☕ Enjoy")
    print("HAVE A GOOD DAY :))\n")


while True:
    user_input = input("What would you like? (espresso/latte/cappuccino): ").strip().lower()

    if user_input == "report":
        print_report(include_money=True)
    elif user_input == "off":
        print("Shutting down the machine...")
        break
    elif user_input in choices:
        drink_cost = Menu[user_input]["cost"]
        if process_payment(drink_cost):
            make_coffee(user_input)
            print_report(include_money=False)
            
    else:
        print("We don't have it, please choose again.")