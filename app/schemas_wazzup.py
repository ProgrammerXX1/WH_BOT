from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional

class SendTextIn(BaseModel):
    phone: str = Field(..., example="77087273075")  # только цифры
    # 77770948910
    text: str = Field(..., example="приветик")

class SendMediaIn(BaseModel):
    phone: str
    url: str
    filename: str | None = None
    caption: str | None = None

class SendTemplateIn(BaseModel):
    phone: str
    template_id: str
    template_values: Dict[str, Any]

class WebhookIn(BaseModel):
    messages: Optional[List[Dict[str, Any]]] = None
    statuses: Optional[List[Dict[str, Any]]] = None
