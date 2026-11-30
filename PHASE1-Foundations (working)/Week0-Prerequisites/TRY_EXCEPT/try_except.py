def parse_age(text):
    age = int(text)
    if age < 0:
        raise ValueError("age cannot be negative")
    return age


def load_ages(items):
    results = []
    for item in items:
        try:
            age = parse_age(item)
            results.append(age)
            print(f"ok: {item} -> {age}")
        except ValueError as error:
            print(f"skipped {item!r}: {error}")
        finally:
            print("checked one item")
    return results


ages = load_ages(["25", "abc", "-4", "40"])
print("final:", ages)