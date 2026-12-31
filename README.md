# Your website

## Put it online
1. Create a GitHub account. Your username becomes the address.
2. Create a public repository named exactly `USERNAME.github.io`.
3. "Add file" > "Upload files": drag in everything from this folder, then "Commit changes".
4. The `.github` folder is often hidden. If it did not upload, use "Add file" > "Create new file", name it `.github/workflows/update.yml`, and paste in that file's contents.
5. Settings > Actions > General > Workflow permissions: choose "Read and write permissions".
6. Open `https://USERNAME.github.io` after a few minutes.

## Update it
Edit `data.js` on GitHub (pencil icon) and commit. The website changes, and `CV.pdf` is rebuilt within a few minutes.
Each dated entry is `["when", "text", "link"]`. Keep the quotes, commas and brackets; this file must stay valid JSON after `window.SITE =`.

## Photo
Upload `photo.jpg`, then set `"photo": "photo.jpg"` in `data.js`.

## Automatic publications
Every Monday, works on your ORCID record that are not already listed are added. Add new papers to ORCID.
Citation and journal counts are under `stats` and are edited by hand.

## Privacy
This repository is public. Do not add phone numbers, date of birth, family details or referees' contacts to it.
