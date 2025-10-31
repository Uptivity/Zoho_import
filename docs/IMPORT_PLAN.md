# Import Module Plan

## Goals
- Assemble full Lead records from Zoho backup: core fields, emails (+email attachments when present), notes, business card images, and ownership metadata.
- Produce machine‑readable output (JSON Lines + file manifest) ready for ingestion into the new CRM.

## Architecture
- Parser layer: CSV readers for Leads, Emails, Attachments, Notes, Business Cards, Users.
- Index layer: dictionaries keyed by IDs for fast joins.
- Assembler: per‑lead aggregator building a normalized model.
- Output: `work/<run>/leads.jsonl` and `work/<run>/files_manifest.csv` with absolute or repo‑relative paths.

## CLI Design (scripts/import_leads.py)
- `--data`: path to `unzipped/Data`
- `--attachments`: path to `unzipped/Attachments`
- `--record-images`: path to `unzipped/RecordImages`
- `--out`: output folder (created if missing)
- `--limit`: optional max leads

## Linking Rules
- Emails: `Emails.Record Name.id` + `Module='Leads'` → `Leads.Record Id`.
- Email attachments: `Attachments.Parent.id` = `Emails.Record Id`; file path `<Attachments.Record Id>_<File Name>`.
- Notes: `Notes.Parent.id` where `Parent Id.Module='Leads'`.
- Business cards: `Business Card images_Leads_C.Parent.id` = Lead; file `<Id>_<File Name>`.
- Users: resolve `Lead Owner.id` etc. via `Users.Record Id`.
- Lead image: best‑effort from `Leads.Lead Image` → `RecordImages/`.
- Gaps: when `Emails.Has Attachment=true` but no `Attachments` rows, record a warning and continue.

## Output Shape (example)
- Lead JSON object with: core fields, owner, emails[{core, attachments[]}], notes[], business_cards[{row, file_path}], lead_image_path.
- Files manifest: `source_module,record_id,file_name,abs_path,category (email_attachment|business_card|lead_image)`.

## Validation & Logging
- Count mismatches (dangling references, missing files). Emit `run.log` and a `warnings.csv`.

## Next Steps
- Implement parser/index/assembler skeletons.
- Add unit tests on small fixtures mirroring the real structure.
- Add an adapter layer for loading into the new CRM (post‑export phase).
