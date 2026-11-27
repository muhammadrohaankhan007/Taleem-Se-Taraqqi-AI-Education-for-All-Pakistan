# Data Gaps Log

*Last Updated: 2026-11-27*

Per Rule 3: every district fact must come from a cited official document with year, page/table, and retrieval date. Where official data is not yet extracted or a source is unreachable, the UI displays **"Data pending"** and the gap is recorded here.

| Scope | Missing Data | Reason | Planned Resolution |
| :--- | :--- | :--- | :--- |
| Tier-A Districts (Multan, Rahim Yar Khan, Larkana, Thatta, Karachi) | Official crop areas, production, yields, livestock counts, AMIS market rates, SMEDA studies | Phase B data pipeline not yet executed | Extract from PBS Ag Census 2024-25, Punjab BoS PAS, Sindh BoS, AMIS, SMEDA in Phase B |
| Punjab Crop Reporting Service (`crs-agripunjab.punjab.gov.pk`) | District-wise Kharif/Rabi final estimates | DNS resolution failed (`The remote name could not be resolved`) on 2026-11-27 | Check `agripunjab.punjab.gov.pk` and `bos.punjab.gov.pk` in Phase B; if unavailable, list exact manual downloads in `HUMAN_TODO.md` |
| Tier-B Districts (rest of Punjab & Sindh) | Detailed district profiles | Phase A covers district directory only; Tier B shows honest banner | Populate available provincial/district extracts in Phase B |
| Tier-C Provinces (KP, Balochistan, GB, AJK, ICT) | District lists & profiles | Phase A starts with complete Punjab & Sindh per Section 5.1 | Add remaining provinces in same schema after Phase A |
