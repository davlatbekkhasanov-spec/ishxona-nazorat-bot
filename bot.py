import os
import re
import asyncio
import logging
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from yordamchi_push import push_to_yordamchi_hub, push_to_yordamchi_hub_background, today_iso

from persist_data import bootstrap_persistence, persistence_status_line, resolve_db_path

# ===================== CONFIG (Railway env) =====================
BOT_TOKEN = os.getenv("BOT_TOKEN", "8381505129:AAG0X7jwRHUScfwFrsxi5C5QTwGuwfn3RIE").strip()
GROUP_ID_RAW = os.getenv("GROUP_ID", "-1001877019294").strip()
ADMIN_IDS_RAW = os.getenv("ADMIN_IDS", "1432810519").strip()
TEST_MODE = os.getenv("TEST_MODE", "0").strip() == "1"
RESET_CODE = os.getenv("RESET_CODE", "BRON-2026-RESET").strip()
_DB_BOOT = bootstrap_persistence(
    resolve_db_path(default_filename="complaints.sqlite3"),
    legacy_names=("complaints.sqlite3",),
)
DB_PATH = _DB_BOOT["db_path"]
TZ_NAME = os.getenv("TZ", "Asia/Tashkent").strip()

TZ = ZoneInfo(TZ_NAME)

# Ходимлар: 5 та (сен айтганингдек). Истасанг env орқали ҳам берса бўлади.
# Формат: EMPLOYEES="Сагдуллаев Юнус;Самадов Тулкин;Тохиров Муслимбек;Шерназаров Толиб;Рахаббоев Пулат"
EMPLOYEES_ENV = os.getenv("EMPLOYEES", "").strip()
if EMPLOYEES_ENV:
    EMPLOYEES = [x.strip() for x in EMPLOYEES_ENV.split(";") if x.strip()]
else:
    EMPLOYEES = [
        "Сагдуллаев Юнус",
    "Самадов Тулкин",
    "Тохиров Муслимбек",
    "Мустафоев Абдулло",
    "Ibodullaev Shoxijaxon",
    "Rajabboev Pulat",
    "Ражаббоев Пулат",
    "Рузибоев Сардор",
    "Собиров Самандар",
    "Равшанов Зиёдулло",
    "Шерназаров Толиб",
    "Равшанов Охунжон",
    ]

def parse_admin_ids(raw: str) -> set[int]:
    out = set()
    for part in re.split(r"[,\s]+", raw.strip()):
        part = part.strip()
        if part.isdigit():
            out.add(int(part))
    return out

ADMIN_IDS = parse_admin_ids(ADMIN_IDS_RAW)

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is empty. Set Railway variable BOT_TOKEN.")
if not GROUP_ID_RAW:
    raise RuntimeError("GROUP_ID is empty. Set Railway variable GROUP_ID (e.g. -100123...).")

try:
    GROUP_ID = int(GROUP_ID_RAW)
except ValueError:
    raise RuntimeError("GROUP_ID must be integer (e.g. -1001877019294).")

if not ADMIN_IDS:
    # сен биринчиси бўлиб қолсин деб, мажбурий қиляпман:
    raise RuntimeError("ADMIN_IDS is empty. Set Railway variable ADMIN_IDS (your Telegram numeric id).")

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("nazorat-bot")


# ===================== DB =====================
def db() -> sqlite3.Connection:
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee TEXT NOT NULL,
            from_user_id INTEGER NOT NULL,
            from_user_name TEXT NOT NULL,
            text TEXT NOT NULL,
            created_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'NEW',  -- NEW / DONE / REJECT
            decided_by INTEGER,
            decided_at TEXT,
            decision_note TEXT,
            group_chat_id INTEGER,
            group_message_id INTEGER
        )
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_complaints_employee ON complaints(employee)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_complaints_status ON complaints(status)")
    con.commit()
    con.close()

def now_str() -> str:
    return datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S")


from employee_registry import build_employee_tg_ids_dict, resolve_employee_tg_id

# Yordamchi hub — xodim Telegram ID (davlat-yordamchi bilan bir xil)
EMPLOYEE_TG_IDS: dict[str, int] = build_employee_tg_ids_dict()


def employee_tg_id(employee: str) -> int | None:
    return resolve_employee_tg_id(employee)


def complaint_counts_for_day(employee: str, day_iso: str) -> tuple[int, int, int]:
    """(ochiq NEW, yopilgan DONE, rad REJECT) — shu kun."""
    con = db()
    rows = con.execute(
        """
        SELECT status, COUNT(*) AS cnt FROM complaints
        WHERE employee = ? AND created_at LIKE ?
        GROUP BY status
        """,
        (employee, f"{day_iso}%"),
    ).fetchall()
    con.close()
    ochiq = done = rad = 0
    for r in rows:
        st = (r["status"] or "").upper()
        c = int(r["cnt"] or 0)
        if st == "NEW":
            ochiq = c
        elif st == "DONE":
            done = c
        elif st == "REJECT":
            rad = c
    return ochiq, done, rad


async def sync_employee_hub(employee: str, day_iso: str | None = None) -> None:
    """Hub ga ochiq shikoyatlar — bartaraf/rad ochko bermaydi."""
    tid = employee_tg_id(employee)
    if not tid:
        log.warning("Hub: tg_id topilmadi: %s", employee)
        return
    day = day_iso or today_iso()
    ochiq, done, rad = complaint_counts_for_day(employee, day)
    summary = f"Ishxona: ochiq={ochiq}, yopilgan={done}, rad={rad}"
    await push_to_yordamchi_hub(tg_id=tid, bot_key="ishxona", summary=summary, day_iso=day)

def short_now() -> str:
    return datetime.now(TZ).strftime("%d.%m.%Y %H:%M")

def add_complaint(employee: str, from_user_id: int, from_user_name: str, text: str) -> int:
    con = db()
    cur = con.cursor()
    cur.execute("""
        INSERT INTO complaints(employee, from_user_id, from_user_name, text, created_at, status)
        VALUES(?,?,?,?,?, 'NEW')
    """, (employee, from_user_id, from_user_name, text, now_str()))
    cid = cur.lastrowid
    con.commit()
    con.close()
    return int(cid)

def set_group_message(cid: int, chat_id: int, msg_id: int):
    con = db()
    cur = con.cursor()
    cur.execute("""
        UPDATE complaints
        SET group_chat_id=?, group_message_id=?
        WHERE id=?
    """, (chat_id, msg_id, cid))
    con.commit()
    con.close()

def get_complaint(cid: int):
    con = db()
    cur = con.cursor()
    cur.execute("SELECT * FROM complaints WHERE id=?", (cid,))
    row = cur.fetchone()
    con.close()
    return row

def update_status(cid: int, status: str, decided_by: int, note: str = ""):
    con = db()
    cur = con.cursor()
    cur.execute("""
        UPDATE complaints
        SET status=?, decided_by=?, decided_at=?, decision_note=?
        WHERE id=?
    """, (status, decided_by, now_str(), note, cid))
    con.commit()
    con.close()

def stats():
    con = db()
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) AS c FROM complaints")
    total = cur.fetchone()["c"]
    cur.execute("SELECT COUNT(*) AS c FROM complaints WHERE status='NEW'")
    new = cur.fetchone()["c"]
    cur.execute("SELECT COUNT(*) AS c FROM complaints WHERE status='DONE'")
    done = cur.fetchone()["c"]
    cur.execute("SELECT COUNT(*) AS c FROM complaints WHERE status='REJECT'")
    rej = cur.fetchone()["c"]
    con.close()
    return total, new, done, rej

def list_by_employee(employee: str, status: str | None = None, limit: int = 10, offset: int = 0):
    con = db()
    cur = con.cursor()
    if status:
        cur.execute("""
            SELECT * FROM complaints
            WHERE employee=? AND status=?
            ORDER BY id DESC
            LIMIT ? OFFSET ?
        """, (employee, status, limit, offset))
    else:
        cur.execute("""
            SELECT * FROM complaints
            WHERE employee=?
            ORDER BY id DESC
            LIMIT ? OFFSET ?
        """, (employee, limit, offset))
    rows = cur.fetchall()
    con.close()
    return rows

def count_by_employee(employee: str, status: str | None = None) -> int:
    con = db()
    cur = con.cursor()
    if status:
        cur.execute("SELECT COUNT(*) AS c FROM complaints WHERE employee=? AND status=?", (employee, status))
    else:
        cur.execute("SELECT COUNT(*) AS c FROM complaints WHERE employee=?", (employee,))
    c = cur.fetchone()["c"]
    con.close()
    return int(c)

def reset_all():
    con = db()
    cur = con.cursor()
    cur.execute("DELETE FROM complaints")
    cur.execute("DELETE FROM sqlite_sequence WHERE name='complaints'")
    con.commit()
    con.close()


# ===================== UI helpers =====================
def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS

def fmt_user_name(m: Message) -> str:
    # Ism фамилия бўлса — шуни оламиз
    name = (m.from_user.full_name or "").strip() if m.from_user else ""
    if not name:
        name = "Unknown"
    return name

def admin_card(row) -> str:
    # GROUP message format
    return (
        "📌 <b>Новая жалоба</b>\n"
        f"ID: <b>{row['id']}</b>\n"
        f"Сотрудник: <b>{row['employee']}</b>\n"
        f"От кого: <b>{row['from_user_name']}</b> | <code>{row['from_user_id']}</code>\n"
        f"Время: <b>{datetime.fromisoformat(row['created_at']).astimezone(TZ).strftime('%d.%m.%Y %H:%M')}</b>\n\n"
        f"<b>Текст жалобы:</b>\n{escape_html(row['text'])}"
    )

def escape_html(s: str) -> str:
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def kb_employee_select():
    kb = InlineKeyboardBuilder()
    for i, emp in enumerate(EMPLOYEES):
        kb.button(text=emp, callback_data=f"emp:{i}")
    kb.adjust(1)
    return kb.as_markup()

def kb_admin_actions(cid: int):
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Устранено", callback_data=f"done:{cid}")
    kb.button(text="❌ Отклонено", callback_data=f"reject:{cid}")
    kb.adjust(2)
    return kb.as_markup()

def kb_admin_panel_employees():
    kb = InlineKeyboardBuilder()
    for i, emp in enumerate(EMPLOYEES):
        kb.button(text=f"📂 {emp}", callback_data=f"panel_emp:{i}:0")
    kb.adjust(1)
    return kb.as_markup()

def kb_panel_pager(emp_index: int, page: int, total_pages: int):
    kb = InlineKeyboardBuilder()
    if page > 0:
        kb.button(text="⬅️ Назад", callback_data=f"panel_emp:{emp_index}:{page-1}")
    if page < total_pages - 1:
        kb.button(text="Далее ➡️", callback_data=f"panel_emp:{emp_index}:{page+1}")
    kb.button(text="🔙 Назад", callback_data="panel_back")
    kb.adjust(2, 1)
    return kb.as_markup()


# ===================== Runtime state (simple) =====================
@dataclass
class Draft:
    employee: str

DRAFTS: dict[int, Draft] = {}  # user_id -> Draft


# ===================== Bot setup =====================
rt = Router()

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML),
)
dp = Dispatcher()
dp.include_router(rt)


# ===================== Commands =====================
@rt.message(Command("start"))
async def cmd_start(m: Message):
    # меню командаларини Telegram’га тўғри ўтказиш учун
    text = (
        "Здравствуйте! 👋\n\n"
        "Это бот <b>контроля офиса</b>.\n"
        "Чтобы оставить жалобу, сначала выберите сотрудника, затем напишите текст.\n\n"
        "📌 Команды:\n"
        "• /panel — панель администратора\n"
        "• /stats — статистика\n"
        "• /reset CODE — очистка (только админ)\n\n"
        "Сначала выберите сотрудника 👇"
    )
    await m.answer(text, reply_markup=kb_employee_select())

@rt.message(Command("panel"))
async def cmd_panel(m: Message):
    if not is_admin(m.from_user.id):
        return await m.answer("Этот раздел только для руководства.")
    await m.answer("📌 <b>Панель администратора</b>\nПо какому сотруднику смотрим жалобы?", reply_markup=kb_admin_panel_employees())

@rt.message(Command("admin"))
async def cmd_admin_alias(m: Message):
    # сен кўп ёзган /admin учун alias
    await cmd_panel(m)

@rt.message(Command("stats"))
async def cmd_stats(m: Message):
    if not is_admin(m.from_user.id):
        return await m.answer("Этот раздел только для руководства.")
    total, new, done, rej = stats()
    await m.answer(
        "📊 <b>Статистика</b>\n"
        f"Всего: <b>{total}</b>\n"
        f"Новые: <b>{new}</b>\n"
        f"Устранено: <b>{done}</b>\n"
        f"Отклонено: <b>{rej}</b>\n"
        f"\nТестовый режим: <b>{'ON' if TEST_MODE else 'OFF'}</b>"
    )

@rt.message(Command("reset"))
async def cmd_reset(m: Message):
    if not is_admin(m.from_user.id):
        return await m.answer("Этот раздел только для руководства.")
    parts = (m.text or "").split(maxsplit=1)
    if len(parts) < 2:
        return await m.answer("Формат: <code>/reset BRON-CODE</code>")
    code = parts[1].strip()
    if code != RESET_CODE:
        return await m.answer("❌ Неверный код. (Сброс отклонён)")
    reset_all()
    await m.answer("✅ База очищена. Всё начинается с нуля.")


# ===================== Callbacks: employee choose =====================
@rt.callback_query(F.data.startswith("emp:"))
async def cb_emp(c: CallbackQuery):
    idx = int(c.data.split(":")[1])
    employee = EMPLOYEES[idx]
    DRAFTS[c.from_user.id] = Draft(employee=employee)
    await c.message.answer(
        f"✅ Выбрано: <b>{employee}</b>\n\n"
        "Теперь напишите текст жалобы.\n"
        "Например: <i>\"Перемещение №0015 (11-я позиция проведена с ошибкой!)\"</i>"
    )
    await c.answer()

# ===================== Receive complaint text =====================
@rt.message(F.text, F.chat.type == "private")
async def any_text(m: Message):
    if not m.from_user:
        return
    d = DRAFTS.get(m.from_user.id)
    if not d:
        return await m.answer("Выберите сотрудника 👇", reply_markup=kb_employee_select())

    text = (m.text or "").strip()
    if len(text) < 3:
        return await m.answer("Текст слишком короткий. Пожалуйста, напишите подробнее.")

    from_name = fmt_user_name(m)
    cid = add_complaint(d.employee, m.from_user.id, from_name, text)

    row = get_complaint(cid)
    msg = await bot.send_message(
        chat_id=GROUP_ID,
        text=admin_card(row),
        reply_markup=kb_admin_actions(cid),
    )
    set_group_message(cid, GROUP_ID, msg.message_id)

    await sync_employee_hub(d.employee)

    await m.answer("✅ Принято. Руководство рассмотрит.")
    DRAFTS.pop(m.from_user.id, None)

# ===================== Admin actions: DONE / REJECT =====================
async def notify_user_reject(user_id: int):
    # Психологик юмшоқ, қисқа
    text = (
        "✅ Ваше обращение рассмотрено.\n"
        "Пока по этому вопросу нужны дополнительные факты, поэтому оно отклонено.\n"
        "При желании отправьте повторно с фактами/фото/скрином — обязательно рассмотрим."
    )
    try:
        await bot.send_message(user_id, text)
    except Exception:
        pass

@rt.callback_query(F.data.startswith("done:"))
async def cb_done(c: CallbackQuery):
    if not is_admin(c.from_user.id):
        return await c.answer("Нет доступа", show_alert=True)
    cid = int(c.data.split(":")[1])
    row = get_complaint(cid)
    if not row:
        return await c.answer("Не найдено", show_alert=True)

    if row["status"] != "NEW":
        return await c.answer("Решение уже принято", show_alert=True)

    update_status(cid, "DONE", c.from_user.id, "")
    row2 = get_complaint(cid)

    # group message edit
    try:
        await c.message.edit_text(admin_card(row2) + "\n\n✅ <b>Устранено</b>")
    except Exception:
        pass

    await sync_employee_hub(row2["employee"])
    await c.answer("OK ✅")

@rt.callback_query(F.data.startswith("reject:"))
async def cb_reject(c: CallbackQuery):
    if not is_admin(c.from_user.id):
        return await c.answer("Нет доступа", show_alert=True)
    cid = int(c.data.split(":")[1])
    row = get_complaint(cid)
    if not row:
        return await c.answer("Не найдено", show_alert=True)

    if row["status"] != "NEW":
        return await c.answer("Решение уже принято", show_alert=True)

    update_status(cid, "REJECT", c.from_user.id, "")
    row2 = get_complaint(cid)

    # group message edit
    try:
        await c.message.edit_text(admin_card(row2) + "\n\n❌ <b>Отклонено</b>")
    except Exception:
        pass

    # notify user softly
    await notify_user_reject(int(row2["from_user_id"]))
    await sync_employee_hub(row2["employee"])
    await c.answer("OK ❌")


# ===================== Admin panel callbacks =====================
@rt.callback_query(F.data == "panel_back")
async def cb_panel_back(c: CallbackQuery):
    if not is_admin(c.from_user.id):
        return await c.answer("Нет доступа", show_alert=True)
    await c.message.edit_text("📌 <b>Панель администратора</b>\nПо какому сотруднику смотрим жалобы?", reply_markup=kb_admin_panel_employees())
    await c.answer()

@rt.callback_query(F.data.startswith("panel_emp:"))
async def cb_panel_emp(c: CallbackQuery):
    if not is_admin(c.from_user.id):
        return await c.answer("Нет доступа", show_alert=True)

    _, idx_s, page_s = c.data.split(":")
    emp_index = int(idx_s)
    page = int(page_s)
    employee = EMPLOYEES[emp_index]

    per_page = 5
    total = count_by_employee(employee)
    total_pages = max(1, (total + per_page - 1) // per_page)
    page = max(0, min(page, total_pages - 1))
    rows = list_by_employee(employee, status=None, limit=per_page, offset=page * per_page)

    lines = [f"📂 <b>{employee}</b>\nВсего жалоб: <b>{total}</b>\nСтраница: <b>{page+1}/{total_pages}</b>\n"]
    if not rows:
        lines.append("Пока жалоб нет.")
    else:
        for r in rows:
            status = r["status"]
            st = "🆕 NEW" if status == "NEW" else ("✅ DONE" if status == "DONE" else "❌ REJECT")
            created = datetime.fromisoformat(r["created_at"]).astimezone(TZ).strftime("%d.%m %H:%M")
            # 1 қаторасига қисқартириб:
            preview = (r["text"] or "").strip().replace("\n", " ")
            if len(preview) > 80:
                preview = preview[:80] + "…"
            lines.append(
                f"\n<b>ID {r['id']}</b> | {st} | <i>{created}</i>\n"
                f"От кого: <code>{r['from_user_id']}</code>\n"
                f"Содержание: {escape_html(preview)}"
            )

    await c.message.edit_text(
        "\n".join(lines),
        reply_markup=kb_panel_pager(emp_index, page, total_pages),
    )
    await c.answer()


# ===================== Scheduler: 2 soat + alertlar =====================
async def heartbeat():
    # Тест учун: админга “бот тирик” деган хабар (TEST_MODE=1 бўлса)
    if not TEST_MODE:
        return
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(admin_id, f"🟢 Bot online (heartbeat) — {short_now()}")
        except Exception:
            pass

def setup_scheduler():
    sch = AsyncIOScheduler(timezone=TZ)
    # сен айтган “иккала соат” — 07:30 ва 19:30 (TEST_MODE да ишлатиш учун)
    sch.add_job(lambda: asyncio.create_task(heartbeat()), "cron", hour=7, minute=30)
    sch.add_job(lambda: asyncio.create_task(heartbeat()), "cron", hour=19, minute=30)
    sch.start()


# ===================== Commands menu =====================
async def set_commands():
    from aiogram.types import BotCommand
    cmds = [
        BotCommand(command="start", description="Запустить бота / выбрать сотрудника"),
        BotCommand(command="panel", description="Панель администратора (по сотрудникам)"),
        BotCommand(command="stats", description="Статистика"),
        BotCommand(command="reset", description="Очистка (только админ)"),
        BotCommand(command="whoami", description="ID и проверка admin"),
        BotCommand(command="factory_reset", description="Полный reset + restart (только админ)"),
    ]
    try:
        await bot.set_my_commands(cmds)
    except Exception as e:
        log.warning("set_my_commands failed: %r", e)


# ===================== /whoami =====================
@rt.message(Command("whoami"))
async def cmd_whoami(m: Message):
    if not m.from_user:
        return
    await m.answer(
        "🪪 <b>Ваши данные</b>\n"
        f"ID: <code>{m.from_user.id}</code>\n"
        f"Имя: <b>{escape_html(m.from_user.full_name or 'Unknown')}</b>\n"
        f"Admin: <b>{'YES' if is_admin(m.from_user.id) else 'NO'}</b>\n"
        f"ADMIN_IDS: <code>{', '.join(str(x) for x in sorted(ADMIN_IDS))}</code>"
    )


# ===================== Factory reset helpers =====================
FACTORY_RESET_CODE = os.getenv("FACTORY_RESET_CODE", "").strip()

def _safe_remove_db_files(db_path: str) -> int:
    removed = 0
    if not db_path:
        return 0
    for p in (db_path, db_path + "-wal", db_path + "-shm"):
        try:
            if os.path.exists(p):
                os.remove(p)
                removed += 1
        except Exception as e:
            log.warning("DB file remove failed for %s: %s", p, e)
    return removed


# ===================== /factory_reset =====================
@rt.message(Command("factory_reset"))
async def cmd_factory_reset(m: Message):
    if not m.from_user or not is_admin(m.from_user.id):
        return

    parts = (m.text or "").split(maxsplit=1)
    if len(parts) < 2:
        return await m.answer("Формат: <code>/factory_reset FACTORY_RESET_CODE</code>")

    code = parts[1].strip()

    if not FACTORY_RESET_CODE:
        return await m.answer("❗ В Railway Variables не задан <b>FACTORY_RESET_CODE</b>.")

    if code != FACTORY_RESET_CODE:
        return await m.answer("❌ Неверный код.")

    removed = _safe_remove_db_files(DB_PATH)

    await m.answer(
        "✅ <b>Factory Reset</b> выполнен.\n"
        f"🗑 Удалено: <b>{removed}</b> файл(ов) БД.\n"
        "♻️ Бот перезапускается..."
    )

    await asyncio.sleep(0.6)
    raise SystemExit("FACTORY_RESET triggered")


# ===================== Main =====================
async def main():
    log.info(persistence_status_line(DB_PATH))
    init_db()
    try:
        day = today_iso()
        for emp in EMPLOYEES:
            if employee_tg_id(emp):
                await sync_employee_hub(emp, day_iso=day)
    except Exception:
        log.exception("ishxona hub backfill xato")
    setup_scheduler()
    await set_commands()
    from telegram_polling_guard import ensure_polling_mode

    await ensure_polling_mode(bot)
    log.info("Bot started.")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
