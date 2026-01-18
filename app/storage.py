import os

SEED_PATH = "/data/seed.txt"

def save_seed(seed: str):
    with open(SEED_PATH, "w") as f:
        f.write(seed)

def load_seed():
    if not os.path.exists(SEED_PATH):
        return None
    with open(SEED_PATH, "r") as f:
        return f.read().strip()
