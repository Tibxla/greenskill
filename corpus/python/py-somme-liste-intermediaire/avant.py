def total_volume(count):
    return sum([(sample * 37) % 4096 for sample in range(count)])


print(total_volume(7_000_000))
