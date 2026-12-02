
"""Demonstrates package-relative imports"""

from .numbers import double

def main() -> None:
    print(f"double(21)={double(21)}")

if __name__=="__main__":
    main()
