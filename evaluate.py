import time
from agent import ask

GOLDEN = [
    ("Which 5 products generated the most revenue?", ["laptop pro 14", "2599.98"]),
    ("Which products have fewer than 5 units in stock?", ["standing desk", "wireless mouse", "wireless headphones"]),
    ("Which product category generated the most revenue?", ["electronics", "7099.87"]),
    ("What is the total revenue across all orders?", ["9699.69"]),
    ("What is the total revenue from Delivered orders only?", ["7509.78"]),
    ("Which customer generated the most revenue?", ["aarav shah", "3079.96"]),
    ("How many orders are there by status?", ["delivered", "7", "shipped", "2", "pending", "1"]),
    ("What is the average value of a Delivered order?", ["1072.83"]),
    ("Which city generated the most revenue?", ["new york", "3079.96"]),
    ("Which is the best company?", [("no company", "no \"company\"", "can't tell which company"), ("proxy", "if you meant", "let me know")]),
]

def normalize(text):
    return text.lower().replace("$", "").replace(",", "")

def main():
    passed = 0
    total_seconds = 0.0
    for i, (question, expected) in enumerate(GOLDEN, start=1):
        start = time.time()
        answer = ask(question)
        seconds = time.time() - start
        total_seconds += seconds
        checked = normalize(answer)
        ok = all(any(x in checked for x in item) if isinstance(item, tuple) else item in checked for item in expected)
        passed += ok
        print(f"Q{i}: {'PASS' if ok else 'FAIL'} ({seconds:.1f}s) {question}")
        if not ok:
            print("  Expected:", expected)
            print("  Answer:", answer[:500])
    print(f"\nScore: {passed}/{len(GOLDEN)}")
    print(f"Average latency: {total_seconds / len(GOLDEN):.1f}s per question")

if __name__ == "__main__":
    main()
