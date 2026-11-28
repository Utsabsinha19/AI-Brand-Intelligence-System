import hmac
import hashlib
from typing import Dict, Any, Optional
from datetime import datetime
from backend.api.schemas import RawFeedbackPayload

def verify_hmac_signature(payload_bytes: bytes, signature_header: Optional[str], secret_key: str) -> bool:
    """
    Validates HMAC SHA-256 signature for incoming webhooks.
    """
    if not signature_header or not secret_key:
        return True  # If no signature or secret configured, allow (open or dev mode)
    
    expected = hmac.new(secret_key.encode('utf-8'), payload_bytes, hashlib.sha256).hexdigest()
    # Check for formats like 'sha256=...' or raw hex
    provided = signature_header.replace("sha256=", "").strip()
    return hmac.compare_digest(expected, provided)

def normalize_webhook_payload(source_id: str, raw_data: Dict[str, Any], tenant_id: str = "default_tenant") -> RawFeedbackPayload:
    """
    Normalizes vendor-specific webhook structures (Zendesk, Shopify, etc.)
    into the canonical RawFeedbackPayload.
    """
    text = ""
    author = "anonymous"
    item_id = str(raw_data.get("id", ""))
    meta = {}

    s_lower = source_id.lower()

    if "zendesk" in s_lower:
        # Zendesk ticket format
        ticket = raw_data.get("ticket", raw_data)
        text = ticket.get("description") or ticket.get("subject") or str(ticket.get("raw_text", ""))
        author = str(ticket.get("requester_id") or ticket.get("author_id", "zendesk_user"))
        meta = {"ticket_id": item_id, "priority": ticket.get("priority", "normal")}

    elif "shopify" in s_lower:
        # Shopify review/order note format
        text = raw_data.get("body") or raw_data.get("note") or str(raw_data.get("raw_text", ""))
        author = str(raw_data.get("customer", {}).get("email") or raw_data.get("author_id", "shopify_customer"))
        meta = {"order_id": raw_data.get("order_id"), "rating": raw_data.get("rating")}

    else:
        # Generic payload
        for field in ["raw_text", "text", "body", "comment", "review", "message", "description"]:
            if field in raw_data and raw_data[field]:
                text = str(raw_data[field])
                break
        author = str(raw_data.get("author_id") or raw_data.get("user") or "anonymous")
        meta = {k: v for k, v in raw_data.items() if k not in ["raw_text", "text", "body"]}

    return RawFeedbackPayload(
        tenant_id=raw_data.get("tenant_id", tenant_id),
        source=source_id,
        source_item_id=item_id if item_id else None,
        raw_text=text if text else "No content provided in webhook payload",
        author_id=author,
        timestamp=datetime.utcnow(),
        metadata=meta
    )
