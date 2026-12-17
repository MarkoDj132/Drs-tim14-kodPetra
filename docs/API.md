# API (Engine)

Osnovni URL: `http://localhost:5000`. Telo i odgovori su JSON (osim upload-a slika). Datumi: `YYYY-MM-DD`.
Zaštićene rute traže zaglavlje `Authorization: Bearer <access_token>`. Token važi 1 sat.

**Greške** su uvek oblika `{"error": "poruka"}`. Kodovi: 400 neispravni podaci, 401 nije prijavljen / token istekao ili odjavljen,
403 nema prava, 404 ne postoji, 409 konflikt (duplikat), 429 blokiran nalog (3 neuspešne prijave, 15 min).
Na 401 klijent briše token i vodi korisnika na prijavu.

Uloge (`role`): `planinar`, `autor`, `admin`. Admin postoji od prvog pokretanja (`ADMIN_EMAIL` / `ADMIN_PASSWORD` iz `.env`).
Korisnik objekat: `id, first_name, last_name, email, birth_date, gender, country, street, number, role, image, created_at`
(`image` je putanja tipa `/uploads/<fajl>` ili `null`; slika se prikazuje kao `http://localhost:5000` + putanja).

## Autentifikacija (`/api/auth`)
| Metoda i ruta | Telo | Odgovor |
|---|---|---|
| `POST /register` | `first_name, last_name, email, password (min 8), birth_date, gender, country, street, number` | 201 korisnik |
| `POST /login` | `email, password` | `{access_token, user}` |
| `POST /logout` | - | `{message}` (token se stavlja na crnu listu) |
| `GET /me` | - | korisnik |

## Profil (`/api/users`) - prijavljen korisnik
| Metoda i ruta | Telo | Odgovor |
|---|---|---|
| `PUT /me` | bilo koje od: `first_name, last_name, email, birth_date, gender, country, street, number, password` | korisnik |
| `POST /me/image` | `multipart/form-data`, polje `image` (png, jpg, jpeg, gif, webp; max 5 MB) | korisnik |
| `POST /me/role-request` | - (samo `planinar`) | 201 zahtev |
| `GET /me/role-request` | - | poslednji zahtev ili `null` |

Zahtev: `{id, user_id, status: "pending"|"approved"|"rejected", reason, created_at, user}`. `reason` je razlog odbijanja.

## Admin (`/api/admin`) - samo `admin`
| Metoda i ruta | Opis |
|---|---|
| `GET /users` | lista svih korisnika |
| `DELETE /users/<id>` | brisanje naloga (ne sopstvenog) |
| `GET /role-requests?status=pending` | zahtevi (filter `status` opciono) |
| `POST /role-requests/<id>/approve` | odobravanje (korisnik postaje `autor`, dobija imejl) |
| `POST /role-requests/<id>/reject` | telo `{"reason": "..."}` obavezno; korisnik dobija imejl |
| `GET /stats` | `{planinari, autori, staze}` |
| `GET /report` | PDF izveštaj (binarni odgovor, `application/pdf`) - preuzeti kao blob |

## WebSocket (Socket.IO)
```js
import { io } from "socket.io-client";
const socket = io("http://localhost:5000", { auth: { token } });
socket.on("role_request_created", (zahtev) => { /* samo admin: novi zahtev */ });
socket.on("role_request_decided", (zahtev) => { /* korisnik: odobreno/odbijeno */ });
```
Bez ispravnog tokena konekcija se odbija. Konektovati se posle prijave, prekinuti (`socket.disconnect()`) pri odjavi.

## Staze, prelasci, ocene, komentari, omiljene, praćenje, obaveštenja, prognoza
Dopunjuje Član 2 (ista tabela: metoda i ruta, telo, odgovor) i javlja Članu 3 i 4. Događaji za real-time (prelasci praćenih
staza, upozorenja o nevremenu) takođe se ovde dokumentuju (naziv događaja + oblik poruke).
