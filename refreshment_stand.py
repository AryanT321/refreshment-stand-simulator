"""
Refreshment Stand Simulator
SYS 6001 Final Case

Run it with:   python refreshment_stand.py

You get two test Saturdays. Each time you run the program it:
  1. shows the menu, the ingredients you can buy and how many customers may come,
  2. asks how many packages of each ingredient you want to buy,
  3. simulates one Saturday and shows your results.
After week 2 the simulator locks.
"""

import json
import os
import random
from fractions import Fraction

import simpy

# ---------------------------------------------------------------------------
# CASE DATA
# ---------------------------------------------------------------------------

MENU = {
    "Lemonade": {"price": 3, "needs": "2 tbsp sugar, 2 lemons",
                 "recipe": {"sugar": Fraction(2), "lemons": Fraction(2)}},
    "Ice Cream": {"price": 6, "needs": "1 cup cream, 1/2 tbsp vanilla, 4 tbsp sugar",
                  "recipe": {"cream": Fraction(1), "vanilla": Fraction(1, 2), "sugar": Fraction(4)}},
    "Lemon Posset": {"price": 7, "needs": "1/2 cup cream, 3 tbsp sugar, 1 lemon",
                     "recipe": {"cream": Fraction(1, 2), "sugar": Fraction(3), "lemons": Fraction(1)}},
    "Strawberries and Cream": {"price": 6, "needs": "1/3 lb strawberries, 1/4 cup cream, 1 tbsp sugar",
                               "recipe": {"strawberries": Fraction(1, 3), "cream": Fraction(1, 4),
                                          "sugar": Fraction(1)}},
}

# What you can buy each week:
# (packages, what one package holds, amount in it, unit, price, expires after a week?)
SHOP = {
    "sugar": ("bags of sugar", "4 lb bag", 144, "tbsp", 4, False),
    "lemons": ("bags of lemons", "bag of 2 lemons", 2, "lemons", 1, True),
    "vanilla": ("bottles of vanilla extract", "8 tbsp bottle", 8, "tbsp", 8, False),
    "cream": ("quarts of heavy whipping cream", "quart (4 cups)", 4, "cups", 7, True),
    "strawberries": ("containers of strawberries", "1 lb container", 1, "lb", 4, True),
}

# Weather: chance, customers
WEATHER = {
    "Sunny": (0.40, 150),
    "Cloudy": (0.35, 100),
    "Rainy": (0.20, 25),
    "Stormy": (0.05, 0),
}

ADULT_SHARE = 0.60
CHOICES = {
    "adult": {"Lemonade": 0.10, "Ice Cream": 0.10, "Lemon Posset": 0.40, "Strawberries and Cream": 0.40},
    "child": {"Lemonade": 0.40, "Ice Cream": 0.40, "Lemon Posset": 0.10, "Strawberries and Cream": 0.10},
}

TEST_WEEKS = 2
PROGRESS_FILE = ".stand_progress.json"
RESULTS_FILE = "my_results.txt"
NICE = {"sugar": "Sugar", "lemons": "Lemons", "vanilla": "Vanilla extract",
        "cream": "Heavy whipping cream", "strawberries": "Strawberries"}


def amount(x):
    """Show 2, 0.5 or 4.67 nicely."""
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return f"{float(x):.2f}".rstrip("0")


# ---------------------------------------------------------------------------
# SAVED PROGRESS (this is what limits you to two weeks)
# ---------------------------------------------------------------------------

def load_progress():
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE) as f:
            return json.load(f)
    return {"weeks_done": 0, "sugar_left": 0, "vanilla_left": 0}


def save_progress(progress):
    with open(PROGRESS_FILE, "w") as f:
        json.dump(progress, f)


# ---------------------------------------------------------------------------
# SCREENS
# ---------------------------------------------------------------------------

def line():
    print("-" * 64)


def show_case_info(week, progress):
    print()
    print("=" * 64)
    print(f"  REFRESHMENT STAND SIMULATOR  -  Test week {week} of {TEST_WEEKS}")
    print("=" * 64)

    print("\nWHAT EACH MENU ITEM NEEDS")
    line()
    for item, d in MENU.items():
        print(f"  {item:<24} sells for ${d['price']}   needs: {d['needs']}")

    print("\nWHAT YOU CAN BUY THIS WEEK (weekly prices)")
    line()
    for ing, (_, package, size, unit, price, perishable) in SHOP.items():
        note = "expires after Saturday" if perishable else "never expires"
        print(f"  {NICE[ing]:<22} ${price} per {package:<16} = {size:>3} {unit:<7} {note}")

    print("\nHOW MANY CUSTOMERS MAY COME")
    line()
    for w, (p, n) in WEATHER.items():
        extra = "  (market closed)" if n == 0 else ""
        print(f"  {w:<8} {p:>4.0%} chance   {n:>3} customers{extra}")
    print("  So anywhere from 0 to 150 customers may show up.")
    print("  60% of customers are adults, 40% are children. Each buys one item.")
    print("  You buy BEFORE you know the weather.")

    if Fraction(progress["sugar_left"]) or Fraction(progress["vanilla_left"]):
        print("\nLEFT OVER FROM LAST WEEK (these never expire)")
        line()
        print(f"  Sugar: {amount(progress['sugar_left'])} tbsp")
        print(f"  Vanilla extract: {amount(progress['vanilla_left'])} tbsp")


def ask_whole_number(prompt):
    while True:
        text = input(prompt).strip()
        if text == "":
            return 0
        if text.isdigit():
            return int(text)
        print("    Please type a whole number like 0, 3 or 12.")


def ask_order():
    print("\nYOUR ORDER - how many of each do you want to buy? (press Enter for 0)")
    line()
    order = {}
    for ing, (packages, _, size, unit, price, _) in SHOP.items():
        order[ing] = ask_whole_number(f"  {packages} (${price} each, {size} {unit} each): ")
    return order


def stock_from(order, progress):
    stock = {ing: Fraction(order[ing] * SHOP[ing][2]) for ing in SHOP}
    stock["sugar"] += Fraction(progress["sugar_left"])
    stock["vanilla"] += Fraction(progress["vanilla_left"])
    return stock


def show_order_summary(order, stock):
    cost = sum(order[ing] * SHOP[ing][4] for ing in SHOP)
    print("\nYOUR INGREDIENTS FOR SATURDAY")
    line()
    for ing in SHOP:
        print(f"  {NICE[ing]:<22} {amount(stock[ing]):>6} {SHOP[ing][3]}")
    print(f"\n  Cost of this order: ${cost}")

    print("\n  This is enough to make at most (if you made only that item):")
    for item, d in MENU.items():
        most = min(int(stock[ing] // q) for ing, q in d["recipe"].items())
        print(f"    {item:<24} {most:>4}")
    print("  Items share ingredients, so you cannot make all of these at once.")
    return cost


# ---------------------------------------------------------------------------
# THE SATURDAY SIMULATION (SimPy)
# ---------------------------------------------------------------------------

def customer(env, pantry, results):
    kind = "adult" if random.random() < ADULT_SHARE else "child"
    item = random.choices(list(CHOICES[kind]), weights=list(CHOICES[kind].values()))[0]
    recipe = MENU[item]["recipe"]
    results["wanted"][item] += 1
    if all(pantry[ing].level >= q for ing, q in recipe.items()):
        yield env.all_of([pantry[ing].get(q) for ing, q in recipe.items()])
        results["sold"][item] += 1
    # If anything is missing, the customer leaves without buying.


def arrivals(env, pantry, n_customers, results):
    for _ in range(n_customers):
        yield env.timeout(random.expovariate(n_customers / 240))  # spread over a 4-hour afternoon
        env.process(customer(env, pantry, results))


def run_saturday(stock):
    names = list(WEATHER)
    weather = random.choices(names, weights=[WEATHER[w][0] for w in names])[0]
    n_customers = WEATHER[weather][1]

    env = simpy.Environment()
    pantry = {ing: simpy.Container(env, init=stock[ing]) for ing in SHOP}
    results = {"wanted": {i: 0 for i in MENU}, "sold": {i: 0 for i in MENU}}
    env.process(arrivals(env, pantry, n_customers, results))
    env.run()
    leftovers = {ing: Fraction(pantry[ing].level) for ing in SHOP}
    return weather, n_customers, results, leftovers


def report(week, weather, n_customers, results, leftovers, cost):
    out = []
    out.append(f"WEEK {week} RESULTS")
    out.append("-" * 64)
    out.append(f"Weather: {weather}   Customers: {n_customers}")
    out.append("")
    out.append(f"{'Item':<24}{'Wanted':>8}{'Sold':>8}{'Turned away':>13}{'Revenue':>10}")
    revenue = 0
    for item in MENU:
        w, s = results["wanted"][item], results["sold"][item]
        r = s * MENU[item]["price"]
        revenue += r
        out.append(f"{item:<24}{w:>8}{s:>8}{w - s:>13}{'$' + str(r):>10}")
    out.append("")
    out.append("Leftover ingredients:")
    for ing in SHOP:
        status = "thrown away (expired)" if SHOP[ing][5] else "kept for next week"
        out.append(f"  {NICE[ing]:<22} {amount(leftovers[ing]):>6} {SHOP[ing][3]:<7} {status}")
    out.append("")
    out.append(f"Revenue:          ${revenue}")
    out.append(f"Ingredient cost:  ${cost}")
    out.append(f"Profit this week: ${revenue - cost}  (before the lease)")
    text = "\n".join(out)
    print("\n" + text)
    with open(RESULTS_FILE, "a") as f:
        f.write(text + "\n\n")


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def main():
    progress = load_progress()
    if progress["weeks_done"] >= TEST_WEEKS:
        print("\nYou have already used both test weeks. The simulator is locked.")
        print(f"Your results are saved in {RESULTS_FILE}.")
        return

    week = progress["weeks_done"] + 1
    show_case_info(week, progress)

    while True:
        order = ask_order()
        stock = stock_from(order, progress)
        cost = show_order_summary(order, stock)
        if input("\nRun Saturday with this order? (y/n): ").strip().lower() == "y":
            break
        print("OK, enter your order again.")

    weather, n_customers, results, leftovers = run_saturday(stock)
    report(week, weather, n_customers, results, leftovers, cost)

    progress["weeks_done"] = week
    progress["sugar_left"] = str(leftovers["sugar"])
    progress["vanilla_left"] = str(leftovers["vanilla"])
    save_progress(progress)

    print(f"\nYour results were also saved to {RESULTS_FILE}.")
    if week < TEST_WEEKS:
        print("Run the program again for test week 2.")
    else:
        print("That was your last test week. The simulator is now locked.")


if __name__ == "__main__":
    main()
