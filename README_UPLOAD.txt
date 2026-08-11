UPLOAD THESE FILES TO aurionglobal.online
========================================

Goal: make the EPMS self-update check live.

1. Create a folder (or WordPress path) named:  /epms/

2. Upload these two files so they are publicly reachable at:

   https://aurionglobal.online/epms/version.json
   https://aurionglobal.online/epms/content-pack-1.4.0.json

3. After upload, test in a browser:
   - Open https://aurionglobal.online/epms/version.json
   - You should see pure JSON (not a WordPress page)

4. Then in the Companion:
   - CLI: run python main.py → option 9 (Check for Updates)
   - PWA: click "Check for content updates"

That is all that is required to make the update loop live.
