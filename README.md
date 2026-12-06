# NRD Pi-hole Blocklist

Turn WHOIS Data Center's daily **newly registered domains (NRD)** feed into a blocklist for Pi-hole, AdGuard Home, or any hosts-file based blocker. Brand-new domains are a common home for phishing and malware.

## Requirements
- Python 3.8+ (standard library only)
- A paid API key from https://app.whoisdatacenter.com/sign-up (the NRD download is not part of the Basic plan)

## Quick start
```bash
export WDC_API_KEY=YOUR_API_KEY
python3 nrd_blocklist.py --days 3 --out nrd-blocklist.txt
```
Options: `--days N` (past days, default 1), `--format domains|hosts`, `--out FILE`.

## Pi-hole
1. Run the script daily (cron): `0 6 * * * WDC_API_KEY=YOUR_API_KEY python3 /opt/nrd/nrd_blocklist.py --days 3 --out /var/www/html/nrd.txt`
2. Serve the file over HTTP (or any URL Pi-hole can reach).
3. Pi-hole Admin → Adlists → add the URL → `pihole -g`.

## API used
`GET https://api.whoisdatacenter.com/v4/download/nrd?apiKey=YOUR_API_KEY&date=YYYY-MM-DD` — a zip with a CSV; the script reads the `domain_name` column.

Each daily download uses API credits from your plan.

## Notes
- Blocking all new domains can break legitimate sites. Start with `--days 1` and review the log.
- Docs: https://whoisdatacenter.com/api-documentation/
