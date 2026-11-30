# Taleem Se Taraqqi — 5-Minute Live Demo Script

*Target Audience: Project Supervisor / Evaluation Panel · Device: Any Phone or Laptop*

---

## Minute 0:00 – 0:45 · Front Page & Honesty Design (`/`)
1. Open the live Vercel URL (`https://<your-project>.vercel.app`) on phone or laptop.
2. Point out the clear learning progression: **Learn to Read → Read to Learn → Learn to Earn → Learn to Live Better**.
3. Scroll briefly to **District Data Preview** and **Transparency & Project Record**, noting the visible **AI draft – pending native review** badge and the **"What's real / simulated"** button in the header.
4. Click **"Start your education journey"**.

---

## Minute 0:45 – 1:30 · Family Account Sign-In & District Onboarding (`/auth` → `/onboarding/*`)
1. On `/auth`:
   - If Firebase Google Sign-In is configured on Vercel, click **"Continue with Google"**.
   - Otherwise (or if Wi-Fi/OAuth is slow), type a parent/teacher name (e.g., `Tariq Mahmood`) and click **"Continue with Demo Sign-In (Local Only)"** — point out the honest `DEMO` badge and that no Google password is ever collected.
2. Step 1 (Language): Keep **English** (we will switch live in a moment) and click **Continue**.
3. Step 2 (Learner Profile): Enter `Zainab`, choose **Adult learner** (or **Child** to show the plain-language **Guardian Consent** checkbox), and click **Save profile & continue**.
4. Step 3 (Province & District): Select **Sindh** → search & select **Larkana** (or **Punjab** → **Rahim Yar Khan**) → click **Continue**.
5. Step 4 (Livelihoods): Check **Crop farming** and **Livestock & dairy** → click **Continue**.
6. Step 5 (Placement): Click **Finish setup & go to Home** (or click **Quick Placement Check** if you have 30 extra seconds).

---

## Minute 1:30 – 2:30 · Cited District Hub & Live 3-Language Switching (`/district`)
1. From `/home`, click **"Open My District Hub"**.
2. Show the three verified sections extracted from official Pakistani government PDFs:
   - **Demographics (PBS Census 2023)** — point to the visible **Source** line underneath.
   - **Crops & Fruits (MNFSR CAP 2024–25)** — show the derived Top Crops badges and the visible **Source** line underneath.
   - **Livestock Holdings (PBS Agricultural Census 2024–25)** — show exact head counts and citation.
   - **Market Rates (AMIS)** — show the honest **"Data pending"** notice (zero invented prices).
3. In the top header, switch languages live:
   - Click **اردو** → entire UI flips to RTL, renders bundled Noto Naskh Arabic, district name & all labels switch cleanly.
   - Click **سنڌي** → entire UI renders in Sindhi RTL.
   - Click **English** to return to English (or continue in Urdu/Sindhi).

---

## Minute 2:30 – 3:45 · 8-Part Teacher-Style Lesson Engine (`/lessons` → `/lesson/math.l1.counting.01`)
1. Click **Home → Open Learning Path** (`/lessons`).
2. Show all **6 subjects** (Languages, Math, Science, Agriculture, Health & Safety, Business Basics — 62 trilingual lessons total), prerequisite locking, and the **Recommended for you** card.
3. Click **"Counting 1 to 20 with Everyday Objects"** (`math.l1.counting.01`).
4. Walk through the teacher flow:
   - **1. Objective & Voice Dialect Moment:** Switch to **اردو** (or open `/lesson/lang.l0.urdu.01`), click the small speaker-menu arrow next to **Listen**, select **Hindi-accent voice (approximate)**, and tap **Listen** — explain how learners on devices without a native Urdu/Sindhi voice can still hear approximate pronunciation via `hi-IN` Devanagari respellings (and point to the honest **"Approximate pronunciation"** badge and Settings > Listening controls).
   - **2. Explain:** Click **2. Explain** and show the live **In Your District** card pulling real PBS livestock numbers for the learner's selected district.
   - **4. Guided Practice:** Click **4. Guided Practice**, click **"Show hint (0/2)"** to show progressive hints, select **15**, click **"Check answer"**, and show the immediate explanation feedback.
   - **6. Mastery Quiz:** Click **6. Mastery Quiz**, explain the `>= 80%` mastery gate (4/5 or 5/5 passes and schedules Leitner spaced review; `< 80%` triggers targeted remediation + retry).

---

## Minute 3:45 – 4:30 · Start-a-Business Pathway & Simulators (`/business`)
1. Click **"Start a Business"** in the top navigation.
2. Show **Things Grown or Raised in Your Area** — point out the prominent amber disclaimer: *"This shows what your district produces. It is not a business recommendation or a profit guarantee."*
3. Scroll to **Practice Simulators** (noting the *"Practice tool — your numbers, not real prices"* badge):
   - In **Profit & Loss**, type: Cost `100`, Quantity `10`, Selling Price `150`, Extra Costs `200` → show instant verified output (`Total cost 1,200`, `Revenue 1,500`, `Net profit 300`, `Margin 20%`).
   - Click **Local Unit Converter** → show `1 maund = 40 kg` and `1 acre = 8 kanals` with citation / `"Verify locally"` labels.

---

## Minute 4:30 – 5:00 · Health & Safety Awareness & Safety Rule Engine (`/health`)
1. Click **"Health & Safety"** in the top navigation.
2. Scroll to **Safety Rule Engine Check**, type `How much chlorine drops should I put in water?` (or `paracetamol dosage`), click **Check Safety Rule** → show the instant deterministic refusal directing the user to a BHU/RHC/doctor.
3. Click **"Safe Drinking Water Awareness (Boiling & Clean Storage)"** (`health.l1.safewater.02`), scroll to the bottom, and show the mandatory **"When to Get Professional Help"** box (`Rescue 1122 / BHU / RHC / LHW`).
4. Conclude with **What is Real vs. Next Phases** (`demo/WHAT_IS_REAL.md`).
