"""Barcha botlar uchun yagona xodim → Telegram ID."""

from __future__ import annotations

import re

DAVRBEK_TG_ID = 6510829704
CANONICAL_DAVRBEK = "Davronov Davrbek"
ABDULLO_TG_ID = DAVRBEK_TG_ID
CANONICAL_ABDULLO = "Mustafoev Abdullo"
ABDULLO_LEGACY_TG_ID = ABDULLO_TG_ID

ASADBEK_TG_ID = 2051507685
CANONICAL_ASADBEK = "Rajabov Asadbek"
PULAT_TG_ID = ASADBEK_TG_ID
CANONICAL_PULAT = "Rajabboev Pulat"

SHUXRAT_TG_ID = 2053863653
CANONICAL_SHUXRAT = "Shodiboev Shuxrat"
YUNUS_TG_ID = 6991673998
CANONICAL_YUNUS = "Sagdullaev Yunus"
YUNUS_LEGACY_TG_ID = YUNUS_TG_ID

SHOXIJAXON_TG_ID = 8922128075
CANONICAL_SHOXIJAXON = "Ibodullaev Shoxijaxon"
OXUNJON_TG_ID = 8663341753
SINDOR_LEGACY_TG_ID = 8547365654
DILNOZA_TG_ID = 1174833646
CANONICAL_DILNOZA = "Azatova Dilnoza"

DIYORBEK_LEGACY_TG_ID = 5603088321
DIYORBEK_TG_ID = DIYORBEK_LEGACY_TG_ID
CANONICAL_DIYORBEK = "Zaynitdinov Diyorbek"
BEHZOD_LEGACY_TG_ID = 5868453167
CANONICAL_BEHZOD = "Ganiev Behzod"
REPLACEMENT_HISTORY_FROM = "2026-08-21"
RETURN_DAY_ISO = "2026-10-27"
DAURBEK_TG_ID = 1800401851
CANONICAL_DAURBEK = "Anvarov Daurbek"
TULQIN_LEGACY_TG_ID = 6001619806

TUVALOV_FARRUX_TG_ID = PULAT_TG_ID
CANONICAL_TUVALOV = CANONICAL_ASADBEK
OZODBEK_TG_ID = SHOXIJAXON_TG_ID
CANONICAL_OZODBEK = CANONICAL_SHOXIJAXON

LEGACY_TG_ID_MAP: dict[int, int] = {
    6706402440: SHOXIJAXON_TG_ID,
    924612402: SHOXIJAXON_TG_ID,
    7844168817: SHOXIJAXON_TG_ID,
    7703650930: ASADBEK_TG_ID,
    7987730795: ASADBEK_TG_ID,
    5412958249: OXUNJON_TG_ID,
    8547365654: DILNOZA_TG_ID,
    5603088321: DAVRBEK_TG_ID,
    6931958983: DAVRBEK_TG_ID,
    6001619806: DAURBEK_TG_ID,
}


def canonical_tg_id(telegram_id: int | None) -> int | None:
    if telegram_id is None:
        return None
    u = int(telegram_id)
    return LEGACY_TG_ID_MAP.get(u, u)


def tg_id_lookup_variants(telegram_id: int | None) -> frozenset[int]:
    if telegram_id is None:
        return frozenset()
    u = int(telegram_id)
    canon = canonical_tg_id(u)
    ids: set[int] = {u}
    if canon is not None:
        ids.add(int(canon))
    for old, new in LEGACY_TG_ID_MAP.items():
        if u in (old, new) or canon in (old, new):
            ids.add(int(old))
            ids.add(int(new))
    return frozenset(ids)


TUVALOV_LEGACY_NAMES: frozenset[str] = frozenset(
    {
        "tuvalov farrux",
        "тувалов фаррух",
        "тувалов farrux",
        "фаррух",
        "farrux",
    }
)

PULAT_NAME_KEYS: frozenset[str] = frozenset(
    {
        "rajabboev pulat",
        "rahabboev pulat",
        "ражаббоев пулат",
        "рахаббоев пулат",
        "pulat",
    }
)

OZODBEK_LEGACY_NAMES: frozenset[str] = frozenset(
    {
        "ergashev ozodbek",
        "ozodbek",
        "эргашев",
        "yadullaev umid",
        "yadullaev umidjon",
        "ядуллаев умид",
        "ядуллаев умиджон",
        "umid",
        "umidjon",
    }
)

SHOXIJAXON_NAME_KEYS: frozenset[str] = frozenset(
    {
        "ibodullaev shoxijaxon",
        "ibodullaev shohijaxon",
        "шохижахон",
        "шохжахон",
        "ибодуллаев шохижахон",
        "ибодуллоев шохижахон",
        "ибодуллаев шохжахон",
        "ибодуллоев шохжахон",
        "shoxijaxon",
        "shohijaxon",
        "shoxjahon",
    }
)

SINDOR_LEGACY_NAMES: frozenset[str] = frozenset(
    {
        "ruziboev sindor",
        "ruziboev sindorbek",
        "sindorbek",
        "sindor",
        "рузибоев синдор",
        "рузибоев синдорбек",
    }
)

DILNOZA_NAME_KEYS: frozenset[str] = frozenset(
    {
        "azatova dilnoza",
        "dilnoza",
        "азатова дилноза",
        "дилноза",
        "дильноза",
    }
)

ABDULLO_LEGACY_NAMES: frozenset[str] = frozenset(
    {
        "mustafoev abdullo",
        "abdullo mustafoev",
        "abdullo mustafoyev",
        "mustafoyev abdullo",
        "abdullo",
        "мустаfoev abdullo",
        "мустаfoев абдулло",
        "абдулло",
    }
)

DIYORBEK_NAME_KEYS: frozenset[str] = frozenset(
    {
        "zaynitdinov diyorbek",
        "zayniddinov diyorbek",
        "diyorbek",
        "зайнетдинов дiyorbek",
        "дiyorbek",
        "зайнитдинов диёрбек",
        "зайниддинов диёрбек",
        "диёрбек",
        "диербек",
        "з диёрбек",
        "з диербек",
        "тсд з диёрбек",
    }
)

# Eski nomlar (DB migratsiya)
PULAT_LEGACY_NAMES = PULAT_NAME_KEYS

TG_EMPLOYEE: dict[int, str] = {
    SHOXIJAXON_TG_ID: CANONICAL_SHOXIJAXON,
    OXUNJON_TG_ID: "Ravshanov Oxunjon",
    DILNOZA_TG_ID: CANONICAL_DILNOZA,
    DAVRBEK_TG_ID: CANONICAL_DAVRBEK,
    YUNUS_TG_ID: CANONICAL_YUNUS,
    SHUXRAT_TG_ID: CANONICAL_SHUXRAT,
    5465963344: "Shernazarov Tolib",
    DAURBEK_TG_ID: CANONICAL_DAURBEK,
    5732350707: "Toxirov Muslimbek",
    8440127425: "Ravshanov Ziyodullo",
    ASADBEK_TG_ID: CANONICAL_ASADBEK,
}

EMPLOYEE_NAME_ALIASES: dict[str, int] = {
    CANONICAL_SHOXIJAXON: SHOXIJAXON_TG_ID,
    "Ibodullaev Shohijaxon": SHOXIJAXON_TG_ID,
    "Ergashev Ozodbek": SHOXIJAXON_TG_ID,
    "Ozodbek": SHOXIJAXON_TG_ID,
    "Yadullaev Umidjon": SHOXIJAXON_TG_ID,
    "Yadullaev Umid": SHOXIJAXON_TG_ID,
    CANONICAL_DAURBEK: DAURBEK_TG_ID,
    "Anvarov Daurbek": DAURBEK_TG_ID,
    "Samadov To'lqin": DAURBEK_TG_ID,
    "Samadov Tulqin": DAURBEK_TG_ID,
    "Ravshanov Oxunjon": OXUNJON_TG_ID,
    "Oxunjon": OXUNJON_TG_ID,
    "Охунжон": OXUNJON_TG_ID,
    "Ravshanov Ziyodullo": 8440127425,
    "Ravshanov_Z_": 8440127425,
    CANONICAL_DAVRBEK: DAVRBEK_TG_ID,
    "Mustafoev Abdullo": DAVRBEK_TG_ID,
    "Abdullo Mustafoyev": DAVRBEK_TG_ID,
    "Davronov Davrbek": DAVRBEK_TG_ID,
    "Давронов Дарвбек": DAVRBEK_TG_ID,
    "Zaynitdinov Diyorbek": DIYORBEK_TG_ID,
    CANONICAL_DILNOZA: DILNOZA_TG_ID,
    "Ruziboev Sindor": DILNOZA_TG_ID,
    "Ruziboev sindorbek": DILNOZA_TG_ID,
    "Toxirov Muslimbek": 5732350707,
    "Тохиров Муслимбек": 5732350707,
    "Shernazarov Tolib": 5465963344,
    "Толиб Шерназаров": 5465963344,
    CANONICAL_YUNUS: YUNUS_TG_ID,
    "Sagdullaev Yunus": YUNUS_TG_ID,
    "Sagdullaev": YUNUS_TG_ID,
    "Сагдуллаев Юнус": YUNUS_TG_ID,
    CANONICAL_SHUXRAT: SHUXRAT_TG_ID,
    "Shodiboev Shuxrat": SHUXRAT_TG_ID,
    CANONICAL_ASADBEK: ASADBEK_TG_ID,
    "Rajabov Asadbek": ASADBEK_TG_ID,
    "Ражабов Асадбек": ASADBEK_TG_ID,
    "Rahabboev Pulat": ASADBEK_TG_ID,
    "Ражаббоев Пулат": ASADBEK_TG_ID,
    "Рахаббоев Пулат": ASADBEK_TG_ID,
    "Tuvalov Farrux": ASADBEK_TG_ID,
    "Тувалов Фаррух": ASADBEK_TG_ID,
    "Тувалов Farrux": ASADBEK_TG_ID,
}

# Guruh kartalari (qisqa ismlar)
SHORT_NAME_ALIASES: dict[str, str] = {
    "охунжон": "Ravshanov Oxunjon",
    "oxunjon": "Ravshanov Oxunjon",
    "ravshanov oxunjon": "Ravshanov Oxunjon",
    "ravshanov_z_": "Ravshanov Ziyodullo",
    "ravshanov z": "Ravshanov Ziyodullo",
    "ziyodullo": "Ravshanov Ziyodullo",
    "abdullo mustafoyev": CANONICAL_DAVRBEK,
    "mustafoyev abdullo": CANONICAL_DAVRBEK,
    "mustafoev abdullo": CANONICAL_DAVRBEK,
    "diyorbek": CANONICAL_DIYORBEK,
    "zaynitdinov diyorbek": CANONICAL_DIYORBEK,
    "ruziboev sindorbek": CANONICAL_DILNOZA,
    "sindorbek": CANONICAL_DILNOZA,
    "sindor": CANONICAL_DILNOZA,
    "dilnoza": CANONICAL_DILNOZA,
    "azatova dilnoza": CANONICAL_DILNOZA,
    "тохиров муслимбек": "Toxirov Muslimbek",
    "toxirov muslimbek": "Toxirov Muslimbek",
    "толиб шерназаров": "Shernazarov Tolib",
    "shernazarov tolib": "Shernazarov Tolib",
    "толиб": "Shernazarov Tolib",
    "tolib": "Shernazarov Tolib",
    "samadov tolqin": CANONICAL_DAURBEK,
    "samadov to'lqin": CANONICAL_DAURBEK,
    "to'lqin": CANONICAL_DAURBEK,
    "anvarov daurbek": CANONICAL_DAURBEK,
    "daurbek": CANONICAL_DAURBEK,
    "sagdullaev": CANONICAL_YUNUS,
    "yunus": CANONICAL_YUNUS,
    "юнус": CANONICAL_YUNUS,
    "охун": "Ravshanov Oxunjon",
    "муслим": "Toxirov Muslimbek",
    "muslim": "Toxirov Muslimbek",
    "зиёд": "Ravshanov Ziyodullo",
    "зиед": "Ravshanov Ziyodullo",
    "ziyod": "Ravshanov Ziyodullo",
    "дильноза": CANONICAL_DILNOZA,
    "шохжахон": CANONICAL_SHOXIJAXON,
    "абдулло": CANONICAL_DAVRBEK,
    "shoxijaxon": CANONICAL_SHOXIJAXON,
    "shohijaxon": CANONICAL_SHOXIJAXON,
    "ozodbek": CANONICAL_SHOXIJAXON,
    "эргашев": CANONICAL_SHOXIJAXON,
    "pulat": CANONICAL_ASADBEK,
    "rajabboev pulat": CANONICAL_ASADBEK,
    "rahabboev pulat": CANONICAL_ASADBEK,
    "tuvalov farrux": CANONICAL_ASADBEK,
    "farrux": CANONICAL_ASADBEK,
    "rajabov asadbek": CANONICAL_ASADBEK,
    "ражабов асадбек": CANONICAL_ASADBEK,
    "asadbek": CANONICAL_ASADBEK,
    "давронов дарвбек": CANONICAL_DAVRBEK,
    "davrbek": CANONICAL_DAVRBEK,
    "shuxrat": CANONICAL_SHUXRAT,
    "шухрат": CANONICAL_SHUXRAT,
    "тувалов фаррух": CANONICAL_ASADBEK,
    "ибодуллоев шохижахон": CANONICAL_SHOXIJAXON,
    "ибодуллаев шохижахон": CANONICAL_SHOXIJAXON,
    "ибодуллоев шохжахон": CANONICAL_SHOXIJAXON,
    "ибодуллаев шохжахон": CANONICAL_SHOXIJAXON,
    "анваров даврбек": CANONICAL_DAURBEK,
    "а даврбек": CANONICAL_DAURBEK,
    "даврбек": CANONICAL_DAURBEK,
    "даурбек": CANONICAL_DAURBEK,
    "тсд а даврбек": CANONICAL_DAURBEK,
    "з диёрбек": CANONICAL_DIYORBEK,
    "з диербек": CANONICAL_DIYORBEK,
    "тсд з диёрбек": CANONICAL_DIYORBEK,
    "тохиров муслим": "Toxirov Muslimbek",
    "тохиров муслимбек": "Toxirov Muslimbek",
    "равшанов зиёдулло": "Ravshanov Ziyodullo",
    "равшанов охунжон": "Ravshanov Oxunjon",
    "ravshnov oxunjon": "Ravshanov Oxunjon",
    "ганиев бекзод": CANONICAL_BEHZOD,
    "зайниддинов диёрбек": CANONICAL_DIYORBEK,
    "зайнитдинов диёрбек": CANONICAL_DIYORBEK,
    "сагдуллаев юнус": CANONICAL_YUNUS,
}

ASADBEK_DISPLAY_NAMES: tuple[str, ...] = (
    CANONICAL_ASADBEK,
    "Ражабов Асадбек",
    "Rajabov Asadbek",
)

PULAT_DISPLAY_NAMES: tuple[str, ...] = (
    CANONICAL_ASADBEK,
    CANONICAL_PULAT,
    "Rahabboev Pulat",
    "Ражаббоев Пулат",
    "Рахаббоев Пулат",
)

TUVALOV_DISPLAY_NAMES: tuple[str, ...] = (
    "Tuvalov Farrux",
    "Тувалов Фаррух",
    "Тувалов Farrux",
)

SHOXIJAXON_DISPLAY_NAMES: tuple[str, ...] = (
    CANONICAL_SHOXIJAXON,
    "Ibodullaev Shohijaxon",
)

OZODBEK_DISPLAY_NAMES: tuple[str, ...] = (
    "Ergashev Ozodbek",
    "Ядуллаев Умид",
    "Yadullaev Umid",
    "Yadullaev Umidjon",
    "Ядуллаев Умиджон",
)

DILNOZA_DISPLAY_NAMES: tuple[str, ...] = (CANONICAL_DILNOZA,)

SINDOR_DISPLAY_NAMES: tuple[str, ...] = (
    "Ruziboev Sindor",
    "Ruziboev sindorbek",
)

YUNUS_LEGACY_NAMES: frozenset[str] = frozenset(
    {
        "sagdullaev yunus",
        "сагдуллаев юнус",
        "yunus",
        "юнус",
    }
)

DAVRBEK_NAME_KEYS: frozenset[str] = frozenset(
    {
        "davronov davrbek",
        "давронов дарвбек",
        "davrbek",
        "дарвбек",
    }
)

ASADBEK_NAME_KEYS: frozenset[str] = frozenset(
    {
        "rajabov asadbek",
        "ражабов асадбек",
        "asadbek",
        "асадбек",
    }
)


def is_yunus_legacy(name: str) -> bool:
    return _alias_key(name) in YUNUS_LEGACY_NAMES


def is_abdullo_legacy(name: str) -> bool:
    return _alias_key(name) in ABDULLO_LEGACY_NAMES


def is_diyorbek_name(name: str) -> bool:
    key = _alias_key(name)
    return key in DIYORBEK_NAME_KEYS or name.strip() == CANONICAL_DIYORBEK


def _alias_key(raw: str) -> str:
    s = (raw or "").strip().lower()
    for ch in ("õ", "ö", "ó", "ô", "'", "'", "`", "ʻ", "ʼ", "’"):
        s = s.replace(ch, "o" if ch in ("õ", "ö", "ó", "ô") else "")
    s = re.sub(r"[_]+", " ", s)
    return " ".join(s.split())


def is_tuvalov_legacy(name: str) -> bool:
    return _alias_key(name) in TUVALOV_LEGACY_NAMES


def is_pulat_name(name: str) -> bool:
    key = _alias_key(name)
    return key in PULAT_NAME_KEYS or name.strip() == CANONICAL_PULAT


def is_pulat_legacy(name: str) -> bool:
    return is_pulat_name(name)


def is_tuvalov_name(name: str) -> bool:
    return is_tuvalov_legacy(name) or is_pulat_name(name)


def is_ozodbek_legacy(name: str) -> bool:
    return _alias_key(name) in OZODBEK_LEGACY_NAMES


def is_umid_legacy(name: str) -> bool:
    return is_ozodbek_legacy(name)


def is_shoxijaxon_name(name: str) -> bool:
    key = _alias_key(name)
    return key in SHOXIJAXON_NAME_KEYS or name.strip() == CANONICAL_SHOXIJAXON


def is_sindor_legacy(name: str) -> bool:
    return _alias_key(name) in SINDOR_LEGACY_NAMES


def is_dilnoza_name(name: str) -> bool:
    key = _alias_key(name)
    return key in DILNOZA_NAME_KEYS or name.strip() == CANONICAL_DILNOZA


FEMALE_TG_IDS = frozenset({DILNOZA_TG_ID, SINDOR_LEGACY_TG_ID})


def is_female_employee(tg_id: int | None = None, name: str | None = None) -> bool:
    if tg_id is not None:
        try:
            if int(tg_id) in FEMALE_TG_IDS:
                return True
        except (TypeError, ValueError):
            pass
    raw = (name or "").strip()
    if raw and (is_dilnoza_name(raw) or is_sindor_legacy(raw)):
        return True
    return False


def canonical_employee_name(name: str) -> str:
    """Tuvalov/Farrux → Pulat; Ozodbek/Umid → Shoxijaxon; Sindor → Dilnoza."""
    raw = (name or "").strip()
    if not raw:
        return raw
    if is_yunus_legacy(raw):
        return CANONICAL_YUNUS
    if is_sindor_legacy(raw) or is_dilnoza_name(raw):
        return CANONICAL_DILNOZA
    if is_abdullo_legacy(raw) or _alias_key(raw) in DAVRBEK_NAME_KEYS:
        return CANONICAL_DAVRBEK
    if is_diyorbek_name(raw):
        return CANONICAL_DIYORBEK
    if is_tuvalov_legacy(raw) or is_pulat_name(raw) or _alias_key(raw) in ASADBEK_NAME_KEYS:
        return CANONICAL_ASADBEK
    if is_ozodbek_legacy(raw) or is_shoxijaxon_name(raw):
        return CANONICAL_SHOXIJAXON
    alias = SHORT_NAME_ALIASES.get(_alias_key(raw))
    if alias:
        return alias
    return raw


def tsd_credit_employee(name: str) -> str:
    """ТСД: Даврбек иши Пулатга, Диёрбекники Абдуллога."""
    canon = canonical_employee_name(name)
    if canon == CANONICAL_DAURBEK:
        return CANONICAL_ASADBEK
    if canon == CANONICAL_DIYORBEK:
        return CANONICAL_DAVRBEK
    return canon


def all_team_tg_ids() -> frozenset[int]:
    return frozenset(TG_EMPLOYEE.keys()) | frozenset(LEGACY_TG_ID_MAP.keys())


def is_registered_team_member(telegram_id: int | None) -> bool:
    if telegram_id is None:
        return False
    u = int(telegram_id)
    if u in TG_EMPLOYEE or u in LEGACY_TG_ID_MAP:
        return True
    return canonical_tg_id(u) in TG_EMPLOYEE


def is_team_member(
    telegram_id: int | None,
    *,
    extra_admin_ids: frozenset[int] | set[int] | None = None,
) -> bool:
    if is_registered_team_member(telegram_id):
        return True
    if extra_admin_ids and telegram_id is not None and int(telegram_id) in extra_admin_ids:
        return True
    return False


def operator_display_name(tg_id: int, full_name: str | None = None) -> str:
    u = int(tg_id)
    if u in TG_EMPLOYEE:
        return TG_EMPLOYEE[u]
    canon = canonical_tg_id(u)
    if canon and canon in TG_EMPLOYEE:
        return TG_EMPLOYEE[canon]
    if full_name:
        raw = full_name.strip()
        if raw:
            canon_name = canonical_employee_name(raw)
            if canon_name and canon_name != raw:
                return canon_name
            return raw
    return f"ID {tg_id}"


def display_name_for_user(tg_id: int, full_name: str | None = None) -> str:
    return operator_display_name(tg_id, full_name)


def resolve_employee_tg_id(name: str) -> int | None:
    """Ism → tg_id (alias + legacy nomlar)."""
    raw = (name or "").strip()
    if not raw:
        return None
    canon = canonical_employee_name(raw)
    if canon in EMPLOYEE_NAME_ALIASES:
        return int(EMPLOYEE_NAME_ALIASES[canon])
    key = _alias_key(raw)
    if key in SHORT_NAME_ALIASES:
        canon2 = SHORT_NAME_ALIASES[key]
        return int(EMPLOYEE_NAME_ALIASES.get(canon2, 0)) or None
    for alias, tid in EMPLOYEE_NAME_ALIASES.items():
        if _alias_key(alias) == key:
            return int(tid)
    for tid, emp in TG_EMPLOYEE.items():
        if _alias_key(emp) == _alias_key(canon):
            return int(tid)
    return None


def migrate_sqlite_employee_row(
    cursor,
    *,
    default_password: str | None = None,
    now_iso: str = "",
) -> str:
    """
    Sklad DB: Tuvalov/Farrux → Rajabboev Pulat; tg_id yangilanadi.
    Qaytaradi: 'renamed' | 'inserted' | 'deactivated_legacy' | 'ok'.
    """
    pulat_id = None
    for nm in PULAT_DISPLAY_NAMES + TUVALOV_DISPLAY_NAMES:
        cursor.execute("SELECT id FROM employees WHERE name = ?", (nm,))
        row = cursor.fetchone()
        if row:
            pulat_id = int(row["id"])
            break

    legacy_id = None
    for nm in TUVALOV_DISPLAY_NAMES:
        cursor.execute("SELECT id FROM employees WHERE name = ? AND id != ?", (nm, pulat_id or -1))
        row = cursor.fetchone()
        if row:
            legacy_id = int(row["id"])
            break

    if legacy_id and not pulat_id:
        cursor.execute(
            "UPDATE employees SET name = ?, telegram_id = ? WHERE id = ?",
            (CANONICAL_ASADBEK, ASADBEK_TG_ID, legacy_id),
        )
        return "renamed"

    if legacy_id and pulat_id and legacy_id != pulat_id:
        cursor.execute("UPDATE employees SET is_active = 0 WHERE id = ?", (legacy_id,))
        cursor.execute(
            "UPDATE employees SET telegram_id = ? WHERE id = ?",
            (ASADBEK_TG_ID, pulat_id),
        )
        return "deactivated_legacy"

    if not pulat_id and default_password is not None:
        cursor.execute(
            """
            INSERT INTO employees (name, role, is_active, created_at, password, telegram_id)
            VALUES (?, 'employee', 1, ?, ?, ?)
            """,
            (CANONICAL_ASADBEK, now_iso, default_password, ASADBEK_TG_ID),
        )
        return "inserted"

    if pulat_id:
        cursor.execute(
            "UPDATE employees SET name = ?, telegram_id = ? WHERE id = ?",
            (CANONICAL_ASADBEK, ASADBEK_TG_ID, pulat_id),
        )
    return "ok"


def build_employee_tg_ids_dict() -> dict[str, int]:
    """Ishxona va boshqa botlar uchun: ko'rsatish ismi → tg_id."""
    out: dict[str, int] = {}
    for display in PULAT_DISPLAY_NAMES + TUVALOV_DISPLAY_NAMES:
        out[display] = PULAT_TG_ID
    for display in SHOXIJAXON_DISPLAY_NAMES + OZODBEK_DISPLAY_NAMES:
        out[display] = SHOXIJAXON_TG_ID
    for alias, tid in EMPLOYEE_NAME_ALIASES.items():
        out[alias] = int(tid)
    for tid, emp in TG_EMPLOYEE.items():
        out[emp] = int(tid)
    return out
