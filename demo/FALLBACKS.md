# Demo Fallbacks & Troubleshooting Plan

Use this quick checklist if anything goes wrong during the live supervisor demo.

---

## 1. If Wi-Fi or Mobile Internet Fails
Run the exact production build locally on your laptop with zero internet required (all fonts, 136 district JSONs, and 62 lessons are bundled locally):
```powershell
cd D:\dev\taleem-se-taraqqi\web
npm run preview -- --host 127.0.0.1 --port 4173
```
Then open `http://127.0.0.1:4173` in Chrome. Every route, font, district table, calculator, and lesson works 100% offline.

---

## 2. If Google Sign-In Fails or Takes Too Long
Common reasons: Vercel domain not yet added to Firebase Authorized Domains, third-party cookies blocked, or slow campus Wi-Fi.
- **Immediate Fallback:** On `/auth`, simply type a name into **"Adult / Account holder name"** and click **"Continue with Demo Sign-In (Local Only)"**.
- Explain honestly: *"Firebase is used only for Google sign-in; when offline or unconfigured, the app transparently runs in local DEMO mode without ever faking a Google login screen."*

---

## 3. If Browser Audio (TTS) Does Not Speak Urdu or Sindhi
- Desktop Windows/macOS and many Android phones do not ship native `sd-PK` or `ur-PK` system voices.
- Point to the yellow **SpeechNoticeBadge** at the top of the screen: *"We detect missing browser voices automatically and switch to honest text mode instead of failing silently."*

---

## 4. If Urdu / Sindhi Fonts Look Unusual on a Specific Device
- All fonts (`Inter`, `Noto Naskh Arabic`, `Noto Nastaliq Urdu`) are bundled directly inside `web/dist/assets/*.woff2` (zero external Google Fonts CDN).
- If a low-RAM phone struggles with Nastaliq, open **Settings** (`/settings`) and confirm **Urdu script style** is set to **Naskh (readable default)**.

---

## 5. If Both Laptop and Phone Are Unavailable (Slides / Screenshots Backup)
Show the pre-captured phone-width (`390×844`) production screenshots in `demo/screenshots/`:
- Landing: `phone-landing-{en,ur,sd}.png`
- Auth & Onboarding: `phone-auth-{en,ur,sd}.png`, `phone-onboarding-{en,ur,sd}.png`
- Cited District Hub: `phone-district-{en,ur,sd}.png`
- Curriculum & Lesson: `phone-curriculum-{en,ur,sd}.png`, `phone-lesson-{en,ur,sd}.png`
- Business & Health Hubs: `phone-business-{en,ur,sd}.png`, `phone-health-{en,ur,sd}.png`
