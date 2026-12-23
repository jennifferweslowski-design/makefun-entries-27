import os

LINE = (
    "It's 3pm, I'm empty, and you've refilled the water bottle twice. "
    "I held your morning together; the least you can do is put "
    "something warm in me."
)

assert 1 <= len(LINE) <= 160 and "\n" not in LINE


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(LINE)


if __name__ == "__main__":
    main()
