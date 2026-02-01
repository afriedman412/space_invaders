import curses
from app.run import run


def main() -> None:
    curses.wrapper(run)


if __name__ == "__main__":
    main()
