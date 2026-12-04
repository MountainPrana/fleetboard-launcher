# Fleetboard launcher

The home-screen icon for the NOLS Rocky Mountain Fleetboard phone link.

Google shows an Apps Script web app inside a frame on its own page, so a phone's "Add to Home Screen" only sees Google's page and its default icon. This small page, served by GitHub Pages, carries the Fleetboard icon and sends you straight on to Fleetboard.

- **Open Fleetboard:** `https://mountainprana.github.io/fleetboard-launcher/`
- **Put it on a home screen:** `https://mountainprana.github.io/fleetboard-launcher/?setup` shows the steps for iPhone and Android. The shortcut it saves opens Fleetboard directly.

**On iPhone, leave Open as Web App on** (the iOS 26 default). The icon then shows the Fleetboard picture, and the launcher hands Fleetboard over to Safari (`x-safari-https://`, iOS 17+), where the person is already signed in. Fleetboard can't run inside the web app itself: a web app keeps its own sign-in, and leaving it for the NOLS Microsoft phone-call check reloads the sign-in into error AADSTS900561. If the handoff doesn't work (older iPhones), the page says to add the icon again with Open as Web App off; that bookmark opens in Safari but gets a letter tile instead of the icon.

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
