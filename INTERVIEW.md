# restful-booker-api-tests — Pohovorový tažák

> Toto je projekt, na kterém jsi reálně psal testy vlastníma rukama.
> Obhájíš ho nejlíp ze všech — mluv sebevědomě.

---

## 1. Co to je jednou větou

Profesionálně strukturovaný **API test framework** pro [Restful Booker API](https://restful-booker.herokuapp.com/apidoc/index.html), postavený na **pytest + Pydantic v2 + Faker + Allure**. Pokrývá celý CRUD životní cyklus rezervací (~54 testů), běží ve **3 verzích Pythonu v CI matrix** (3.11/3.12/3.13), má **Docker** a **data-driven testy** z JSON/CSV.

**Když se zeptají "co to dělá":**
> "Testuje REST API pro rezervace hotelů — autentizaci, vytváření, čtení, úpravu a mazání rezervací. Není to jen 'projede endpointy', ale má vrstvenou architekturu jako produkční framework: testy neřeší HTTP, od toho je service vrstva, a data validuju Pydantic modely."

---

## 2. Architektura — vrstvy (TOHLE je jádro obhajoby)

Rekruiter chce vidět, že nepíšeš testy jako spaghetti. Nauč se tuhle tabulku nazpaměť:

| Vrstva | Složka | Zodpovědnost |
|--------|--------|--------------|
| **Testy** | `tests/` | Ověřují business logiku. **Nikdy nestaví HTTP přímo.** |
| **Service** | `services/booking_service.py` | Staví a posílá HTTP requesty, vrací raw `Response` |
| **Modely** | `models/booking.py` | Validují request/response přes Pydantic v2 |
| **Utils** | `utils/data_factory.py` | Generují realistická data přes Faker |
| **Fixtures** | `conftest.py` | Sdílené fixtures, create/teardown životní cyklus |

**Proč tahle separace** (klíčová otázka):
> "Kdyby se změnila URL nebo způsob autentizace, opravím to na jednom místě v service vrstvě, ne ve stovce testů. Testy jsou tím čitelné — čtu business logiku ('vytvoř rezervaci, ověř že se uložila'), ne HTTP detaily. Tomu se říká Service Object pattern."

---

## 3. Fixtures — co musíš umět vysvětlit

V `conftest.py` jsou tři úrovně:

```python
@pytest.fixture(scope="session")
def booking_service():   # jedno spojení k API na celý běh (znovupoužití TCP)

@pytest.fixture(scope="session")
def auth_token():        # přihlásí se jednou, cache token

@pytest.fixture
def created_booking():   # PŘED testem vytvoří rezervaci, PO testu smaže
```

**`created_booking` je nejchytřejší** — vysvětli `yield`:
> "Co je před `yield`, je příprava (vytvoří rezervaci). Co je po `yield`, je úklid (smaže ji), a spustí se vždycky, i když test spadne. Takže po sobě uklidím a nezanechávám v API smetí. Tomu se říká setup/teardown."

**Proč session scope** (efektivita):
> "`booking_service` a `auth_token` se vytvoří jednou za celý běh, ne pro každý test. Znovu používám TCP spojení a nepřihlašuju se pořád dokola — testy jsou tím rychlejší."

---

## 4. API quirks — reálné věci, které jsi objevil

Tohle prodává, protože ukazuje, že **čteš odpovědi, ne jen status kódy**:

| Quirk | Co bys čekal | Co API dělá |
|-------|--------------|-------------|
| `POST /auth` se špatným heslem | 401 Unauthorized | **200 OK** + `{"reason": "Bad credentials"}` |
| `GET /ping` (health check) | 200 OK | **201 Created** |
| Autentizace u PUT/PATCH/DELETE | Bearer token | **Cookie: token=** (nestandardní!) |
| `DELETE` úspěch | 204 No Content | **201 Created** |

**Jak to říct:**
> "Tohle API má několik nestandardních chování. Nejzajímavější je, že při špatném hesle vrátí 200 místo 401 — správně by to mělo být 401. To jsem objevil při testování a je to přesně ten typ věci, kterou tester musí zachytit. Kdybych spoléhal jen na status kód, minul bych to — musel jsem číst tělo odpovědi."

---

## 5. Data-driven testy — proč jsou lepší

```python
@pytest.mark.parametrize("case", load_json("test-data.json"))
def test_auth_scenarios(case):
    ...
```

> "Místo abych napsal deset skoro stejných testů, mám jeden test parametrizovaný z JSON/CSV souboru. Přidat nový scénář = přidat řádek do dat, žádný kód navíc. Data jsou oddělená od logiky testu."

---

## 6. Markery a kategorie testů

```bash
pytest -m smoke       # kritické cesty, rychlé (~8 testů)
pytest -m regression  # plná sada
pytest -m negative    # chybové stavy (401, 404, chybějící pole)
pytest -m edge_case   # hraniční (dlouhé jméno, záporná cena, double delete)
```

> "Testy třídím markery. Smoke pustím po každém deployi (rychlá kontrola, že API žije). Regression před releasem. Negativní testy jsou nejdůležitější — ověřují, že API správně odmítne špatný vstup."

---

## 7. CI/CD

- **GitHub Actions matrix** — testy běží paralelně na Pythonu 3.11, 3.12, 3.13
- **Allure report** — merge výsledků, deploy na GitHub Pages
- **Noční cron** — detekce "API driftu" (jestli se veřejné API nezměnilo)

> "Matrix testing ověří, že to funguje na víc verzích Pythonu — kdyby některá knihovna nefungovala na 3.13, hned to poznám."

---

## 8. Časté otázky a odpovědi

**Q: Rozdíl mezi PUT a PATCH?**
> PUT nahradí celý objekt — pošlu všechna pole. PATCH změní jen část — pošlu jen co měním. V tomto API oboje vyžaduje token v Cookie.

**Q: Co je fixture a proč ji používáš?**
> Znovupoužitelná příprava před testem, definovaná v conftest.py. Test si ji vyžádá jako parametr a pytest ji dodá automaticky. Nemusím opakovat setup kód v každém testu.

**Q: Jak testuješ mazání?**
> Vytvořím rezervaci (fixture), smažu ji přes DELETE, ověřím 201, a pak GET na stejné ID musí vrátit 404 — potvrzení, že opravdu zmizela. Tomu se říká "create then verify".

**Q: Proč Pydantic modely a ne obyčejný dict?**
> Pydantic validuje strukturu odpovědi — když API vrátí něco jiného, než čekám, test selže s jasnou chybou. Dict by to spolkl a chyba by se projevila až později a nejasně.

**Q: Co je největší slabina tohoto přístupu?**
> Testuju proti veřejnému sdílenému API, které je nestabilní — kdokoli může smazat moje rezervace během pár sekund. Proto vytvářím data přes fixture těsně před testem a hned je používám.

---

## 9. Můj podíl (buď upřímný)

> "Architekturu jsem stavěl s AI asistencí, ale testy v tests/test_muj_prvni.py jsem psal sám od nuly — health check, auth, negativní testy, CRUD. Rozumím vrstvám, fixtures i tomu, proč to API vrací nestandardní kódy. Dokážu do toho přidat nový test bez pomoci."
