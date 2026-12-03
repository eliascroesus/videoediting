"""Edit decisions for the MW Trades clips (Swedish, filmed outdoors by the car, iPhone HDR 1080p).
mw1 = IMG_0035 + IMG_0036 joined into one video, mw2 = IMG_0038 (back of the car).
The sources are first converted from HDR and cut/joined into work/mw1_src.mov and work/mw2_src.mov
(see edited-videos/mw-trades-*_edit.md for the exact command).  Times are seconds in those files.
Layout grid is 1280x720 like the Idris edits; text positions are in output pixels (1920x1080)."""
from idris_edits import thin, MUSIC

W, Wp = (0, 0, 1280), (24, 14, 1232)
M, Mp = (110, 96, 1060), (128, 108, 1024)      # mw1: a bit closer than the full frame, he sits far from the camera
DIM = 0.44          # bright sky / sand behind the words: dim a bit more than indoors so thin white text reads
EDITS = {}
# Look: 1:1 the Idris look (same letters, glow, rim light, speaker spared from the dim).  Only differences,
# all from owner feedback on these clips: no arrow line behind the words, white glow a touch lower,
# smooth zooms between framings instead of hard cuts, and (because the footage is bright daylight) the
# background dims more while a word is up, so the glow reads like it does in Idris's dark room.
LOOK = dict(thin_glow=0.85, matte_lo=0.45, trans=0.42, vtop=150, vfit=0.93)

def stack(t0, t1, lines, color="blue", pos=(1070, 380), maxw=700):
    return dict(t0=t0, t1=t1, pos=pos, color=color, maxw=maxw, cut_out=True, dim=DIM, vlead=2.4 if len(lines) > 3 else 1.0, lines=lines)
def sentence(t0, t1, lines, color="blue", y=64):
    return dict(t0=t0, t1=t1, pos=(960, y), align="c", maxw=1700, lead=2.6, color=color, cut_out=True, dim=DIM, vlead=2.4, lines=lines)
def wall(t0, t1, word, t, y, fit=1760, color="blue", chart=None):      # no arrow / chart line behind the word
    return dict(t0=t0, t1=t1, pos=((1920 - fit) / 2, y), color=color, fit=fit, chart=chart, cut_out=True, dim=DIM,
                lines=[[(word, "wall", t, 0)]])

# =========================================================================================== mw1 (story, two clips joined at 22.30)
C, Cp = (250, 130, 880), (262, 138, 856)            # him on the left, words on the dark car body to the right
EDITS["mw1"] = dict(
    src="work/mw1_src.mov", pre="null", grade="null", out="edited-videos/mw-trades-1-story_edit.mp4", trim=(0.0, 56.30), head=(562, 295), vw=372, vpad=-30, vwrap=700,
    look=dict(LOOK, hard_cuts=[22.30], matte_clear=[(0, 0, 1280, 286), (0, 0, 405, 430), (618, 0, 1280, 332)]), cut_whoosh_db=-31,
    music=MUSIC, music_at=0.0, risers=[10.05, 21.65, 29.82],
    shots=[(0.0, M, Mp), (4.20, C, Cp), (9.25, M, Mp), (13.60, C, Cp), (17.15, M, Mp), (22.30, C, Cp), (27.60, M, Mp),
           (31.20, C, Cp), (34.10, M, Mp), (39.10, C, Cp), (43.30, M, Mp), (47.35, C, Cp), (50.25, M, Mp), (53.40, C, Cp)],
    blocks=[
        wall(1.05, 3.40, "MW TRADES", 1.41, 96),
        stack(4.20, 9.25, [thin("4.25 För|4.49 två|4.81 år|5.05 sedan", 72), thin("5.99 pluggade|6.23 jag|6.39 till", 72),
                           [("ingenjör", "key", 6.69, 200)], thin("7.57 i|8.03 Göteborg.", 72)], pos=(1070, 300)),
        wall(9.25, 13.60, "DUBAI", 10.07, 70, fit=1240),
        wall(21.20, 22.30, "MEMECOINS", 21.67, 100),
        wall(27.60, 31.20, "3000 DOLLAR", 29.84, 120),
        stack(31.20, 34.10, [thin("31.24 alltså|31.52 en"), [("avkastning", "key", 31.72, 205)]]),
        sentence(35.00, 39.10, [thin("35.04 Om|35.14 jag|35.24 kan|35.38 göra|35.54 det", 104) + [("EN GÅNG,", "KEY", 35.74, 108)],
                                thin("36.66 varför|37.00 inte", 104) + [("VARJE DAG?", "KEY", 37.90, 108)]]),
        stack(40.60, 43.30, [thin("41.84 satsa|42.14 på|42.18 detta"), [("fullt ut.", "key", 42.44, 300)]]),
        sentence(43.80, 47.35, [thin("43.82 Plugga|44.16 en|44.36 femårig", 104), [("INGENJÖRSUTBILDNING", "KEY", 45.10, 108)]], color="red"),
        stack(47.40, 50.25, [thin("47.48 det|47.76 jag|47.92 tjänar|48.18 på"), [("en dag.", "key", 48.48, 300)]]),
        wall(51.60, 53.40, "WHATSAPP", 51.88, 100),
        stack(53.40, 56.30, [thin("53.50 boka|53.64 in|53.76 ett"), [("möte.", "key", 53.86, 300)]]),
    ],
    cards=[])

# =========================================================================================== mw2 (back of the car)
C2, C2p = (250, 90, 930), (262, 98, 906)             # him on the right, words on the left
def lstack(t0, t1, lines, color="blue", y=330): return stack(t0, t1, lines, color, pos=(150, y), maxw=780)
EDITS["mw2"] = dict(
    src="work/mw2_src.mov", pre="null", grade="null", out="edited-videos/mw-trades-2-car_edit.mp4", trim=(0.15, 33.00), head=(778, 225), vfirst_hx=600, vpad=-30, vwrap=620, look=LOOK, cut_whoosh_db=-31,
    music=MUSIC, music_at=0.0, risers=[10.12, 22.48, 29.90],
    shots=[(0.15, W, Wp), (2.85, C2, C2p), (8.90, W, Wp), (11.20, C2, C2p), (16.60, W, Wp), (20.95, C2, C2p),
           (22.35, W, Wp), (24.40, C2, C2p), (29.30, W, Wp), (31.95, C2, C2p)],
    blocks=[
        wall(1.20, 2.85, "MW TRADES", 1.54, 110),
        lstack(2.85, 8.90, [thin("2.90 För|3.10 exakt|3.38 två|3.62 år|3.82 sen", 72), thin("4.32 satt|4.42 jag|4.54 i|4.68 ett", 72),
                            [("klassrum", "key", 4.74, 200)], thin("5.40 i|5.76 Göteborg.", 72)], y=200),
        wall(9.60, 11.20, "MEMECOIN", 10.14, 110),
        lstack(13.90, 16.60, [thin("14.06 en avkastning|14.70 på"), [("3000 dollar", "key", 14.94, 200)]]),
        sentence(17.60, 20.95, [thin("17.68 Om|17.76 jag|17.84 kan|18.00 göra|18.14 det", 104) + [("EN GÅNG,", "KEY", 18.34, 108)],
                                thin("19.34 varför|19.56 inte", 104) + [("VARJE DAG?", "KEY", 20.02, 108)]], y=90),
        wall(22.35, 24.40, "DUBAI", 22.50, 60, fit=1240),
        lstack(24.40, 27.00, [thin("24.44 för|24.76 att|24.98 satsa"), [("fullt ut", "key", 25.60, 300)]]),
        lstack(27.00, 29.30, [thin("27.12 Om|27.20 jag|27.40 kan|27.58 göra|27.80 det", 72), thin("28.02 så|28.16 kan", 72), [("ni också.", "key", 28.28, 215)]], y=260),
        wall(29.30, 31.95, "WHATSAPP", 29.92, 110),
        lstack(31.95, 33.00, [thin("32.16 Så|32.24 hörs|32.40 vi"), [("där.", "key", 32.50, 320)]]),
    ],
    cards=[])
