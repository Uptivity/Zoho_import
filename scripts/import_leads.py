"""
Import Zoho CRM backup (Leads-centric) into normalized JSON + file manifest.

Usage:
  python scripts/import_leads.py --data unzipped/Data --attachments unzipped/Attachments \
      --record-images unzipped/RecordImages --out work/run1 --limit 100

Notes:
- See docs/RELATIONSHIPS.md for how entities link together.
- Email attachments may be missing in the backup even if Emails.Has Attachment=true.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
from dataclasses import dataclass, asdict
from typing import Dict, List, Any


@dataclass
class LeadBundle:
    lead: Dict[str, Any]
    emails: List[Dict[str, Any]]
    notes: List[Dict[str, Any]]
    business_cards: List[Dict[str, Any]]
    users: Dict[str, Dict[str, Any]]
    lead_image_path: str | None


def read_csv(path: str) -> List[Dict[str, str]]:
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def build_indices(rows: List[Dict[str, str]], key: str) -> Dict[str, List[Dict[str, str]]]:
    idx: Dict[str, List[Dict[str, str]]] = {}
    for r in rows:
        k = r.get(key, "")
        if not k:
            continue
        idx.setdefault(k, []).append(r)
    return idx


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--attachments", required=True)
    ap.add_argument("--record-images", required=False, default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)

    leads = read_csv(os.path.join(args.data, "Leads_001.csv"))
    emails = read_csv(os.path.join(args.data, "Emails_001.csv"))
    attachments = read_csv(os.path.join(args.data, "Attachments_001.csv"))
    notes = read_csv(os.path.join(args.data, "Notes_001.csv"))
    cards = read_csv(os.path.join(args.data, "Business Card images_Leads_C_001.csv"))
    users = read_csv(os.path.join(args.data, "Users_001.csv"))

    users_by_id: Dict[str, Dict[str, str]] = {u.get("Record Id", ""): u for u in users}
    emails_by_lead = build_indices(
        [e for e in emails if e.get("Module") == "Leads"], "Record Name.id"
    )
    notes_by_lead = build_indices(
        [n for n in notes if n.get("Parent Id.Module") == "Leads"], "Parent.id"
    )
    cards_by_lead = build_indices(cards, "Parent.id")
    atts_by_email = build_indices(attachments, "Parent.id")

    out_jsonl = os.path.join(args.out, "leads.jsonl")
    out_manifest = os.path.join(args.out, "files_manifest.csv")
    out_warnings = os.path.join(args.out, "warnings.csv")

    with open(out_jsonl, "w", encoding="utf-8") as fjson, \
        open(out_manifest, "w", encoding="utf-8", newline="") as fman, \
        open(out_warnings, "w", encoding="utf-8", newline="") as fwar:

        manw = csv.writer(fman)
        manw.writerow(["source_module", "record_id", "file_name", "abs_path", "category"])  # header
        warw = csv.writer(fwar)
        warw.writerow(["type", "context", "details"])  # header

        count = 0
        for lead in leads:
            lead_id = lead.get("Record Id", "")
            if not lead_id:
                continue

            # Gather emails + attachments
            ems = emails_by_lead.get(lead_id, [])
            for e in ems:
                e_atts = atts_by_email.get(e.get("Record Id", ""), [])
                e["__attachments__"] = e_atts
                # Warn if Emails.Has Attachment true but no attachment rows
                if e.get("Has Attachment") == "true" and not e_atts:
                    warw.writerow([
                        "missing_email_attachments",
                        lead_id,
                        f"email {e.get('Record Id')} has Has Attachment=true but no rows in Attachments_001.csv",
                    ])
                # Manifest entries for email attachments
                for a in e_atts:
                    file_name = a.get("File Name", "")
                    att_rec_id = a.get("Record Id", "")
                    disk_name = f"{att_rec_id}_{file_name}" if att_rec_id and file_name else file_name
                    abs_path = os.path.abspath(os.path.join(args.attachments, disk_name))
                    manw.writerow(["Emails", e.get("Record Id", ""), file_name, abs_path, "email_attachment"])

            # Gather notes
            nts = notes_by_lead.get(lead_id, [])

            # Gather business cards + manifest
            bcs = cards_by_lead.get(lead_id, [])
            for c in bcs:
                file_name = c.get("File Name", "")
                first_col_id = c.get("Id", "")
                disk_name = f"{first_col_id}"  # business cards already store as <Id>_<File Name>
                # If not already containing filename, append
                if file_name and not disk_name.endswith(file_name):
                    disk_name = f"{disk_name.split('_')[0]}_{file_name}"
                abs_path = os.path.abspath(os.path.join(args.attachments, disk_name))
                manw.writerow(["BusinessCard", first_col_id, file_name, abs_path, "business_card"])

            # Lead image best-effort resolve
            img_path = None
            lead_img = lead.get("Lead Image") or ""
            if lead_img and args.record_images:
                try_path = os.path.join(args.record_images, lead_img)
                if os.path.exists(try_path):
                    img_path = os.path.abspath(try_path)
                    manw.writerow(["Lead", lead_id, lead_img, img_path, "lead_image"])

            bundle = LeadBundle(
                lead=lead,
                emails=ems,
                notes=nts,
                business_cards=bcs,
                users={
                    k: v
                    for k, v in {
                        lead.get("Lead Owner.id", ""): users_by_id.get(lead.get("Lead Owner.id", "")),
                        lead.get("Created By.id", ""): users_by_id.get(lead.get("Created By.id", "")),
                        lead.get("Modified By.id", ""): users_by_id.get(lead.get("Modified By.id", "")),
                    }.items()
                    if k and v
                },
                lead_image_path=img_path,
            )
            fjson.write(json.dumps(asdict(bundle), ensure_ascii=False) + "\n")

            count += 1
            if args.limit and count >= args.limit:
                break

    print(f"Wrote {out_jsonl}\nWrote {out_manifest}\nWrote {out_warnings}")


if __name__ == "__main__":
    main()

