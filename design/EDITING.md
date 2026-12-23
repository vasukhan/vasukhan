# Editing this profile

**Change words.** Everything except the header and the section headings is plain text in `README.md`.

**Link a project.** Change its title to `**[Title](https://github.com/vasukhan/repo-name)**`.

**Add a project.** In `README.md`, copy one project block, from `<img>` to `<br clear="left">`. Three unused pictures are ready in `assets/`:

- `project-spare-soft-robot.svg`
- `project-spare-learning.svg`
- `project-spare-signal.svg`

**Change the header, headings, colors or pictures.** Edit the settings at the top of `design/draw.py`, then run:

```
pip install fonttools uharfbuzz
python design/draw.py
```

A new section heading goes in the `HEADINGS` list. Then copy a heading block in `README.md` and change its file names and alt text.

The typeface is Familjen Grotesk, under the Open Font License in `design/OFL.txt`.
