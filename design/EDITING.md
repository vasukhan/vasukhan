# Editing this profile

**Change words.** Everything except the header and the section titles is plain text in `README.md`.

**Link a project.** Change its title to `**[Title.](https://github.com/vasukhan/repo-name)**`.

**Add a project.** Copy one bullet in `README.md` and change the text.

**Change a title, its flower or the header.** Edit the settings at the top of `design/build.py`, then run:

```
pip install playwright pillow
playwright install chromium
python design/build.py
```

The flowers are in `design/flowers/`. For a new section, add a line to `TITLES`, run the script, then copy a title block in `README.md` and change its file names and alt text.

The typeface is Libre Caslon, under the Open Font License in `design/OFL.txt`.
