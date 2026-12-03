"""Edit decisions for the four Idris VSL clips (Swedish).  All times are seconds in the RAW clip.
Text runs are (text, style, time, size_px); styles: thin / key / KEY / wall (see STYLE.md)."""
V = "raw-videos/vsl/"; L = "raw-videos/larp/"
MUSIC = "raw-videos/me-and-the-devil-instrumental.mp3"
P = {1: L + "p1.png", 2: L + "p2.jpeg", 3: L + "p3.jpeg", 4: L + "p4.jpeg", 5: L + "p5.jpeg", 6: L + "p6.jpeg", 7: L + "p7.jpeg"}

def thin(words, px=84):
    """'9.22 För|9.86 över' -> thin runs, one per word, each on its own spoken time"""
    return [(w.split(" ", 1)[1], "thin", float(w.split(" ", 1)[0]), px) for w in words.split("|")]

def cars(t, order=(2, 6, 4), gap=0.42):
    xs = [(330, 566, 640, -5.0), (642, 520, 690, 2.0), (935, 580, 620, 6.0)]
    return [dict(path=P[p], cx=x, cy=y, h=h, rot=r, t=t + i * gap) for i, (p, (x, y, h, r)) in enumerate(zip(order, xs))]

DEBT = dict(path=P[1], cx=545, cy=540, h=700, rot=-3.0, crop=(0.06, 0.19, 0.94, 0.70), accent="red")
WALLET = dict(path=P[7], cx=545, cy=540, h=640, rot=-2.5, crop=(0.0, 0.085, 1.0, 0.46))
DUBAI = dict(path=P[5], cx=545, cy=540, h=820, rot=-2.5)

# ---- framings (x0, y0, width) in the upright 1280x720 source ------------------------------
W, Wp = (0, 0, 1280), (22, 10, 1236)                 # wide, and its slow push-in target
EDITS = {}

# =========================================================================================== v3 (long story)
C, Cp, C2, C2p = (0, 70, 1010), (0, 76, 986), (0, 92, 950), (0, 96, 930)
EDITS["v3"] = dict(
    src=V + "v3.mp4", out="edited-videos/idris-vsl-3-story-long_edit.mp4", trim=(8.45, 83.95), head=(650, 172),
    music=MUSIC, music_at=0.0, risers=[43.55, 57.66],
    shots=[(8.45, C, Cp), (12.70, W, Wp), (15.75, C, Cp), (20.30, W, Wp), (22.15, C, Cp), (26.85, W, Wp),
           (30.40, Cp, C), (34.88, W, (60, 25, 1160)), (41.90, W, Wp), (45.05, C, (0, 80, 970)),
           (54.20, W, (96, 42, 1090)), (57.62, W, Wp), (59.55, C, (0, 80, 970)), (70.35, W, Wp),
           (75.70, C, (0, 78, 978)), (82.25, C2, C2p)],
    blocks=[
        dict(t0=9.10, t1=12.70, pos=(110, 300), color="blue", maxw=940, cut_out=True, lines=[
            thin("9.22 För|9.86 över|10.10 två|10.36 år|10.56 sen"),
            thin("11.24 var|11.44 jag"), [("19 år", "key", 11.58, 300)], thin("12.16 gammal")]),
        dict(t0=13.00, t1=15.75, pos=(20, 84), color="red", fit=1880, chart="down", cut_out=True,
             lines=[[("350 000 KR", "wall", 13.06, 0)]]),
        dict(t0=22.15, t1=25.15, pos=(110, 318), color="red", maxw=940, lines=[
            thin("22.20 Jag|22.32 bodde|22.64 på|22.74 ett"), [("lager", "key", 22.98, 330)],
            thin("23.66 på|23.98 50|24.26 kvadrat")]),
        dict(t0=26.85, t1=30.40, pos=(960, 40), align="c", maxw=1780, lead=2.6, color="red", cut_out=True, lines=[
            thin("26.88 Jag|27.04 levde|27.22 på", 104) + [("25 KRONOR", "KEY", 27.36, 108)],
            thin("28.58 per|28.92 dag.", 104)]),
        dict(t0=30.40, t1=34.88, pos=(110, 300), color="red", maxw=940, cut_out=True, lines=[
            thin("30.46 Tonfisk|30.98 och|31.28 nudlar"), [("varje dag", "key", 32.70, 300)],
            thin("33.96 En|34.14 måltid|34.52 om|34.70 dagen.")]),
        dict(t0=41.90, t1=45.05, pos=(26, 40), color="blue", fit=1868, chart="up", cut_out=True, lines=[
            thin("41.92 Vad|42.44 är", 104), [("MEMECOINS", "wall", 43.58, 0)]]),
        dict(t0=51.10, t1=52.06, pos=(110, 400), color="blue", maxw=900, cut_out=True, dim=0.24,
             lines=[[("profit", "key", 51.16, 300)]]),
        dict(t0=52.06, t1=54.20, pos=(110, 400), color="red", maxw=900, cut_out=True, dim=0.24,
             lines=[[("minus", "key", 52.08, 300)]]),
        dict(t0=57.62, t1=59.55, pos=(-30, 96), color="blue", fit=1980, chart="up", cut_out=True,
             lines=[[("PUDGY PENGUINS", "wall", 57.68, 0)]]),
        dict(t0=61.45, t1=64.66, pos=(110, 300), color="blue", maxw=950, chart="up", lines=[
            thin("61.52 jag|61.68 får|61.86 en"), thin("62.46 livsförändrande"),
            [("avkastning", "key", 63.42, 300)]]),
        dict(t0=72.30, t1=75.70, pos=(960, 40), align="c", maxw=1780, lead=2.6, color="blue", cut_out=True, lines=[
            thin("72.38 jag|72.70 kan|72.86 göra|73.14 det", 104) + [("IGEN", "KEY", 73.30, 108)],
            thin("73.72 och", 104) + [("IGEN", "KEY", 74.06, 108)] + thin("74.56 och", 104) + [("IGEN.", "KEY", 74.70, 108)]]),
        dict(t0=82.25, t1=83.95, pos=(110, 330), color="blue", maxw=900, cut_out=True, lines=[
            thin("82.30 Jag|82.38 har"), [("frihet.", "key", 82.46, 320)]]),
    ],
    cards=[
        dict(t0=15.85, t1=20.26, items=[dict(DEBT, t=15.92)]),
        dict(t0=64.74, t1=70.32, items=[dict(WALLET, t=64.84)]),
        dict(t0=78.20, t1=79.98, items=[dict(DUBAI, t=78.26)]),
        dict(t0=79.94, t1=82.24, items=cars(80.0)),
    ])

# =========================================================================================== v2 (short story)
C, Cp, C2, C2p = (20, 34, 960), (24, 40, 938), (30, 44, 900), (32, 48, 884)
EDITS["v2"] = dict(
    src=V + "v2.mp4", out="edited-videos/idris-vsl-2-story-short_edit.mp4", trim=(6.35, 51.65), head=(660, 150),
    music=MUSIC, music_at=0.0, risers=[27.66, 33.86],
    shots=[(6.35, W, Wp), (12.15, C, Cp), (16.22, W, Wp), (19.02, C, Cp), (21.56, W, (60, 28, 1160)),
           (27.36, W, Wp), (30.26, C, Cp), (33.82, W, Wp), (35.56, C, Cp), (39.52, W, Wp), (40.78, C, Cp),
           (43.14, W, Wp), (47.16, C, Cp), (50.04, C2, C2p)],
    blocks=[
        dict(t0=7.00, t1=12.15, pos=(960, 34), align="c", maxw=1780, lead=2.6, color="red", cut_out=True, lines=[
            thin("7.10 För|7.60 över|7.88 två|8.14 år|8.30 sedan", 104),
            [("350 000 KR", "KEY", 9.24, 108)] + thin("10.90 i|11.30 skuld", 104)]),
        dict(t0=16.22, t1=19.02, pos=(960, 34), align="c", maxw=1780, lead=2.6, color="red", cut_out=True, lines=[
            thin("16.28 Jag|16.40 bodde|16.72 i", 104) + [("LAGER", "KEY", 16.92, 108)],
            thin("17.44 hade|17.72 bara|18.08 kallt|18.44 vatten.", 104)]),
        dict(t0=19.02, t1=21.56, pos=(110, 330), color="red", maxw=950, cut_out=True, lines=[
            thin("19.40 tonfisk|20.08 och|20.22 nudlar"), [("varje dag", "key", 20.90, 300)]]),
        dict(t0=27.36, t1=30.26, pos=(26, 60), color="blue", fit=1868, chart="up", cut_out=True,
             lines=[[("MEMECOINS", "wall", 27.68, 0)]]),
        dict(t0=33.82, t1=35.56, pos=(-30, 90), color="blue", fit=1980, chart="up", cut_out=True,
             lines=[[("PUDGY PENGUINS", "wall", 33.88, 0)]]),
        dict(t0=39.52, t1=40.78, pos=(-20, 96), color="blue", fit=1960, chart="up", cut_out=True,
             lines=[[("LIVSFÖRÄNDRANDE", "wall", 39.58, 0)]]),
        dict(t0=40.78, t1=43.14, pos=(110, 330), color="blue", maxw=950, cut_out=True, lines=[
            thin("40.80 Gjorde|40.96 jag|41.10 något|41.22 speciellt?", 76), [("absolut inte.", "key", 41.84, 300)]]),
        dict(t0=43.14, t1=47.16, pos=(960, 34), align="c", maxw=1780, lead=2.6, color="blue", cut_out=True, lines=[
            thin("43.18 Jag|43.42 prickade|43.82 rätt", 104) + [("EN GÅNG", "KEY", 44.18, 108)],
            thin("44.84 och|45.52 mitt|45.68 liv|45.94 förändrades.", 104)]),
        dict(t0=50.04, t1=51.65, pos=(110, 350), color="blue", maxw=940, cut_out=True, lines=[
            thin("50.06 jag|50.10 gör"), [("vad jag vill.", "key", 50.18, 300)]]),
    ],
    cards=[
        dict(t0=12.25, t1=16.20, items=[dict(DEBT, t=12.32)]),
        dict(t0=37.40, t1=39.50, items=[dict(WALLET, t=37.46)]),
        dict(t0=47.22, t1=48.72, items=[dict(DUBAI, t=47.28)]),
        dict(t0=48.68, t1=50.03, items=cars(48.72, gap=0.3)),
    ])

# =========================================================================================== v1 (no course)
EDITS["v1"] = dict(
    src=V + "v1.mp4", out="edited-videos/idris-vsl-1-ingen-kurs_edit.mp4", trim=(2.85, 23.25), head=(660, 150),
    music=MUSIC, music_at=0.0, risers=[20.56],
    shots=[(2.85, W, Wp), (7.30, C, Cp), (11.10, W, (50, 24, 1180)), (14.24, C, Cp), (16.40, W, Wp),
           (18.16, C, Cp), (20.26, W, Wp)],
    blocks=[
        dict(t0=3.50, t1=7.30, pos=(960, 34), align="c", maxw=1780, lead=2.6, color="blue", cut_out=True, lines=[
            thin("3.60 Jag|4.16 gjorde|4.50 absolut", 104) + [("INGENTING", "KEY", 5.48, 108)],
            thin("6.02 speciellt.", 104)]),
        dict(t0=7.30, t1=11.10, pos=(110, 200), color="blue", maxw=950, cut_out=True, lines=[
            thin("7.36 Jag|7.46 fick|7.56 bara", 72), [("rätt kunskap", "key", 7.74, 230)],
            thin("8.58 och|8.84 jag|9.00 prickade|9.36 rätt", 72), [("en gång.", "key", 9.74, 230)]]),
        dict(t0=14.24, t1=16.40, pos=(110, 330), color="blue", maxw=950, cut_out=True, lines=[
            thin("14.30 flera|14.90 och"), [("flera gånger", "key", 14.98, 300)]]),
        dict(t0=16.40, t1=18.16, pos=(960, 60), align="c", maxw=1780, lead=2.6, color="red", cut_out=True, lines=[
            thin("16.46 Jag|16.74 säljer", 104) + [("INGEN KURS.", "KEY", 17.00, 108)]]),
        dict(t0=20.26, t1=23.25, pos=(26, 60), color="blue", fit=1868, chart="up", cut_out=True,
             lines=[[("COMMUNITY", "wall", 20.58, 0)]]),
    ],
    cards=[])

# =========================================================================================== v4 (CTA)
EDITS["v4"] = dict(
    src=V + "v4.mp4", out="edited-videos/idris-vsl-4-cta_edit.mp4", trim=(2.35, 12.05), head=(660, 150),
    music=MUSIC, music_at=0.0, risers=[7.84],
    shots=[(2.35, C, Cp), (7.36, W, Wp), (10.46, C2, C2p)],
    blocks=[
        dict(t0=5.00, t1=7.36, pos=(110, 330), color="red", maxw=950, cut_out=True, lines=[
            thin("5.08 för|5.52 att|5.60 sälja|5.86 dig"), [("någon kurs", "key", 6.08, 300)]]),
        dict(t0=7.36, t1=10.46, pos=(26, 60), color="blue", fit=1868, chart="up", cut_out=True,
             lines=[[("COMMUNITY", "wall", 7.86, 0)]]),
        dict(t0=10.46, t1=12.05, pos=(110, 340), color="blue", maxw=940, cut_out=True, lines=[
            thin("10.50 Så|10.60 ses|10.74 vi"), [("där inne.", "key", 10.92, 300)]]),
    ],
    cards=[])
