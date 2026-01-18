from datetime import datetime
from totp_utils import generate_totp
from storage import load_seed

LOG_FILE = "/cron/last_code.txt"

seed = load_seed()
if seed:
    code = generate_totp(seed)
    with open(LOG_FILE, "a") as f:
        f.write(f"{datetime.utcnow().isoformat()} UTC - {code}\n")
