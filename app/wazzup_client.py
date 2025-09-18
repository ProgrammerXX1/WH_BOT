import uuid
import httpx
from typing import Any, Dict, Optional
from .settings import settings

HEADERS = {
    "Authorization": f"Bearer {settings.WAZZUP_API_KEY}",
    "Content-Type": "application/json",
}

class WazzupClient:
    def __init__(self, base: str | None = None):
        self.base = base or settings.WAZZUP_API_BASE

    async def send_text(self, phone_digits: str, text: str, crm_id: Optional[str] = None) -> Dict[str, Any]:
        payload = {
            "channelId": settings.WAZZUP_CHANNEL_ID,
            "chatType": "whatsapp",
            "chatId": phone_digits,              # пример: 7701XXXXXXX (только цифры)
            "text": text,
            "crmMessageId": crm_id or str(uuid.uuid4()),
        }
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.post(f"{self.base}/message", headers=HEADERS, json=payload)
            r.raise_for_status()
            return r.json()

    async def send_media(self, phone_digits: str, file_url: str, filename: str | None = None,
                         caption: str | None = None, crm_id: Optional[str] = None) -> Dict[str, Any]:
        payload = {
            "channelId": settings.WAZZUP_CHANNEL_ID,
            "chatType": "whatsapp",
            "chatId": phone_digits,
            "contentUri": file_url,              # прямой URL! (лучше presigned)
            "filename": filename,
            "caption": caption,
            "crmMessageId": crm_id or str(uuid.uuid4()),
        }
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(f"{self.base}/message/file", headers=HEADERS, json=payload)
            r.raise_for_status()
            return r.json()

    async def send_template(self, phone_digits: str, template_id: str, template_values: Dict[str, Any],
                            crm_id: Optional[str] = None) -> Dict[str, Any]:
        payload = {
            "channelId": settings.WAZZUP_CHANNEL_ID,
            "chatType": "whatsapp",
            "chatId": phone_digits,
            "type": "wapi_template",
            "templateId": template_id,
            "templateValues": template_values,
            "crmMessageId": crm_id or str(uuid.uuid4()),
        }
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.post(f"{self.base}/message", headers=HEADERS, json=payload)
            r.raise_for_status()
            return r.json()

    async def set_webhook(self, webhook_url: str) -> Dict[str, Any]:
        payload = {
            "webhooksUri": webhook_url,
            "subscriptions": {"messagesAndStatuses": True}
        }
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.patch(f"{self.base}/webhooks", headers=HEADERS, json=payload)
            r.raise_for_status()
            return r.json()
