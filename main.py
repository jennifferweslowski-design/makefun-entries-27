import os

LINE = (
    "He's single, buys kale like a man with plans, then lets it liquefy "
    "behind three mustards and one brave egg; swipe right — someone in "
    "this house should commit to a vegetable."
)

assert 1 <= len(LINE) <= 200 and "\n" not in LINE


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(LINE)


if __name__ == "__main__":
    main()
