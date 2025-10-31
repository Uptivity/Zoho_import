# TODO: Zoho Backup → Lead Importer

- [ ] Implement CSV parsers for: Leads, Emails, Attachments, Notes, Business Card images, Users.
- [ ] Build indices:
  - [ ] `emails_by_lead[lead_id] -> [email_rows]`
  - [ ] `attachments_by_email[email_id] -> [attachment_rows]`
  - [ ] `notes_by_lead[lead_id] -> [note_rows]`
  - [ ] `cards_by_lead[lead_id] -> [card_rows]`
  - [ ] `users[user_id] -> user_row`
- [ ] Assembler: construct per‑lead JSON with linked entities and file paths.
- [ ] Output writers: `leads.jsonl`, `files_manifest.csv`, `warnings.csv`, `run.log`.
- [ ] CLI args: `--data`, `--attachments`, `--record-images`, `--out`, `--limit`.
- [ ] Handle gaps: Emails with `Has Attachment=true` but no `Attachments` rows → warning entry.
- [ ] Unit tests on fixtures under `tests/fixtures/`.
- [ ] Documentation polish: update `docs/RELATIONSHIPS.md` if new fields encountered.
- [ ] Verify example lead `zcrm_569229000000478101` end‑to‑end.
