# Predict the answer, then run python practice.py
basket = [(2, 150), (1, 100)]
total = 0
for quantity, price in basket:
    amount = quantity * price
    total += amount
    print("Line amount:", amount)
print("Receipt total:", total)
# Challenge: change 2 to 3. What happens to the order count?
