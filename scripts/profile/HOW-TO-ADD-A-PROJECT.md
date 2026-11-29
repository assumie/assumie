# Add a new project to the profile

1. Save one to three screenshots in `scripts/profile/shots/` (about 1200 px wide), for example `cafe-finder.jpg` and `cafe-finder-2.jpg`.
2. Add an entry to `scripts/profile/projects.json`:

   ```json
   {
     "id": "cafe-finder",
     "name": "Cafe Finder",
     "screenshot": "cafe-finder",
     "gallery": ["cafe-finder", "cafe-finder-2"],
     "line": "Finds good cafes near you",
     "tools": ["js", "html", "css"],
     "building_now": true,
     "link": "https://github.com/assumie/cafe-finder"
   }
   ```

   `tools` uses the short keys in `LABEL` in `build.py` (for example `python`, `flask`, `mysql`, `js`, `three`).
   To add a new tool, add its key to `LABEL`, and its logo to `icons.json` (from Simple Icons) or a two-letter badge to `MONO`.
   `gallery` is the list the card slides through; `screenshot` is the one shown in the skill map.
   Leave `screenshot` as `null` if you have none, and `link` as `null` if the code is private.
3. Run `python scripts/profile/build.py`. It redraws the moving hero, the moving cards, the animated skill map and `README.md`.
   To change what the terminal types, edit `LINES` in `hero.py` (for example when a project moves from building to done).
4. Commit and push.
