"""
seed_users.py
Sends 100+ fake users to POST localhost:8000/api/auth/onboard

Each user payload:
  {
    "first_name": str,
    "last_name":  str,
    "email":      str,
    "total_interview_mins": int
  }
"""

import asyncio
import random
import string
import httpx

# ─── Config ───────────────────────────────────────────────────────────────────
BASE_URL        = "http://localhost:8000"
ENDPOINT        = "/api/auth/onboard"
TOTAL_USERS     = 5000         # bump this freely
CONCURRENCY     = 200          # parallel requests at a time
TIMEOUT_SECONDS = 10
# ──────────────────────────────────────────────────────────────────────────────

FIRST_NAMES = [
    "Aarav", "Ananya", "Arjun", "Bhavna", "Chetan", "Deepika", "Eshan",
    "Fatima", "Gaurav", "Harini", "Ishaan", "Jaya", "Kabir", "Lakshmi",
    "Manav", "Neha", "Om", "Priya", "Rahul", "Sanya", "Tarun", "Uma",
    "Vikram", "Wren", "Xander", "Yash", "Zara", "Aditya", "Bharat",
    "Chhaya", "Dev", "Ekta", "Farhan", "Geeta", "Harsh", "Isha",
    "Jay", "Kavya", "Lalit", "Meera", "Nikhil", "Ojas", "Pallavi",
    "Qusai", "Ritika", "Siddharth", "Tara", "Uday", "Vani", "Zoha",
]

LAST_NAMES = [
    "Sharma", "Verma", "Patel", "Singh", "Kumar", "Gupta", "Mehta",
    "Joshi", "Nair", "Iyer", "Reddy", "Pillai", "Bose", "Das",
    "Chatterjee", "Mukherjee", "Agarwal", "Kapoor", "Malhotra", "Rao",
    "Tiwari", "Srivastava", "Pandey", "Mishra", "Shukla", "Dubey",
    "Chauhan", "Rajput", "Saxena", "Chaudhary",
]

DOMAINS = [
    "gmail.com", "yahoo.com", "outlook.com", "hotmail.com",
    "protonmail.com", "icloud.com", "zoho.com",
]


def random_suffix(n: int = 4) -> str:
    return "".join(random.choices(string.digits, k=n))


def generate_user(index: int) -> dict:
    first = random.choice(FIRST_NAMES)
    last  = random.choice(LAST_NAMES)
    domain = random.choice(DOMAINS)
    suffix = random_suffix()
    email  = f"{first.lower()}.{last.lower()}{suffix}@{domain}"
    total_interview_mins = random.randint(0, 480)  # 0 – 8 hours

    return {
        "first_name":            first,
        "last_name":             last,
        "email":                 email,
        "total_interview_mins":  total_interview_mins,
    }


async def post_user(
    client: httpx.AsyncClient,
    semaphore: asyncio.Semaphore,
    index: int,
    user: dict,
) -> dict:
    async with semaphore:
        url = f"{BASE_URL}{ENDPOINT}"
        try:
            resp = await client.post(url, json=user, timeout=TIMEOUT_SECONDS)
            status = resp.status_code
            ok     = 200 <= status < 300
            return {"index": index, "email": user["email"], "status": status, "ok": ok}
        except httpx.ConnectError:
            return {"index": index, "email": user["email"], "status": "CONNECTION_ERROR", "ok": False}
        except httpx.TimeoutException:
            return {"index": index, "email": user["email"], "status": "TIMEOUT", "ok": False}
        except Exception as exc:
            return {"index": index, "email": user["email"], "status": str(exc), "ok": False}


async def main() -> None:
    users     = [generate_user(i) for i in range(TOTAL_USERS)]
    semaphore = asyncio.Semaphore(CONCURRENCY)

    print(f"🚀  Seeding {TOTAL_USERS} users → {BASE_URL}{ENDPOINT}")
    print(f"    Concurrency : {CONCURRENCY}")
    print("-" * 55)

    async with httpx.AsyncClient() as client:
        tasks = [
            post_user(client, semaphore, i, user)
            for i, user in enumerate(users)
        ]
        results = await asyncio.gather(*tasks)

    # ── Summary ───────────────────────────────────────────────────────────────
    success = [r for r in results if r["ok"]]
    failed  = [r for r in results if not r["ok"]]

    print(f"\n✅  Success : {len(success)}/{TOTAL_USERS}")
    print(f"❌  Failed  : {len(failed)}/{TOTAL_USERS}")

    if failed:
        print("\nFailed requests:")
        for r in failed:
            print(f"  [{r['index']:>3}] {r['email']}  →  {r['status']}")

    print("\nDone.")


if __name__ == "__main__":
    asyncio.run(main())