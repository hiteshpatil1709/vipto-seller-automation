import os
import pandas as pd

DB_PATH = "data/crm_records.csv"
COLUMNS = [
    "Store Name",
    "Google Maps Link",
    "WhatsApp/Phone Number",
    "Category",
    "Created By",
    "Status"
]

def load_existing_records() -> pd.DataFrame:
    os.makedirs("data", exist_ok=True)
    if os.path.exists(DB_PATH):
        return pd.read_csv(DB_PATH, dtype=str).fillna("")
    return pd.DataFrame(columns=COLUMNS)

def flag_duplicates(new_df: pd.DataFrame, existing_df: pd.DataFrame) -> pd.DataFrame:
    if existing_df.empty:
        new_df["Duplicate?"] = "No"
        return new_df

    existing_links = set(existing_df["Google Maps Link"].astype(str).str.strip())
    existing_phones = set(
        p[-10:] for p in existing_df["WhatsApp/Phone Number"].astype(str)
        if len(p) >= 10
    )

    flags = []
    for _, row in new_df.iterrows():
        link = str(row["Google Maps Link"]).strip()
        phone = str(row["WhatsApp/Phone Number"]).strip()
        last_10 = phone[-10:] if len(phone) >= 10 else ""

        if link in existing_links or (last_10 and last_10 in existing_phones):
            flags.append("⚠️ Duplicate")
        else:
            flags.append("No")

    new_df["Duplicate?"] = flags
    return new_df

def save_to_crm_db(approved_df: pd.DataFrame):
    existing_df = load_existing_records()
    clean_df = approved_df[COLUMNS].copy()
    combined = pd.concat([existing_df, clean_df], ignore_index=True)
    combined.drop_duplicates(subset=["Google Maps Link"], keep="first", inplace=True)
    os.makedirs("data", exist_ok=True)
    combined.to_csv(DB_PATH, index=False)
    return combined