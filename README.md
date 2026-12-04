# Fleetboard launcher

The home-screen icon for the NOLS Rocky Mountain Fleetboard phone link.

Google shows an Apps Script web app inside a frame on its own page, so a phone's "Add to Home Screen" only sees Google's page and its default icon. This small page, served by GitHub Pages, carries the Fleetboard icon and sends you straight on to Fleetboard.

- **Open Fleetboard:** `https://mountainprana.github.io/fleetboard-launcher/`
- **Put it on a home screen:** `https://mountainprana.github.io/fleetboard-launcher/?setup` shows the steps for iPhone and Android. The shortcut it saves opens Fleetboard directly.

**On iPhone, add it with Open as Web App turned off** (iOS 26 turns it on by default). As a web app the icon keeps its own sign-in, and the NOLS Microsoft sign-in can't finish there: leaving to answer the phone-call check reloads it into error AADSTS900561. Opened that way, the page now explains the fix instead of starting the sign-in.

Opening Fleetboard still needs a NOLS Google sign-in; this repository holds no code or data, only the page, the icons and the phone link.

## Files

| File | What it is |
|---|---|
| `index.html` | The launcher. `FLEETBOARD_URL` near the bottom is the phone link (Deploy → Manage deployments → Web app URL). |
| `manifest.webmanifest` | Name and icons for Android |
| `icon-*.png` | The smoked-glass icon: 180 (iPhone), 192 and 512 (Android), 1024 (master), 64 and 32 (browser tab) |
| `maskable-*.png` | Android icons with the mark inside the circle-crop safe area |
| `tools-render-icon.py` | Draws the icons from the NOLS Rocky Mountain logo PNG: `python3 tools-render-icon.py logo.png outdir` |

The code itself is in the private `MountainPrana/fleetboard` repository. A new deployment of the web app (not a new version of the same one) changes the phone link: update `FLEETBOARD_URL` when that happens. Phones keep the icon they saved, so after changing the icon, delete the shortcut and add it again.
