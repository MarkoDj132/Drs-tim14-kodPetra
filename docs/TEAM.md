# Uputstvo za tim

## Pokretanje (backend)
Vidi `README.md`. Ukratko: `docker compose -f docker-compose.dev.yml up -d`, pa iz `engine/`:
`copy .env.example .env`, `python -m pipenv install`, `python -m pipenv run python run.py`.
Prvo pokretanje pravi sve tabele i admin nalog. U PowerShell-u 5 nema `&&`; komande se pokreću jedna po jedna.

## Pravila rada
- Svako radi samo svoje fajlove (vlasnik piše u zaglavlju svakog fajla u `routes/` i `workers/`). Rad na grani
  (`clan1-...`, `clan2-...`), pa merge u `main`. Pre rada: `git pull`.
- Zajednički fajlovi (`models.py`, `app/__init__.py`, `extensions.py`, `config.py`, `Pipfile`): menjati što manje i javiti timu.
- **Izmena modela:** `create_all` pravi samo nove tabele, ne menja postojeće. Posle izmene kolone:
  `docker compose -f docker-compose.dev.yml down -v`, pa `up -d` (briše lokalne podatke, admin se pravi ponovo).
- Novi paket: `python -m pipenv install <paket>`, pa komitovati i `Pipfile` i `Pipfile.lock`.
- Nikad ne komitovati `.env`. Svako kopira `.env.example` u `.env`.

## Gotovi pomoćnici (Engine)
- `app/utils.py`: `error(poruka, kod)`, `roles_required("autor")` (uloga se čita iz baze), `current_user()`, `save_image(file)`
  (čuva sliku u `uploads/`, vraća ime fajla; na klijentu je dostupna na `/uploads/<ime>`).
- `app/mail.py`: `send_email(to, subject, body)` - ne blokira zahtev, šalje zaseban proces.
- `app/realtime.py`: `emit_to_user(user_id, "događaj", {...})`, `emit_to_admins(...)`; iz zasebnog procesa
  (worker): `worker_emitter().emit("događaj", {...}, to="user:%d" % user_id)`.
- Redis klijent: `from app.extensions import redis_client` (odgovori su stringovi).

## Redis ključevi (da se ne sudaramo)
- Član 1: `login_fail:<email>`, `blacklist:<jti>`, `email_queue`.
- Član 2 predlog prefiksa: `weather:<lat>:<lon>`, `weather_backup:<lat>:<lon>`, `breaker:weather`,
  `alert:<trail_id>:<događaj>`, `cache:top_trails`, `cache:top_authors`.

## Za Člana 4 (Docker)
- Engine se konfiguriše samo preko environment promenljivih (`engine/.env.example`): `DATABASE_URL`, `REDIS_URL`,
  `JWT_SECRET_KEY`, `CLIENT_URL` (CORS), `ADMIN_*`, `SMTP_*`, opciono `UPLOAD_FOLDER`.
- Pokretanje Engine-a u kontejneru: `gunicorn --worker-class gthread --threads 100 -w 1 -b 0.0.0.0:5000 "app:create_app()"`
  (mora `-w 1` zbog WebSocket-a; `run.py` je samo za lokalni razvoj).
- Zasebni servisi sa istim image-om: imejl worker `python -m workers.email_worker`;
  weather worker (Član 2) kad bude gotov.
- `uploads/` treba volume. Engine pri startu čeka bazu (do ~30 s), ali `depends_on` sa healthcheck-om je bolje.
- Redis URL u kontejneru je `redis://redis:6379/0`, baza `mysql+pymysql://root:<lozinka>@mysql:3306/planinarenje`.

## Klijent
Framework (React ili Angular) biraju Član 3 i Član 4 zajedno i inicijalizuju projekat u `client/`. Spisak ruta i
WebSocket događaja je u `docs/API.md`.
