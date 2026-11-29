# Add a new project to the profile

1. Save a screenshot as `scripts/profile/shots/<id>.jpg` (about 1200 px wide).
2. Add an entry to `scripts/profile/projects.json`:

   ```json
   {
     "id": "cafe-finder",
     "name": "Cafe Finder",
     "screenshot": "cafe-finder",
     "line": "Finds good cafes near you",
     "tools": ["js", "html", "css"],
     "building_now": true,
     "link": "https://github.com/assumie/cafe-finder"
   }
   ```

   `tools` uses the short keys in `LABEL` in `build.py` (for example `python`, `flask`, `mysql`, `js`, `three`).
   To add a new tool, add its key to `LABEL`, and its logo to `icons.json` (from Simple Icons) or a two-letter badge to `MONO`.
   Leave `screenshot` as `null` if you have none, and `link` as `null` if the code is private.
3. Run `python scripts/profile/build.py`. It redraws every picture, the animated skill map and `README.md`.
4. Commit and push.
