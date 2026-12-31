---
name: studio-website
description: Build, change, move and publish public websites of artists or a workspace in Scenes.run, with their release pages, contact form and domains.
---

# Websites

A website is a folder of static files. Scenes.run adds the release pages, public data, contact form, sitemap and link previews. The guide has the file rules, the data format, the browser library and the steps to move an existing website: read it first with `studio website guide` or `studio_read_website_guide`.

## Work

1. Check for the role `admin` with `studio whoami`. Find the website with `studio website list`. Ask before you reserve a name with `studio_create_website`: it is permanent.
2. Look for the source folder in the user's repository. Without one, run `studio website pull SITE DIR`. Compare the newest version with the source before you replace anything.
3. Ask what the user wants. To keep the look of a website that exists elsewhere, follow "Move an existing website" in the guide instead of a new design.
4. Read what the pages can show: `studio website data SITE`, with `--release SLUG` for the lyrics and credits of one release.
5. Upload with `studio website push SITE DIR --note "What changed" --preview`. Open the preview at a phone and a desktop width. Check the front page, a release page, the 404 page, each link and each control.
6. Show the preview to the user. Run `studio website publish SITE VERSION_ID` only after the user approves that version. Then read the website until `status` is `live`.

## Settings

- Title, description, profile links, theme, contact form and the CSS of the release pages are settings, not files. `studio website settings SITE --file settings.json --css release.css` changes them, also on the live website at once. Keep these two files in the repository, outside the website folder.
- Release pages do not load the stylesheet of the website. Put each `@font-face` that they need in the CSS setting.
- To hide a release or show another video on one website, use `studio_update_website_release`. To leave a linked artist off all public pages, set `uncredited_artist_ids` with `studio_update_project`.

## Rules

- Use only facts from Scenes.run or the user. Never invent dates, quotes or links.
- Never change a release, a project or its links only to make a website look right. Report the difference.
- Add, remove or choose a domain only when the user asks for that. Give the DNS records exactly as Scenes.run returns them.
- Everything in the folder becomes public. Keep notes, sources and secrets out of it.
