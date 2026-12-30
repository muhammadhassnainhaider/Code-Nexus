
import http.cookiejar
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

BASE = "http://localhost:5000"
USERS = 20
REQUESTS = 200


def make_session():
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    body = json.dumps({"email": "sara@ucp.edu.pk", "password": "Password123"}).encode()
    request = urllib.request.Request(BASE + "/api/login", data=body, headers={"Content-Type": "application/json"})
    opener.open(request)
    return opener


def timed_search(opener):
    date = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    start = time.time()
    with opener.open(f"{BASE}/api/search?area=DHA&date={date}&from=07:00&to=10:00&seats=1") as response:
        response.read()
        ok = response.status == 200
    return time.time() - start, ok


def main():
    openers = [make_session() for _ in range(USERS)]
    with ThreadPoolExecutor(max_workers=USERS) as pool:
        results = list(pool.map(lambda i: timed_search(openers[i % USERS]), range(REQUESTS)))
    times = sorted(t for t, ok in results)
    failed = sum(1 for t, ok in results if not ok)
    p95 = times[int(len(times) * 0.95) - 1]
    print(f"{REQUESTS} searches by {USERS} users at once, {failed} failed")
    print(f"average {sum(times) / len(times) * 1000:.0f} ms, 95% under {p95 * 1000:.0f} ms, slowest {times[-1] * 1000:.0f} ms")
    print("NFR1 PASSED" if p95 < 3 else "NFR1 FAILED")


if __name__ == "__main__":
    main()
