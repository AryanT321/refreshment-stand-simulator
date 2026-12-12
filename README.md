# Refreshment Stand Simulator

This program lets you test your ingredient order for **two Saturdays** at the refreshment stand before you plan the rest of the lease.

Each run is one Saturday. The program shows you:

- what each menu item needs to make it
- what ingredients you can buy and what they cost
- how many customers may show up (from 0 to 150, depending on the weather)

You type in your order, the program picks the weather at random, and you see how many items you sold, how many customers you turned away, what was left over and your profit.

**You only get two runs.** After week 2 the simulator locks.

## Setup (one time)

1. **Install Python.** Download it from [python.org/downloads](https://www.python.org/downloads/). On Windows, tick **"Add Python to PATH"** during setup.
2. **Download this project.** Click the green **Code** button at the top of this page, then **Download ZIP**. Unzip the folder.
3. **Open a terminal in that folder.**
   - Windows: open the folder, click the address bar, type `cmd` and press Enter.
   - Mac: right-click the folder and choose **New Terminal at Folder**.
4. **Install the one library it needs:**

   ```
   pip install simpy
   ```

   If that doesn't work, try `pip3 install simpy`.

## Run a test week

```
python refreshment_stand.py
```

If that doesn't work, try `python3 refreshment_stand.py`.

1. Read the menu, the prices and the weather table.
2. Type how many of each package you want to buy, pressing Enter after each one. Press Enter on its own to buy 0.
3. Check the summary. It shows your total cost and the most of each item your order can make.
4. Type `y` to run Saturday, or `n` to change your order.

Run the same command again for **week 2**. Any sugar and vanilla left from week 1 carry over automatically, because they never expire. Lemons, cream and strawberries do not carry over.

## Your results

Your results for both weeks are saved in **my_results.txt** in the same folder. Use them to plan your orders for the rest of the lease.

## Good to know

- The weather is random, so two people with the same order can get different results.
- If a customer's item can't be made, they leave without buying anything.
- Profit shown is for that Saturday only. It does not include the $1,000 lease.
