# MW Trades 2: back of the car (33 s)

## Both versions
- `mw-trades-2-car_edit.mp4`: wide 16:9 (1920x1080)
- `mw-trades-2-car_edit_9x16.mp4`: vertical 9:16 (1080x1920) for Reels / TikTok / Shorts

## How it was made
- Same look as the Idris edits (same letters and glow, words behind the speaker, word by word on
  his voice), with smooth zooms between framings; the background dims while words are up so the
  glow shows in daylight; natural colours, fairly raw; crisp cleaned voice; music ducked; -14 LUFS.
- Source: `IMG_0038.MOV` (iPhone, 1080p HDR), uploaded in the chat, kept in `raw-videos/vsl2/` (not in git).
- The HDR footage is first converted to normal colours and cut into `work/mw2_src.mov`:
  IMG_0038 from 6.40 s for 33.10 s; video filter `zscale=t=linear:npl=100,format=gbrpf32le,tonemap=tonemap=hable,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=1.12`.
- Then: `python3 tools/matte.py work/mw2_src.mov work/mw2_matte.mp4 "scale=1280:720"`,
  `python3 tools/blueglow.py mw2 all` (wide) and `python3 tools/blueglow.py mw2v all` (vertical).
- Edit decisions: `tools/mw_edits.py`.
- Music: "Me And The Devil" (instrumental), supplied by the owner (copyrighted song).

## Words on screen (please check the Swedish spelling)
- **MW TRADES**
- För exakt två år sen satt jag i ett **klassrum** i Göteborg.
- **MEMECOIN**
- en avkastning på **3000 dollar**
- Om jag kan göra det **EN GÅNG,** varför inte **VARJE DAG?**
- **DUBAI**
- för att satsa **fullt ut**
- Om jag kan göra det så kan **ni också.**
- **WHATSAPP**
- Så hörs vi **där.**
