from hashlib import sha256


def records(count):
    for index in range(count):
        yield f"{index},{index % 997}\n"


def render(count):
    return "".join(records(count))


print(sha256(render(1_800_000).encode("ascii")).hexdigest())
