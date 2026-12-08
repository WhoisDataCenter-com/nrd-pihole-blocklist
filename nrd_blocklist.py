#!/usr/bin/env python3
"""Build a Pi-hole / hosts-style blocklist from WHOIS Data Center newly registered domains (NRD).

Needs a paid API key: https://app.whoisdatacenter.com/sign-up
Usage:
  export WDC_API_KEY=YOUR_API_KEY
  python3 nrd_blocklist.py --days 3 --out nrd-blocklist.txt
"""
import argparse, csv, datetime as dt, io, os, sys, urllib.parse, urllib.request, zipfile

_opener = urllib.request.build_opener()
_opener.addheaders = [("User-Agent", "wdc-nrd-pihole-blocklist/0.1")]
urllib.request.install_opener(_opener)

API = "https://api.whoisdatacenter.com/v4/download/nrd"


def fetch_day(api_key, day):
    url = API + "?" + urllib.parse.urlencode({"apiKey": api_key, "date": day})
    with urllib.request.urlopen(url, timeout=120) as r:
        blob = r.read()
    domains = []
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for name in z.namelist():
            with z.open(name) as f:
                for row in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8", errors="replace")):
                    d = (row.get("domain_name") or "").strip().lower()
                    if d:
                        domains.append(d)
    return domains


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--api-key", default=os.environ.get("WDC_API_KEY"), help="API key (or env WDC_API_KEY)")
    p.add_argument("--days", type=int, default=1, help="how many past days to include (default 1 = yesterday)")
    p.add_argument("--out", default="nrd-blocklist.txt")
    p.add_argument("--format", choices=["domains", "hosts"], default="domains",
                   help="domains = one domain per line (Pi-hole adlist); hosts = '0.0.0.0 domain'")
    a = p.parse_args()
    if not a.api_key:
        sys.exit("Set --api-key or WDC_API_KEY")
    today = dt.datetime.now(dt.timezone.utc).date()
    seen = set()
    for i in range(1, a.days + 1):
        day = (today - dt.timedelta(days=i)).isoformat()
        try:
            got = fetch_day(a.api_key, day)
        except Exception as e:  # keep going if one day is missing
            print(f"{day}: skipped ({e})", file=sys.stderr)
            continue
        print(f"{day}: {len(got)} domains")
        seen.update(got)
    with open(a.out, "w") as f:
        f.write(f"# WHOIS Data Center NRD blocklist, generated {dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')}\n")
        for d in sorted(seen):
            f.write((f"0.0.0.0 {d}" if a.format == "hosts" else d) + "\n")
    print(f"wrote {len(seen)} domains to {a.out}")


if __name__ == "__main__":
    main()
