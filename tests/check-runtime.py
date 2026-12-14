#!/usr/bin/env python3
"""Check the public installer and PHP-to-database connectivity without logging secrets."""
import json
from pathlib import Path
import subprocess
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def compose(*args, **kwargs):
    return subprocess.run(
        ["docker", "compose", *args], cwd=ROOT, check=True,
        capture_output=True, text=True, **kwargs
    ).stdout


config = json.loads(compose("config", "--format", "json"))
port = config["services"]["moodle"]["ports"][0]["published"]
with urllib.request.urlopen(f"http://127.0.0.1:{port}/install.php", timeout=30) as response:
    page = response.read().decode()
    assert response.status == 200
    assert "moodle" in page.lower() and "<form" in page.lower(), "Installer form missing"
    assert "Fatal error" not in page and "Uncaught" not in page, "PHP error in installer"
print("PASS: HTTP 200 and Moodle installer form")

password = config["services"]["db"]["environment"]["POSTGRES_PASSWORD"]
php = r'''
$password = json_decode(stream_get_contents(STDIN), true);
try {
    $escaped = str_replace(['\\\\', "'"], ['\\\\\\\\', "\\'"], $password);
    $db = @pg_connect("host=db port=5432 dbname=moodle user=moodle password='" . $escaped . "'");
    if (!$db || pg_fetch_result(pg_query($db, 'SELECT 1'), 0, 0) != 1) { exit(1); }
    foreach (['/var/www/html', '/var/moodledata'] as $path) {
        if (!is_writable($path)) { fwrite(STDERR, "Directory not writable\n"); exit(1); }
    }
    if ((int)ini_get('max_input_vars') < 5000) { exit(1); }
    echo "PASS: PHP PostgreSQL connection, writable directories and input limit\n";
} catch (Throwable $e) {
    fwrite(STDERR, "PHP database connection failed (details suppressed)\n"); exit(1);
}
'''
result = compose("exec", "-T", "--user", "www-data", "moodle", "php", "-r", php,
                 input=json.dumps(password))
print(result, end="")
