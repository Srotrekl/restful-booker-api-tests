# Kompletní průvodce testováním API

Krok za krokem jak otestovat Restful Booker API ze všech stran.

---

## 0. Příprava prostředí

```bash
git clone https://github.com/Srotrekl/restful-booker-api-tests.git
cd restful-booker-api-tests

# Virtuální prostředí (doporučeno)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# Instalace
pip install -r requirements.txt
```

Ověření:
```bash
pytest --co    # Vypíše seznam testů BEZ spuštění
```

Měl bys vidět **~48 testů**.

---

## 1. Základní spuštění testů

### Všechny testy
```bash
pytest -v
```

### Jeden konkrétní soubor
```bash
pytest tests/test_auth.py -v
pytest tests/test_booking_create.py -v
pytest tests/test_booking_read.py -v
pytest tests/test_booking_update.py -v
pytest tests/test_booking_delete.py -v
pytest tests/test_health.py -v
```

### Jeden konkrétní test
```bash
pytest tests/test_auth.py::TestAuthentication::test_auth_valid_credentials -v
```

---

## 2. Testování podle kategorií (markery)

```bash
# Smoke — kritické API cesty (~8 testů, rychlé)
pytest -m smoke -v

# Regression — plná regresní sada
pytest -m regression -v

# Negative — nevalidní vstupy, chybové odpovědi
pytest -m negative -v

# Edge case — hraniční podmínky
pytest -m edge_case -v

# Kombinace
pytest -m "smoke or negative" -v
pytest -m "not edge_case" -v
```

---

## 3. Data-driven testy

### Auth testy z JSON
```bash
pytest tests/test_auth_data_driven.py -v
```
Data: `tests/fixtures/test-data.json` — 6 scénářů autentizace

### Booking create testy z JSON + CSV
```bash
pytest tests/test_booking_create_data_driven.py -v
```
Data:
- `test-data.json` — 3 validní booking scénáře
- `test-data.csv` — 4 scénáře vytvoření bookingu

**Tip:** Přidat nový scénář = přidat řádek do JSON/CSV. Žádný kód navíc.

---

## 4. Testování po vrstvách API

### 4.1 Health Check
```bash
pytest tests/test_health.py -v
```
Co testuje:
- `GET /ping` vrací 201
- Response body obsahuje "Created"

### 4.2 Autentizace
```bash
pytest tests/test_auth.py tests/test_auth_data_driven.py -v
```
Co testuje:
- Validní credentials → vrátí token
- Špatné heslo → "Bad credentials"
- Prázdný username/password
- Neexistující uživatel

### 4.3 CRUD operace — Create
```bash
pytest tests/test_booking_create.py tests/test_booking_create_data_driven.py -v
```
Co testuje:
- Vytvoření bookingu s plným payloadem
- Response body odpovídá odeslanému payloadu
- Bez volitelného pole `additionalneeds`
- Chybějící povinné pole → error
- Špatný typ dat (string místo int v `totalprice`)
- Edge cases: dlouhé jméno, záporná cena, checkout před checkin

### 4.4 CRUD operace — Read
```bash
pytest tests/test_booking_read.py -v
```
Co testuje:
- `GET /booking` vrátí seznam ID
- `GET /booking/{id}` vrátí správná data
- Filtrování podle `firstname`, `lastname`, `checkin`, `checkout`
- Neexistující ID → 404
- Nevalidní ID (string) → 4xx

### 4.5 CRUD operace — Update (PUT + PATCH)
```bash
pytest tests/test_booking_update.py -v
```
Co testuje:
- `PUT` — kompletní update všech polí
- `PUT` bez autentizace → 403
- `PUT` na neexistující booking → 404/405
- `PUT` s chybějícím povinným polem
- `PATCH` — partial update (jen některá pole)
- `PATCH` bez autentizace → 403
- `PATCH` s prázdným firstname (edge case)

### 4.6 CRUD operace — Delete
```bash
pytest tests/test_booking_delete.py -v
```
Co testuje:
- `DELETE` s platným tokenem → 201
- Po DELETE je `GET` → 404
- `DELETE` bez tokenu → 403
- `DELETE` s neplatným tokenem → 403
- `DELETE` neexistujícího bookingu → 404/405
- Double DELETE → 404/405 na druhý pokus

---

## 5. Paralelní spuštění

```bash
# Auto-detekce workerů
pytest -n auto -v

# Konkrétní počet
pytest -n 4 -v
```

---

## 6. Allure Reporting

```bash
# Všechno najednou
make report

# Nebo krok po kroku:
pytest --alluredir=allure-results -v    # Sbírej výsledky
allure generate allure-results -o allure-report --clean   # Generuj report
allure open allure-report               # Otevři v prohlížeči
```

---

## 7. Docker

```bash
# Všechny testy
make docker-test

# Jen smoke
make docker-test-smoke

# CI režim
make docker-test-ci
```

---

## 8. Linting

```bash
# Zkontroluj kód
ruff check .

# Automaticky oprav
ruff check . --fix

# Zkontroluj formátování
ruff format --check .

# Zformátuj
ruff format .
```

---

## 9. Makefile — přehled příkazů

```bash
make help    # Zobrazí všechny příkazy
```

| Příkaz | Co dělá |
|---|---|
| `make install` | Nainstaluje závislosti |
| `make test` | Všechny testy |
| `make test-smoke` | Smoke testy |
| `make test-regression` | Regression testy |
| `make test-negative` | Negative testy |
| `make test-edge` | Edge case testy |
| `make test-parallel` | Paralelní běh |
| `make test-allure` | Testy s Allure kolekcí |
| `make report-generate` | Vygeneruj Allure report |
| `make report-open` | Otevři report |
| `make report` | Test + generuj + otevři |
| `make lint` | Zkontroluj kód |
| `make format` | Zformátuj kód |
| `make docker-test` | Testy v Dockeru |
| `make docker-test-smoke` | Smoke v Dockeru |
| `make docker-test-ci` | CI Docker režim |
| `make clean` | Smaž generované soubory |

---

## 10. CI/CD — co se děje automaticky

Při push/PR do `main` nebo `develop` GitHub Actions:

1. **Lint** — ruff check + format
2. **Test matrix** — 3 paralelní joby (Python 3.11, 3.12, 3.13)
3. **Allure report** — merge výsledků ze všech verzí
4. **GitHub Pages** — deploy reportu (jen main)
5. **Noční cron** (02:00 UTC) — detekce API driftu

---

## 11. Testovací strategie — co a proč

| Typ testu | Proč | Příklad |
|---|---|---|
| **Smoke** | Ověří, že API vůbec funguje | Health check, login, CRUD roundtrip |
| **Regression** | Plná sada po změnách | Filtrace, partial update, response body match |
| **Negative** | Validace chybových stavů | Špatné credentials, chybějící pole, neplatný token |
| **Edge case** | Hraniční podmínky | Dlouhé stringy, záporné ceny, double delete |
| **Data-driven** | Široké pokrytí z externích dat | 6 auth scénářů, 7 booking scénářů |

### Pyramida testů tohoto projektu

```
        ╱ Edge cases (5)      — co se stane na hranicích
       ╱  Negative (10)       — co se stane špatně
      ╱   Regression (8)      — funguje vše po změnách
     ╱    Data-driven (13)    — široké pokrytí z dat
    ╱     Smoke (8)           — základní fungování
   ╱______________________________
```

---

## 12. Jak rozšířit testy

### Přidat nový data-driven scénář
1. Přidej řádek do `tests/fixtures/test-data.json` nebo `test-data.csv`
2. Hotovo — pytest ho automaticky sebere

### Přidat nový test
1. Vytvoř test v příslušném souboru (`test_booking_*.py`)
2. Přidej marker (`@pytest.mark.regression`)
3. Přidej Allure dekorátory (`@allure.title(...)`)
4. Používej `booking_service` a `created_booking` fixtures

### Přidat nový endpoint
1. Přidej metodu do `services/booking_service.py`
2. Přidej Pydantic model do `models/booking.py` (pokud nový response shape)
3. Vytvoř nový test soubor `tests/test_<feature>.py`

---

## 13. Rychlý checklist

```
□  pytest --co                                  → vidím ~48 testů
□  pytest -m smoke -v                           → smoke testy PASSED
□  pytest -m regression -v                      → regression PASSED
□  pytest -m negative -v                        → negative PASSED
□  pytest -m edge_case -v                       → edge cases PASSED
□  pytest tests/test_auth_data_driven.py -v     → 6 data-driven auth PASSED
□  pytest tests/test_booking_create_data_driven.py -v → 7 data-driven create PASSED
□  pytest -v                                    → všechny testy PASSED
□  pytest -n auto -v                            → paralelní běh OK
□  ruff check .                                 → žádné chyby
□  make report                                  → Allure report se otevře
□  docker compose up --build test-runner        → testy projdou v Dockeru
```

---

## 14. Co se zlepšilo oproti původnímu projektu

| Původně | Teď |
|---|---|
| ~35 testů | **~48 testů** (+13 data-driven) |
| 1 CI job (Python 3.12) | **3 CI joby** (Python 3.11, 3.12, 3.13) |
| Žádný Docker | **Docker + docker-compose** (lokální i CI) |
| Žádný linting | **Ruff** linter + formátter |
| Testy jen z kódu | **Data-driven testy** z JSON a CSV |
| Manuální příkazy | **Makefile** s 17 příkazy |
| Základní README | **Kompletní README + TESTING_GUIDE** |
| Allure jen lokálně | **Allure na GitHub Pages** + artifact upload |
| Žádný .gitignore | **.gitignore** pro čistý repo |
