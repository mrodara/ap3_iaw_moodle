# Local Moodle

A local Moodle web installer using the Moodle HQ PHP/Apache image, PostgreSQL and persistent Docker volumes. This is a development environment, not a production deployment.

## Start

Requirements: Docker with Compose and a local `.env` defining `DB_PASSWORD` (optionally `MOODLE_PORT`, default `8080`). Keep `.env` private; Compose reads it automatically.

```sh
docker compose up -d --build
sh tests/check-config.sh
python3 tests/check-runtime.py
```

Open http://localhost:8080 (or your configured port). Complete the web installer:

| Installer field | Value |
| --- | --- |
| Moodle directory | `/var/www/html` |
| Data directory | `/var/moodledata` |
| Database driver | PostgreSQL (`pgsql`) |
| Database host | `db` |
| Database name | `moodle` |
| Database user | `moodle` |
| Database password | Your `.env` `DB_PASSWORD` value |
| Database port | `5432` |
| Table prefix | `mdl_` |

Create your administrator account in the installer. Then create a course through **Site administration → Courses → Add a new course**. No course or administrator is created automatically.

## Operations

```sh
docker compose ps
docker compose logs --tail=80 moodle db cron
docker compose stop
docker compose start
```

Cron runs every minute once installation creates `config.php`. Database, source/configuration and uploaded files persist in named volumes. Do not run `docker compose down -v`: it deletes that data. Changing the password in `.env` does not change an already initialized database password.

The web port is bound to this machine only; the database is not published. Use `localhost` consistently during installation. A future remote deployment needs HTTPS and a separate security/backup plan.

The source volume is initialized on first start: rebuilding the image alone is not an upgrade procedure for an existing installation.
