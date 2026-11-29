# Supervisor Q&A — 12 Likely Questions & Honest Answers

### 1. Where did all the district crop, livestock, and population numbers come from?
Every single number was programmatically extracted from 11 official Pakistani government PDFs downloaded into `data-pipeline/raw/` with SHA-256 hashes in `data-pipeline/raw/manifest.json`:
- **PBS 7th Population & Housing Census 2023** (Table 1 for Punjab, Sindh, KP, Balochistan, ICT)
- **PBS 7th Integrated Agricultural Census 2024–25** (Table 7.1 Country & Provincial Reports)
- **MNFSR Crops Area & Production (District Wise) 2024–25**

### 2. How do we know the extracted numbers are accurate and not hallucinated?
We built an independent auditor (`data-pipeline/audit_spotcheck.py`) that uses a completely different PDF library (`pdfplumber` instead of `pypdf`) and does not import the extractors. On a fixed-seed sample of 40 facts across all 5 regions, it passed **40/40 (0 FAIL)** and printed raw PDF lines for eye-checking Rahim Yar Khan, Multan, Larkana, Peshawar, and Quetta (`data-pipeline/reports/spotcheck.md`). It also caught 7 real district spelling aliases (like `M. Garh` and `Sawabi`), which we fixed.

### 3. Why do some districts show "Data pending" for crops or market prices?
Because we refuse to invent numbers. Sixteen urban or newly split districts (such as Karachi sub-districts and Upper/Lower Chitral) do not have separate rows in MNFSR CAP 2024–25, and GB/AJK are outside PBS Table 1. Similarly, live AMIS mandi prices are not static PDFs. Wherever official data is absent, the UI displays **"Data pending"** and shows verified provincial context instead.

### 4. Are the Urdu and Sindhi translations verified by native speakers?
Not yet — and we say so openly. Every translation file and all 62 lessons carry `review_status: "ai_draft"` and display a visible **"AI draft – pending native review"** badge in the UI. Every file is tracked in `CONTENT_REVIEW.md` for human sign-off before any real pilot.

### 5. How do you ensure Health & Safety content does not give dangerous medical advice?
Three layers of protection:
1. Every Health & Safety lesson is strictly educational awareness (handwashing, boiling water, danger signs, EPI vaccines) with **zero medicine dosages, zero chemical/chlorine drop counts, and zero diagnosis**, and ends with a mandatory **"When to Get Professional Help"** box (`Rescue 1122 / BHU / RHC / LHW`).
2. We deleted the legacy `WaterPurifierTool.tsx` file that had unverified chlorine drops.
3. A deterministic TypeScript **Safety Rule Engine** (`safetyEngine.ts`) flags emergencies and refuses dosage, chlorine/bleach/pesticide quantity, and diagnosis queries in English, Urdu, and Sindhi (verified by automated Vitest tests).

### 6. Where is user data stored? Is there a backend database?
No cloud database yet. **Firebase** is used strictly for optional Google Sign-In. Learner profiles, placement levels, mastery scores, and spaced review schedules are stored locally in the browser's **`localStorage`** (with JSON export and full delete in Settings). District statistics are static JSON bundled into the build. `backend/` is not used in this prototype.

### 7. How do you protect children's privacy?
Children never need an email address, phone number, or Google account. One adult (parent, guardian, or teacher) creates up to 6 learner profiles under a single Family Learning Account, with a plain-language **Guardian Consent** step required for any child profile. No GPS is collected — district selection is manual.

### 8. How does the learning engine adapt to each learner?
A short **Per-Subject Placement Check** (`/placement`) sets independent starting levels for Languages (`L0`/`L1`) and Math (`L1`/`L2`/`L3`). Lessons unlock via prerequisites, require **>= 80%** (4/5 or 5/5) on the mastery quiz to pass, trigger **targeted remediation** below 80%, and schedule passed skills into a deterministic **Leitner spaced review queue** (`1, 3, 7, 14, 30` days).

### 9. Are the Business Hub calculators using real market prices?
No — they carry a visible **"Practice tool — your numbers, not real prices"** banner. The learner types their own costs, quantities, and local prices, and deterministic unit-tested code computes Profit & Loss, Break-Even, Monthly Budget, and local Pakistani unit conversions (`maund`, `seer`, `acre`, `kanal`, `marla`). The District Opportunity Finder explicitly warns: *"This shows what your district produces. It is not a business recommendation or a profit guarantee."*

### 10. Does it work on low-end phones and slow/offline rural connections?
Yes, with caveats. The layout is tested at `390×844` phone width with zero horizontal scroll, all Urdu/Sindhi fonts are bundled locally (zero external CDN), routes and all 62 lessons are lazy-loaded into small chunks, and failed lesson loads show a friendly retry button. Full offline PWA service-worker caching is planned for the production release phase.

### 11. What does it cost to host this prototype?
**Zero (free tier)** for this prototype: static frontend hosting on Vercel Free Tier, optional Firebase Authentication (free tier for Google Sign-In), and zero paid API calls or database bills.

### 12. How does this become a real field-ready mobile app?
1. Complete native-speaker and subject-expert review of `CONTENT_REVIEW.md` and record human Urdu/Sindhi audio.
2. Add **Phase E** (facilitator/parent dashboards and a safety-gated Ustad tutor) plus a lightweight cloud sync backend (e.g., Firestore or Postgres) for multi-device family sync.
3. Wrap as an offline-first **PWA** (service worker + IndexedDB) or resume the parked Flutter app in `mobile/` consuming the exact same validated JSON lesson & district schemas.
