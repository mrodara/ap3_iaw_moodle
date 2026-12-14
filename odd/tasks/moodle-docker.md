# Local Moodle Docker
Prepare a local Moodle web installer using Moodle HQ's image and official source.
Runtime verification requires a running Docker engine.

## Specs
S1: "quiero que generes un proyecto completo docker que permita levantar desde la imagen oficial de moodle un curso"
S2: "necesito que me lo dejes preparado para lanzar el instalador y poder empezar a trabajar"
S3: "crealo como un repo git de momento en local y luego más adelante te generaré la url remota del repo."

## Tasks
T1 | S1-S3 | inline: implement local stack, guide and Git repository | done | commit: 04e5d29
T2 | S1-S2 | independent verifier: validate configuration and installer readiness | done | commit: 04e5d29 (implementation); closure commit recorded in Git history

## Log
L7: Independent verifier mxni7fhe-2-f87n PASS for S1-S3, commit 04e5d29: config/runtime tests exit 0; three services running, database healthy; PHP 8.3.37 required extensions present; installer HTTP 200. No blockers. Full installation/course creation intentionally not executed to preserve the requested installer handoff. Runtime secrets were never displayed; direct sensitive-path verification was denied and not bypassed. Final changes only document test invocation and close tracking. Rollback boundary: this local Docker stack and its project files; preserve .env and named volumes. Do not delete volumes. Risk: item 5 (Docker environment/dependencies), independently verified.
L6: Build/start job-1 exited 0. Config and runtime checks exited 0: HTTP 200 installer form; PHP pgsql SELECT 1; directories writable; max_input_vars=5000. Initial test wrongly assumed PDO; corrected to Moodle native pgsql and passed. T1 complete; T2 independent verification started. Risk: item 5 (Docker environment/dependencies). Installation and course creation intentionally left to user.
L1: quiero que generes un proyecto completo docker que permita levantar desde la imagen oficial de moodle un curso, necesito que me lo dejes preparado para lanzar el instalador y poder empezar a trabajar, crealo como un repo git de momento en local y luego más adelante te generaré la url remota del repo.
L3: ya tienes generado el .env continua con las pruebas de funcionamiento antes de servirmelo para que pueda empezar con el
L5: Created Dockerfile using previously researched official image/source checksum, README, Git/build secret exclusions. Build and startup job-1 running; no successful runtime evidence yet. Explorer completed without substantive findings; not retried.
L4: Docker engine now responds (29.10.1). Compose validates with existing .env without exposing credentials. Initial config test failed because it required absent .env.example; test now uses the authorized .env. Dockerfile remains absent; build/installer verification pending.
L2: Docker CLI and Compose available; Docker engine socket unavailable. No runtime build or browser proof possible until the engine starts. Risk: item 5 (new Docker environment and dependencies).
