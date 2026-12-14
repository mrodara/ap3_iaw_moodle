#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
docker compose config --format json | python3 -c '
import json, sys
c = json.load(sys.stdin)
s = c["services"]
assert set(s) == {"db", "moodle", "cron"}
assert not s["db"].get("ports"), "Database must stay private"
p = s["moodle"]["ports"][0]
assert p["host_ip"] == "127.0.0.1" and p["target"] == 80
assert s["moodle"]["depends_on"]["db"]["condition"] == "service_healthy"
assert s["db"]["environment"]["POSTGRES_DB"] == "moodle"
for service in ("moodle", "cron"):
    targets = {v["target"] for v in s[service]["volumes"]}
    assert {"/var/www/html", "/var/moodledata"} <= targets
assert s["cron"]["user"] == "www-data"
assert "moodledata" in c["volumes"] and "dbdata" in c["volumes"]
print("PASS: local binding, private database, readiness and persistent volumes")
'
