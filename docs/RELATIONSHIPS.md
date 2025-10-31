# Data Relationships (Zoho CRM Backup)

- Lead key: `Leads_001.csv`.`Record Id` (e.g., `zcrm_...`).
- Users: `Lead Owner.id`/`Created By.id`/`Modified By.id` → `Users_001.csv`.`Record Id`.
- Emails: `Emails_001.csv` rows where `Module` = `Leads` and `Record Name.id` = lead `Record Id`.
- Email attachments: `Attachments_001.csv`.`Parent.id` = email `Record Id`. File path in `unzipped/Attachments/` is `<Attachments.Record Id>_<File Name>`.
- Notes: `Notes_001.csv` where `Parent Id.Module` = `Leads` and `Parent.id` = lead `Record Id`.
- Business card images: `Business Card images_Leads_C_001.csv`.`Parent.id` = lead `Record Id`. Files in `unzipped/Attachments/` as `<Id>_<File Name>` (first column + original name).
- Lead image (avatar): `Leads_001.csv`.`Lead Image` likely maps to a file in `unzipped/RecordImages/` (filename stored in the field), when present.
- Custom lookups (Industry): `Industry..id`/`Industry_.id` link to `Industry_C_001.csv`.`Record Id` (if used).

Known gaps in backup
- Some `Emails_001.csv` rows have `Has Attachment = true` but no corresponding `Attachments_001.csv` rows with `Parent.id` = email `Record Id`. Treat as “attachment unavailable in backup”.

Concrete example
- Lead `zcrm_569229000000478101`:
  - Emails: 2 rows linked by `Record Name.id`.
  - Business cards: 2 rows; files: `7dng458d..._IMG_0041.jpeg`, `7dng4cb1..._IMG_0042.jpeg` in `unzipped/Attachments/`.
  - Email attachments: none present in `Attachments_001.csv` for the related email IDs.
