# Notes for Claude: video editing repo

- **Read `STYLE.md` before editing anything.** It defines the "Blue Glow" style (glowing blue/red
  keyword text that sits on the studio wall behind the speaker, mixed with Iman Gadzhi-style pacing).
- The owner is not technical: explain in plain language, and give exact copy-paste text when he
  has to do something.
- Raw footage is uploaded in the browser to GitHub Releases (up to 2 GB per file):
  - `idris-vsl-raw`: the 4 raw VSL videos for Idris.
  - `idris-larp-pictures`: Idris's "larp" clips (lifestyle / proof B-roll) and pictures.
  - List files: `gh api repos/eliascroesus/videoediting/releases/tags/<tag> --jq '.assets[].name'`
  - Download: `curl -L -o raw-videos/<file> https://github.com/eliascroesus/videoediting/releases/download/<tag>/<file>`
    (spaces in file names become dots on GitHub).
- Clips sent in the chat (not on a Release) are kept in `raw-videos/vsl2/` (git-ignored): the three
  "MW Trades" clips (iPhone HDR, upright 1080p). Their edits are in `tools/mw_edits.py`; the
  `mw-trades-*_edit.md` notes say how the HDR footage is converted and joined first.
- Finished edits go in `edited-videos/<name>_edit.mp4` with a `<name>_edit.md` next to it
  (video files are stored with Git LFS, see `.gitattributes`).
- The render engine, music and sound-effect library from earlier projects live in the public repo
  `eliascroesus/rickyvideoediting` (`main` branch: `tools/`, `assets/`). Its own `STYLE.md` is for a
  different creator (orange/gold, "keep it raw"); do not apply that look here.
