# HUMAN TODO — Deployment, Firebase & Review Checklist

*Last Updated: 2026-12-06 (Trilingual Explanatory Voice Guide + Open-Source TTS Hook)*

---

## 1. Set Up Firebase Google Sign-In (Optional — App Works in `DEMO` Mode Without It)
> **Storage Honesty:** Firebase is used **only** for Google Sign-In. Learner progress stays in browser `localStorage`.

1. Go to [Firebase Console](https://console.firebase.google.com/) and click **Add project** (e.g., `taleem-se-taraqqi`).
2. In the left sidebar, open **Build → Authentication → Get started → Sign-in method** and enable **Google**.
3. Open **Authentication → Settings → Authorized domains** and add:
   - `localhost` (already present)
   - Your Vercel domain (e.g., `taleem-se-taraqqi.vercel.app` — add this right after Step 2 below creates your Vercel URL).
4. Open **Project Settings (gear icon) → General → Your apps → Web (`</>`)** → Register app → copy these 4 values:
   - `VITE_FIREBASE_API_KEY`
   - `VITE_FIREBASE_AUTH_DOMAIN`
   - `VITE_FIREBASE_PROJECT_ID`
   - `VITE_FIREBASE_APP_ID`
5. **For local testing:** copy them into `web/.env` (never commit `web/.env`; it is gitignored).
6. **For Vercel:** paste the exact same 4 variables into **Vercel Project Settings → Environment Variables** (check both **Production** and **Preview**), then click **Redeploy**.

---

## 2. Deploy Live Web Link on Vercel
1. Push your `feat/react-web-prototype` branch to GitHub (do **not** merge to `main` unless ready).
2. Go to [Vercel](https://vercel.com/new) and click **Import Git Repository** → select `taleem-se-taraqqi`.
3. Configure **Project Settings** carefully:
   - **Root Directory:** `web` *(click Edit and select `web`)*
   - **Framework Preset:** `Vite`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
   - **Node.js Version:** `20.x` or `22.x`
   - **Git Branch:** Either set `feat/react-web-prototype` as the **Production Branch** (in *Project Settings → Git*) OR use the automatic **Preview URL** generated for `feat/react-web-prototype`.
4. *(Optional)* Add the 4 `VITE_FIREBASE_*` environment variables under **Environment Variables**.
5. Click **Deploy**. `web/vercel.json` is already configured with the SPA rewrite so refreshing `/lesson/...`, `/business`, `/district`, or `/review` works cleanly without 404 errors.

---

## 3. Live URL Smoke Check (2 Minutes on Your Phone)
After Vercel finishes deploying, open the live URL on your phone and verify:
- [ ] Landing page loads cleanly with no horizontal scroll.
- [ ] Switching **English → اردو → سنڌي** flips RTL and renders bundled Urdu/Sindhi fonts cleanly.
- [ ] Sign in (Google or local `DEMO`), pick a district (e.g. Larkana or Rahim Yar Khan), open `/district`, and confirm real cited numbers appear.
- [ ] Open `/business` and `/lesson/math.l1.counting.01`, then press **Browser Refresh** to confirm `web/vercel.json` SPA routing works with zero 404.
- [ ] Open `/health` and test `How much chlorine drops` in the Safety Rule Engine.

---

## 4. Optional Local / Self-Hosted Open-Source TTS (`VITE_TTS_ENDPOINT`)
Browser `speechSynthesis` rarely ships native Sindhi (`sd-PK`) or Urdu (`ur-PK`) voices on desktop. The web app supports an optional open-source HTTP TTS server (such as **Piper** or **Meta MMS VITS** `facebook/mms-tts-urd` / `facebook/mms-tts-snd`):
1. Run a local synthesis server exposing `POST /tts` accepting JSON `{ "text": "...", "lang": "en" | "ur" | "sd", "rate": 0.9 }` and returning `audio/wav` or `audio/mpeg`.
2. Set `VITE_TTS_ENDPOINT=http://127.0.0.1:5002/tts` in `web/.env` (or Vercel Environment Variables if self-hosted over HTTPS with CORS enabled).
3. If `VITE_TTS_ENDPOINT` is unset or unreachable, the app automatically falls back to browser `speechSynthesis` and visible read-along captions with zero errors.

---

## 5. Human Content Review (Before Any Field Pilot)
- Have native Urdu/Sindhi speakers and subject/health experts review all `ai_draft` files listed in `CONTENT_REVIEW.md` (including `web/src/data/voiceGuidance.ts` and `web/src/content/lessons/**`) before removing the `"AI draft – pending native review"` notice.
