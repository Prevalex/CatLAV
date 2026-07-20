"""Safe application entry point: show the configured suppliers."""

from .settings import catlav


def main() -> int:
    print("Configured CatLAV suppliers:")
    for supplier in catlav.suppliers:
        print(f"- {supplier}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

