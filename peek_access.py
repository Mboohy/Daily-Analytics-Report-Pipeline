import json, sys, requests

cfg = json.load(open("config.json"))
name = sys.argv[1] if len(sys.argv) > 1 else "ibnmalek"
p = next(x for x in cfg["platforms"] if x["title"] == name)
base, key = p["supabase_url"], p["supabase_anon_key"]

r = requests.post(f"{base}/auth/v1/token?grant_type=password",
                  headers={"apikey": key},
                  json={"email": cfg["email"], "password": cfg["password"]}, timeout=60)
r.raise_for_status()
H = {"apikey": key, "Authorization": f"Bearer {r.json()['access_token']}"}

# 1) كل الجداول/الـ views اللي الـ API بيعرضها للحساب
spec = requests.get(f"{base}/rest/v1/", headers=H, timeout=60).json()
tables = ["analytics_profiles", "analytics_payments", "view_payments_with_profiles",
          "profiles", "payments", "invoices", "user_roles", "app_roles",
          "mfa_exemptions", "users", "cohorts", "learning_paths", "courses"]
print(f"[{name}] exposed objects: {len(tables)}\n")

# 2) جرّب القراءة من كل واحد
for t in tables:
    resp = requests.get(f"{base}/rest/v1/{t}", headers=H,
                        params={"select": "*", "limit": 1}, timeout=60)
    if resp.status_code == 200:
        rows = resp.json()
        cols = sorted(rows[0].keys()) if rows else "(empty / no rows visible)"
        flag = ""
        if isinstance(cols, list) and any("provider" in c or "auth" in c for c in cols):
            flag = "  <<< provider/auth column!"
        print(f"OK   {t}: {cols}{flag}")
    else:
        print(f"DENY {t}: HTTP {resp.status_code}")

# 3) جرّب سكيما auth مباشرة
resp = requests.get(f"{base}/rest/v1/users", headers={**H, "Accept-Profile": "auth"},
                    params={"select": "*", "limit": 1}, timeout=60)
print(f"\nauth.users via API: HTTP {resp.status_code}")
