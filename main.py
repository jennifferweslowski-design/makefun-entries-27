import os

LINE = (
    "I'm at 3%, so choose wisely: your boarding pass, or one last "
    "scroll to confirm that yes, everyone you know is still on holiday."
)

assert 1 <= len(LINE) <= 140 and "\n" not in LINE


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
        fh.write(LINE)


if __name__ == "__main__":
    main()
