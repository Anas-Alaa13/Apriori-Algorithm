import pandas as pd
from itertools import combinations
import matplotlib.pyplot as plt

# === Read Excel file ===
df = pd.read_excel("Horizontal_Format.xlsx")

print("=== Transactions Data ===")
print(df.to_string(index=False), "\n")

# === Convert transactions into lists ===
transactions = []
for i in range(len(df)):
    items = [x.strip() for x in str(df.iloc[i, 1]).split(',') if str(x).strip() != ""]
    transactions.append(items)

print("=== Transactions as Lists ===")
for t in transactions:
    print(t)

total_transactions = len(transactions)

# === User Inputs ===
while True:
    try:
        min_support = int(input("Enter minimum support count (e.g., 3): "))
        if min_support > 0:
            break
        else:
            print("Support must be positive.")
    except ValueError:
        print("Enter a valid integer.")

while True:
    try:
        min_confidence = float(input("Enter minimum confidence (0.6): "))
        if 0 <= min_confidence <= 1:
            break
        else:
            print("Confidence must be between 0 and 1.")
    except ValueError:
        print("Enter a valid number between 0 and 1.")

# === Generate L1 (frequent 1-itemsets) ===
item_counts = {}
for transaction in transactions:
    unique_items = set(transaction)
    for item in unique_items:
        item_counts[item] = item_counts.get(item, 0) + 1

print("\n=== 1-Itemsets with Support Counts ===")
for item, count in sorted(item_counts.items()):
    print(f"{item}: {count}")

L1 = { (item): count for item, count in item_counts.items() if count >= min_support }

print("\nFrequent 1-itemsets (L1):")
for itemset, count in L1.items():
    print(f"{itemset}: {count}")

all_frequent_itemsets = []
all_frequent_itemsets.append(L1)

# ===  Apriori Iteration ===
all_frequent_itemsets = [L1]
L_prev = list(L1.keys())
k = 2

while True:
    candidates = set()
    for i in range(len(L_prev)):
        for j in range(i + 1, len(L_prev)):
            p, q = L_prev[i], L_prev[j]
            if k == 2 or p[:k-2] == q[:k-2]:
                candidate = tuple(sorted(set(p) | set(q)))
                if len(candidate) == k:
                    candidates.add(candidate)
    candidates = sorted(candidates)
    if not candidates:
        break

    # Count support
    candidate_counts = {c: 0 for c in candidates}
    for transaction in transactions:
        tset = set(transaction)
        for c in candidates:
            if set(c).issubset(tset):
                candidate_counts[c] += 1

    
    Lk = {c: count for c, count in candidate_counts.items() if count >= min_support}
    if not Lk:
        break

    print(f"\n=== Frequent {k}-Itemsets (L{k}) ===")
    for itemset, count in Lk.items():
        print(f"{itemset}: {count}")

    all_frequent_itemsets.append(Lk)
    L_prev = list(Lk.keys())
    k += 1

# ===  Combine all itemsets ===
support_counts = {}
for L in all_frequent_itemsets:
    for itemset, count in L.items():
        support_counts[tuple(sorted(itemset))] = count
support_data = {itemset: count / total_transactions for itemset, count in support_counts.items()}

# === Generate Rules with Lift ===
rules = []
for itemset_tuple, support in support_data.items():
    if len(itemset_tuple) < 2:
        continue
    items = tuple(itemset_tuple)
    for r in range(1, len(items)):
        for antecedent in combinations(items, r):
            antecedent = tuple(sorted(antecedent))
            consequent = tuple(sorted(set(items) - set(antecedent)))
            support_itemset = support_data[tuple(sorted(items))]
            support_antecedent = support_data.get(antecedent, 0)
            support_consequent = support_data.get(consequent, 0)

            if support_antecedent == 0 or support_consequent == 0:
                continue

            confidence = support_itemset / support_antecedent
            lift = confidence / support_consequent

            rules.append((antecedent, consequent, support_itemset, confidence, lift))

# ===  Display All Rules (with Lift) ===
print("\n=== All Association Rules (with Lift) ===")
for antecedent, consequent, support, confidence, lift in sorted(rules, key=lambda x: (-x[3], -x[4])):
    support_count = support * total_transactions
    is_strong = "Strong" if support_count >= min_support and confidence >= min_confidence else "Non-Strong"
    print(f"{set(antecedent)} → {set(consequent)} "
          f"(Support: {support:.2f}, Confidence: {confidence:.2f}, Lift: {lift:.2f}) [{is_strong}]")

# ===  Display Only Strong Rules ===
print("\n=== Strong Rules Only ===")
found = False
for antecedent, consequent, support, confidence, lift in rules:
    support_count = support * total_transactions
    if support_count >= min_support and confidence >= min_confidence:
        found = True
        print(f"{set(antecedent)} → {set(consequent)} "
              f"(Support: {support:.2f}, Confidence: {confidence:.2f}, Lift: {lift:.2f})")

if not found:
    print("No strong rules found based on thresholds.")

# ===  Visualize Frequent Itemsets Support (Vertical Bar Chart) ===
print("\n=== Visualizing Frequent Itemsets Support ===")

itemsets = []
supports = []

for L in all_frequent_itemsets:
    for itemset, count in L.items():
        label = ', '.join(itemset)  
        itemsets.append(label)
        supports.append(count / total_transactions)

if itemsets:
    plt.figure(figsize=(12, 6))
    plt.bar(itemsets, supports, color='lightgreen', edgecolor='black')
    plt.ylabel('Support Value')
    plt.xlabel('Frequent Itemsets')
    plt.title('Frequent Itemsets Support Visualization')
    plt.xticks(rotation=45, ha='right')  
    plt.tight_layout()
    plt.show()
else:
    print("No frequent itemsets found to visualize.")

