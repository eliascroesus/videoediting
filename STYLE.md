# Editing style guide: "Blue Glow" (Idris VSLs)

Target: a premium, $10k-budget look. It is a mix of two things:

1. **The blue glow kinetic-type style** from the reference frames (two-person podcast on a grey
   studio wall, huge glowing words living *inside* the room).
2. **Iman Gadzhi-style pacing and polish**: calm, cinematic, mature. Few effects, each one perfect.

Status: **v1, approved on the 4 Idris VSLs** (built from 3 reference frames, then corrected by the
owner's feedback, see "Owner feedback" at the bottom). Where an older rule below disagrees with
that section, the feedback section wins.

---

## 1. The one idea behind the style

The text is not a caption stuck on top of the video. It is **a neon sign hanging on the studio wall
behind the speaker**. Everything follows from that:

- Text sits **behind the people** (heads, hands and mics cover it). Needs a person cut-out per frame.
- Text **lights the wall**: a wide soft colour bloom spills onto the background around it.
- Text only goes where there is **empty wall** (negative space), never over a face.

## 2. Colour

| Role | Colour | Use |
|---|---|---|
| Hero blue (core) | `#1F6BFF` | The keyword. Positive / identity / "the answer" words |
| Blue highlight | `#6FA8FF` to `#A9CBFF` | Lighter centre of each letter and the diagonal sheen |
| Blue deep edge | `#0B45E0` | Outer parts of the letter gradient |
| Negative red (core) | `#FF3B3B` | Only for bad things: loss, mistake, "least", "broke" |
| Red highlight | `#FF8A80` | Centre of red letters |
| Support white | `#F4F6F8` | Thin connecting words |
| Wall (graded) | about `#8E948C` centre, `#5F665F` corners | Grey with a slight green/teal tint |

Rules:

- **One accent colour per shot.** Blue is the default. Red only when the meaning is negative.
- 60 / 30 / 10: wall and footage 60, white thin text 30, glowing keyword 10.
- Never pure white-on-white: thin white words always get their own soft glow so they separate
  from the light wall.

## 3. Typography

Two voices, always contrasted hard (thin vs. heavy):

- **Support words:** Helvetica Neue Light / Thin look (free stand-in: **Inter Tight ExtraLight**, in `assets/fonts/`).
  Sentence case, tight tracking (about -2%), white, soft white glow. Small to medium size.
- **Keyword:** Helvetica Neue Heavy / Black look (free stand-in: **Inter Tight Bold / ExtraBold
  italic**), tight tracking (-3 to -4%). Three approved shapes:
  - **Wall-to-wall word** (ref: "DEVELOPED"): ALL CAPS, upright, so big it runs edge to edge and
    slightly off both sides of the frame. One word only.
  - **Stacked keyword** (ref: "I was put into a / position"): lowercase **bold italic**, 3 to 4x
    the size of the thin line above it. The lines are packed so tightly they touch: the thin line
    sits on top of the keyword's ascenders.
  - **Inline sentence** (ref: "I was the LEAST ROI POSITIVE team member of the company."): a full
    sentence in thin white over two centred lines, with the key phrase swapped to ALL CAPS **bold
    italic** in the accent colour.
- Gadzhi touch (use sparingly, max once or twice per video): one elegant **serif italic** word
  (EB Garamond / Playfair italic) for an emotional or luxury beat, in white with the same glow.

## 4. The glow recipe (most important part)

Build every keyword from these layers, bottom to top:

1. **Wall bloom:** the text shape blurred very wide (radius about 6 to 8% of frame width), accent
   colour, 35 to 45% strength, *screen/add* blended onto the wall. This is the light hitting the wall.
2. **Mid glow:** blur radius about 1.5 to 2%, 60 to 70% strength.
3. **Tight glow:** blur radius about 0.3%, near full strength. Gives the neon-tube edge.
4. **Letter fill:** gradient, **lighter in the middle, deeper at the edges**, plus a soft diagonal
   light sheen crossing the word (top-left to bottom-right), so it looks lit, not flat.
5. **Rim:** hairline lighter edge (1 to 2 px at 1440p, about 50% opacity) on the letter outline.
6. **Person on top:** the cut-out speaker, mic and hands composited back over everything, with a
   faint accent-colour rim light on the side facing the text.

Thin white words: only layers 2, 3 and 4 in white, much weaker (soft bloom, not neon).

The glow must stay **soft**. No hard outline, no drop shadow, no stroke.

## 5. Placement

- **Wide two-shot:** text goes in the upper wall. Either wall-to-wall behind the heads (heads
  overlap the lower third of the letters) or as a 2-line sentence fully above the heads.
- **Close-up:** speaker on one third, text in the empty two thirds at about mouth/chest height,
  left-aligned, partly tucked behind his hand and the mic.
- Keep text inside a 5% safe margin, except the wall-to-wall word, which bleeds off on purpose.
- Normal burned-in subtitles are **not** part of this style. The glowing text *is* the caption for
  the big lines; everything else has no text.

## 6. Graphic accents behind the text

A thin, simple line graphic at **15 to 25% opacity** that says the same thing as the word:

- Blue / positive: a white rising arrow-line or growth chart drawn diagonally through the word.
- Red / negative: a red falling line chart.
- It draws on (line traces itself) over about 0.6 s, sits *behind* the letters, in front of the wall.
- One per keyword at most. Other allowed motifs: thin circle/ring, underline stroke, tick marks.

## 7. Motion

- **Word by word, on the voice.** Each word appears on the frame he says it.
- Entry: scale 92% to 100% + slight blur to sharp + glow fades up over about 8 to 10 frames,
  ease-out (fast in, slow settle). Keywords land a touch harder (start at 85%, small overshoot).
- The **glow blooms last**: letters arrive first, then the wall bloom swells for about 0.3 s, like
  a neon tube switching on. A tiny one-time flicker is allowed on the hero word.
- Hold with a very slow drift (1 to 2% scale over the hold). Exit: quick fade + blur, 6 frames,
  or hard cut with the camera change.
- **Camera (Gadzhi):** slow push-ins of 3 to 6% over a whole line, never fast zooms. Cut between
  wide and close-up on the keyword, so the big word lands on a new angle.

## 8. Footage grade and finish

- Soft, low-contrast, slightly desaturated. Blacks lifted a little, highlights rolled off.
- Wall pushed to neutral grey with a slight green-teal tint; skin kept natural and warm.
- Gentle vignette (corners about 25 to 30% darker) so the centre and the text glow pop.
- Light bloom/halation on highlights, fine film grain (about 3 to 4%), very slight sharpening on
  faces only.
- Clothes stay dark (black/navy) so the glow is the only saturated thing in frame.

## 9. Pacing, B-roll and sound (the Gadzhi half)

- Glow text only on the **lines that matter**: roughly one every 5 to 10 s in the hook, one every
  15 to 30 s afterwards. Silence between them is what makes them feel expensive.
- B-roll / proof (the "larp" clips and pictures): full-frame, same grade, slow push or parallax,
  0.3 s soft cross-blur in and out. Screenshots and photos get rounded corners, a soft shadow and a
  faint accent glow, floating over the blurred, darkened studio shot.
- Music: dark, mature, minimal (ambient / low piano / sub pulse). Slow fades in and out, ducked
  under the voice.
- Sound design: soft low whoosh on each keyword, a deep quiet "neon hum on" swell with the bloom,
  subtle riser into section changes. Nothing gimmicky, no cartoon pops.
- Loudness -14 LUFS.

## 10. Do not

- No yellow/green "TikTok" captions, no emojis, no stroke-outlined text, no bouncing words.
- No text over faces. No text in front of the speaker when it could be behind them.
- No more than one accent colour on screen. No rainbow of highlights.
- No fast zooms, shakes or glitch transitions.
- No flat-colour text without the gradient and bloom: without the glow recipe it looks cheap.

## 11. Export

Wide 1920x1080 and vertical 1080x1920 of every video, source frame rate, H.264 CRF 20 preset slow
(max 10 Mbit/s), AAC 320 kbps. Files: `<name>_edit.mp4` and `<name>_edit_9x16.mp4`.

---

## Owner feedback (wins over everything above)

- **Letters are solid.** No hollow, bevelled or see-through letters: a solid lit fill (brighter
  "spotlight" in the middle of the word) plus a hairline rim. Line graphics go *behind* the letters.
- **Less glow.** The first version had too much. Keep the bloom soft and modest (`GLOW = 0.62` in
  `tools/blueglow.py`); the letters must read as text first, light second.
- **Font must match the references 1:1**: Inter Tight, thin support words large and airy, keyword
  heavy italic.
- **Do not over-polish the speaker.** Light denoise and sharpening only; he must not look
  "AI-enhanced". Skin stays natural.
- **Music starts right away** (fast fade-in at the first frame), ducked under the voice.
- **Always deliver a 9:16 vertical version** next to the wide one.
- **Keep the footage fairly raw, with its natural colours.** No grey / teal / desaturated room, no
  colour restyling, no added grain, no background blur (only a soft blur behind picture cards) and
  only a very light vignette. The room stays the colour it really is. Colour is only touched where
  it is needed (a small dim behind text so it stays readable). Sections 2 ("Wall (graded)") and 8
  above are **overruled** by this.
- **Voice must sound crisp and clean** ("like Auphonic"): neural speech denoiser
  (`tools/denoise.py`, DeepFilterNet3), then rumble cut, less boxiness, more presence and air,
  de-esser, gentle compression. Music sits clearly under the voice.

## Outdoor / bright footage (MW Trades clips), owner feedback

The owner wants these to look **1:1 like the Idris edits** (same letters, same glow, same feel).
On bright sky and sand the glow does not show by itself, so (`LOOK` in `tools/mw_edits.py`):

- **Same letters as the Idris edits**: flat lit colour with the soft glow, fully solid. A 3D /
  extruded look, heavier white words and a drop shadow were all tried and **rejected**.
- White words exactly as in the Idris edits, with only slightly less glow (`thin_glow=0.85`).
- **The background dims more while words are up** (`DIM = 0.44`, speaker stays bright), so the
  glow reads like it does in Idris's dark room. Between words the footage is untouched.
- **Big wall words and sentences**, like the Idris ones, with a small margin to the frame edges.
- **Smooth transitions**: the camera glides into the next framing (`trans=0.42` s) instead of a
  hard cut. Only the point where two clips are joined stays a cut (`hard_cuts`).
- Frame him a bit closer when he sits far from the camera, so he fills the frame like Idris does.
- **No arrow / chart line behind the words.**
- **Clean cut-out**: no car parts in the cut-out (`matte_clear`, `matte_lo`).
- Show the speaker's brand name when he says it ("MW TRADES").
- iPhone HDR footage: convert with tone mapping but *without* converting the colour primaries
  (that made a hard red outline next to the tail lights); see the `mw-trades-*_edit.md` notes.

## Vertical (9:16) rules

- Full-height crop centred on the speaker's head.
- All text is centred and re-wrapped into the zone **above his head**; wall words fit the width.
- Check every clip for where his head sits (`head=` in `tools/idris_edits.py`): if he sits higher,
  the text zone must move up, otherwise big words end up hidden behind his head.
- Picture cards go large and centred.

## How it is built

- `tools/matte.py`: person cut-out per frame (so the text can sit behind him).
- `tools/blueglow.py`: the render engine (`python3 tools/blueglow.py <edit> all`; add `v` to the
  edit name for the vertical version, e.g. `v3v`).
- `tools/idris_edits.py`: the edit decisions per video (words, timings, colours, cuts, cards).
- `tools/bg_audio.py`: voice clean-up, music ducking, sound effects, loudness.
