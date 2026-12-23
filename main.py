import os

LINE = (
    "I stopped between 7 and 8 because Gary pressed every button, "
    "sighed like I chose this job, and I needed a minute to decide "
    "which of us was going down."
)

assert 1 <= len(LINE) <= 160 and "\n" not in LINE


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(LINE)


if __name__ == "__main__":
    main()
