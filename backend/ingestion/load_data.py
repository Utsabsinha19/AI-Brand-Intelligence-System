import json
import pandas as pd
from backend.nlp.pii_masking import mask_pii

POSSIBLE_TEXT_COLUMNS = [
    "text",
    "review",
    "comment",
    "feedback",
    "content",
    "body",
    "message",
    "description"
]

def load_dataset(file_path_or_data, apply_pii_masking=True):
    """
    Ingests and normalizes consumer feedback from a CSV file, JSON file,
    or in-memory DataFrame/list of records.
    Standardizes the text column and detects optional customer metadata
    (channel, customer_tier, timestamp). Automatically sanitizes PII.
    """
    # 1. Load into DataFrame
    if isinstance(file_path_or_data, pd.DataFrame):
        df = file_path_or_data.copy()
    elif isinstance(file_path_or_data, list):
        df = pd.DataFrame(file_path_or_data)
    elif isinstance(file_path_or_data, str):
        if file_path_or_data.lower().endswith(".json"):
            with open(file_path_or_data, "r", encoding="utf-8") as f:
                raw_json = json.load(f)
            df = pd.DataFrame(raw_json if isinstance(raw_json, list) else [raw_json])
        else:
            df = pd.read_csv(file_path_or_data)
    else:
        raise ValueError("Unsupported input format. Provide file path, DataFrame, or list of dicts.")

    # 2. Identify primary text column
    text_column = None
    for col in df.columns:
        if str(col).lower().strip() in POSSIBLE_TEXT_COLUMNS:
            text_column = col
            break

    if text_column is None:
        # Fallback: if single object column, pick the first object/string column
        string_cols = [c for c in df.columns if df[c].dtype == 'object']
        if string_cols:
            text_column = string_cols[0]
        else:
            raise Exception("No text column found in the dataset")

    # 3. Preserve metadata if present or populate defaults
    standardized = pd.DataFrame()
    standardized["text"] = df[text_column].astype(str)

    # Optional channel
    channel_col = next((c for c in df.columns if str(c).lower() in ["channel", "source", "platform"]), None)
    standardized["channel"] = df[channel_col] if channel_col else "Omnichannel Upload"

    # Optional customer tier
    tier_col = next((c for c in df.columns if str(c).lower() in ["tier", "customer_tier", "segment"]), None)
    standardized["customer_tier"] = df[tier_col] if tier_col else "Standard"

    # Optional timestamp
    time_col = next((c for c in df.columns if str(c).lower() in ["timestamp", "date", "created_at"]), None)
    standardized["timestamp"] = df[time_col] if time_col else "Recent"

    # 4. Automated PII Sanitization
    pii_counts = {"emails": 0, "phones": 0, "cards": 0, "ips": 0, "total": 0}
    if apply_pii_masking:
        masked_texts = []
        for raw_text in standardized["text"]:
            cleaned, audit = mask_pii(raw_text)
            masked_texts.append(cleaned)
            for k in pii_counts:
                pii_counts[k] += audit.get(k, 0)
        standardized["text"] = masked_texts

    # Attach audit metadata to DataFrame
    standardized.attrs["pii_audit"] = pii_counts

    return standardized