allowed = list(range(0, 192, 3))
matches = 0
for event in range(5_000_000):
    category = event % 401
    if category in allowed:
        matches += 1
print(matches)
