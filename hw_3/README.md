# Mini projekat 3: Testiran i obezbijeđen API

Ovaj projekat implementira jednostavan, testiran i bezbjednosno provjeren FastAPI servis u okviru foldera `hw_3`.

## Endpointi

1. `GET /health` — vraća status servisa (`{"status": "ok"}`).
2. `POST /calculate-discount` — računa konačnu cijenu nakon primjene popusta i opcionog VIP bonusa (+5%, maksimalno 100%). Validira ulaze (`price > 0`, `0 <= discount_percent <= 100`).
3. `GET /items/{item_id}` — vraća podatke o stavci za zadati `item_id` (`>= 1`) i opcioni query parametar `q` (maksimalno 50 karaktera).

## Pokretanje i testiranje lokalno

```bash
cd hw_3
pip install -r requirements.txt

# Pokretanje API-ja
uvicorn app.main:app --reload

# Linting, provjera tipova i testovi
ruff check .
mypy .
pytest -v

# Bezbjednosna provjera
bandit -r app/
pip-audit
```

## Rezultati bezbjednosne provjere

- **Bandit (`bandit -r app/`)**: `No issues identified.` (0 nalaza).
- **pip-audit (`pip-audit`)**: `No known vulnerabilities found` (0 ranjivosti u zavisnostima).
- **GitHub Actions CI**: Workflow [`.github/workflows/hw_3_ci.yml`](../.github/workflows/hw_3_ci.yml) automatski pokreće `ruff`, `mypy` i `pytest` pri svakom `push` i `pull_request` događaju.

## Rizici i mjere njihovog smanjenja

1. **Neispravni ili zlonamjerni ulazni podaci (Input Validation / Injection)**
   - *Rizik*: Slanje negativnih cijena, ekstremno velikih brojeva, nevalidnih tipova ili predugačkih stringova može dovesti do pogrešnih proračuna ili opterećenja servisa.
   - *Mjera smanjenja*: Korišćenje Pydantic modela (`DiscountRequest`) i FastAPI `Path`/`Query` ograničenja (`gt=0`, `le=1_000_000`, `ge=0`, `le=100`, `max_length=50`) koja automatski odbijaju nevalidne zahtjeve sa HTTP 422 statusom.

2. **Ranjivosti u zavisnostima trećih strana (Supply Chain / Known CVEs)**
   - *Rizik*: Korišćenje zastarjelih paketa sa poznatim bezbjednosnim propustima može ugroziti aplikaciju.
   - *Mjera smanjenja*: Redovno pokretanje `pip-audit` alata za detekciju poznatih CVE ranjivosti i održavanje minimalnog skupa zavisnosti u `requirements.txt`.

3. **Nedostatak kontrole pristupa i ograničenja broja zahtjeva (DoS / Brute-force)**
   - *Rizik*: Javno dostupan API bez autentifikacije i rate-limitinga može biti izložen prekomjernom broju zahtjeva (DoS) ili neovlašćenom korišćenju.
   - *Mjera smanjenja*: U produkcijskom okruženju potrebno je dodati autentifikaciju (npr. API ključ ili OAuth2/JWT) i rate-limiting na nivou API gateway-a ili middleware-a (npr. `slowapi` ili Nginx).
