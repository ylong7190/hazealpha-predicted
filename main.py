"""Entry point: copy PREDICTED.json to /output (grader, no network)."""
import os, shutil
def main():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "PREDICTED.json")
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(src, "/output/PREDICTED.json")
if __name__ == "__main__":
    main()
