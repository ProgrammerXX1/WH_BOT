from fastapi import APIRouter, HTTPException, Request, Query
from .wazzup_client import WazzupClient
from .schemas_wazzup import SendTextIn, SendMediaIn, SendTemplateIn, WebhookIn
from .settings import settings
import logging
from app.llm_client import LLMClient
import logging, time, hashlib
log = logging.getLogger("wazzup")
router = APIRouter(prefix="/wazzup", tags=["wazzup"])

@router.post("/send")
async def send_text(payload: SendTextIn):
    try:
        res = await WazzupClient().send_text(payload.phone, payload.text)
        return {"ok": True, "result": res}
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))
    

log = logging.getLogger("wazzup")


# --- простейший TTL-кэш для идемпотентности входящих ---
_DEDUP_TTL_SEC = 60 * 60  # 1 час
_seen: dict[str, float] = {}

def _msg_key(m: dict) -> str:
    """
    Ключ сообщения (на случай, если нет стабильного m['id']):
    сначала берём id, иначе chatId+timestamp+hash(text)
    """
    mid = m.get("id") or m.get("messageId") or m.get("crmMessageId")
    if mid:
        return str(mid)
    base = f"{m.get('chatId','')}|{m.get('timestamp') or m.get('time') or ''}|{m.get('type','')}"
    text = (m.get("text") or "").strip()
    h = hashlib.sha1(text.encode("utf-8", errors="ignore")).hexdigest()[:12]
    return base + "|" + h

def _already_seen(key: str) -> bool:
    now = time.time()
    # очистка старых
    for k, ts in list(_seen.items()):
        if now - ts > _DEDUP_TTL_SEC:
            _seen.pop(k, None)
    if key in _seen and now - _seen[key] <= _DEDUP_TTL_SEC:
        return True
    _seen[key] = now
    return False
# ---------------------------------------------------------

@router.post("/webhook")
async def webhook(req: Request, token: str = Query(None)):
    if token != settings.WAZZUP_WEBHOOK_TOKEN:
        raise HTTPException(status_code=403, detail="forbidden")

    data = await req.json()
    event = WebhookIn(**data)

    # входящие сообщения
    for m in (event.messages or []):
        status = m.get("status")          # inbound|outbound|...
        mtype  = m.get("type")            # text|image|...
        from_me = m.get("fromMe") or (status == "outbound")  # подстраховка

        # отвечаем ТОЛЬКО на входящие текстовые
        if from_me or status != "inbound" or mtype != "text":
            continue

        key = _msg_key(m)
        if _already_seen(key):
            log.info(f"[SKIP DUP] key={key}")
            continue

        chat_id = m.get("chatId")
        text_in = (m.get("text") or "").strip()
        if not chat_id or not text_in:
            continue

        log.info(f"[INBOUND] chat={chat_id} text={text_in}")

        # тут можно подгрузить историю из БД; пока пусто
        history = []

        try:
            llm = LLMClient()
            reply = await llm.generate(text_in, history)
            reply = (reply or "").strip()[:2000]  # безопасная длина
            if reply:
                await WazzupClient().send_text(chat_id, reply)
                log.info(f"[REPLIED] chat={chat_id}")
        except Exception as e:
            log.exception(f"LLM/Wazzup reply failed: {e}")

    # статусы исходящих — только логируем
    for s in (event.statuses or []):
        log.info(f"[STATUS] crmMessageId={s.get('crmMessageId')} -> {s.get('status')}")

    return {"ok": True}