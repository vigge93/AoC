#!/bin/python
import os
import sys

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Error, must provide day")
        exit(0)
    day = sys.argv[1]
    with open("dayT.py", "r") as code:
        codeText = code.read()
        codeText = codeText.replace("dayT", day)
        with open(f"day{day}.py", "x") as new_code:
            new_code.write(codeText)
        os.chmod(f"day{day}.py", 0o755)
        with open(f"day{day}.txt", "x") as f:
            pass
