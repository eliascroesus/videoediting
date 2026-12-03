# MW Trades 1: story by the car door (56 s, two clips joined)

## Both versions
- `mw-trades-1-story_edit.mp4`: wide 16:9 (1920x1080)
- `mw-trades-1-story_edit_9x16.mp4`: vertical 9:16 (1080x1920) for Reels / TikTok / Shorts

## How it was made
- Same look as the Idris edits (same letters and glow, words behind the speaker, word by word on
  his voice), with smooth zooms between framings; the background dims while words are up so the
  glow shows in daylight; natural colours, fairly raw; crisp cleaned voice; music ducked; -14 LUFS.
- Source: `IMG_0035.MOV` + `IMG_0036.MOV` (iPhone, 1080p HDR), uploaded in the chat, kept in `raw-videos/vsl2/` (not in git).
- The HDR footage is first converted to normal colours and cut into `work/mw1_src.mov`:
  IMG_0035 from 5.75 s for 22.30 s, then IMG_0036 from 0.30 s for 34.05 s, joined; video filter `zscale=t=linear:npl=100,format=gbrpf32le,tonemap=tonemap=hable,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=1.12`.
- Then: `python3 tools/matte.py work/mw1_src.mov work/mw1_matte.mp4 "scale=1280:720"`,
  `python3 tools/blueglow.py mw1 all` (wide) and `python3 tools/blueglow.py mw1v all` (vertical).
- Edit decisions: `tools/mw_edits.py`.
- Music: "Me And The Devil" (instrumental), supplied by the owner (copyrighted song).

## Words on screen (please check the Swedish spelling)
- **MW TRADES**
- För två år sedan pluggade jag till **ingenjör** i Göteborg.
- **DUBAI**
- **MEMECOINS**
- **3000 DOLLAR**
- alltså en **avkastning**
- Om jag kan göra det **EN GÅNG,** varför inte **VARJE DAG?**
- satsa på detta **fullt ut.**
- Plugga en femårig **INGENJÖRSUTBILDNING** (red)
- det jag tjänar på **en dag.**
- **WHATSAPP**
- boka in ett **möte.**
