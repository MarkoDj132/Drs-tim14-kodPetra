# Platforma za razmenu planinarskih staza i uspona (DRS 2026/2027)

## Struktura
    client/                 React (Vite) aplikacija
    engine/                 Flask Engine
      app/
        config.py           konfiguracija (environment promenljive)
        extensions.py       db, jwt, redis
        models.py           svi SQLAlchemy modeli
        utils.py            error(), roles_required()
        routes/             jedan blueprint po oblasti (vidi vlasnika u zaglavlju fajla)
      workers/              zasebni procesi (email, pdf, weather)
      uploads/              slike (lokalno)
    docker-compose.dev.yml  MySQL + Redis za lokalni razvoj

## Pokretanje (Windows PowerShell)
    docker compose -f docker-compose.dev.yml up -d
    cd engine
    copy .env.example .env
    python -m pipenv install
    python -m pipenv run python run.py

Novi blueprint se registruje u `engine/app/__init__.py`.
