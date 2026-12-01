import json, sys, requests

cfg = json.load(open("config.json"))
name = sys.argv[1] if len(sys.argv) > 1 else "ibnmalek"
table = sys.argv[2] if len(sys.argv) > 2 else cfg.get("table", "profiles")
p = next(x for x in cfg["platforms"] if x["title"] == name)

r = requests.post(
    f"{p['supabase_url']}/auth/v1/token?grant_type=password",
    headers={"apikey": p["supabase_anon_key"]},
    json={"email": cfg["email"], "password": cfg["password"]},
    timeout=60,
)
r.raise_for_status()
token = r.json()["access_token"]

r = requests.get(
    f"{p['supabase_url']}/rest/v1/{table}",
    headers={"apikey": p["supabase_anon_key"], "Authorization": f"Bearer {token}"},
    params={"select": "*", "limit": 1, "order": "created_at.desc"},
    timeout=60,
)
rows = r.json()
print("HTTP", r.status_code)
if isinstance(rows, list) and rows:
    print(sorted(rows[0].keys()))
else:
    print(rows)
