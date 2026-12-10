# Zet de foto's van de huidige site om naar lichte webp-bestanden voor het voorstel.
from PIL import Image
import glob, os
B = os.path.dirname(os.path.abspath(__file__)); UIT = os.path.join(B, '..', 'img')
def bron(deel):
    f = [x for x in glob.glob(os.path.join(B, 'foto', '*')) if os.path.basename(x).startswith(deel)]
    assert f, deel
    return sorted(f, key=len)[0]
LIJST = {  # naam: (begin bestandsnaam, max breedte)
 'afro': ('Fresh-9874-scaled', 1400), 'breakdance': ('Fresh-9426-scaled', 1400), 'commercial': ('commercial-les-v3', 1400),
 'hiphop': ('Dansvoorstelling-1251', 1024), 'kidsdance': ('Dansvoorstelling-8567', 1024), 'minimoves': ('mini-moves-1280-scaled', 1200),
 'modern': ('Fresh-4717-1', 1400), 'ouderengym': ('senior-people', 300), 'streetdance': ('Fresh-0577-scaled', 1400),
 'showteams': ('500404640_18507085438034404_2187434085424671455_n.jpg', 1440),
 'show-jungle': ('AnoukAdindaFotografie.Dansshow1jungle-79-scaled', 1600), 'show-highschool': ('Anouk-Adinda-Fotografie.-Dansshow-Fresh-3-5-scaled', 1600),
 'show-publiek': ('Anouk-Adinda-Fotografie.-Dansshow-Fresh-3-7-scaled', 1600), 'show-zwartwit': ('Fresh-11-1', 1600), 'show-solo': ('Fresh-4757', 1600),
 'show-circus': ('Dansvoorstelling-0608-2', 1024), 'show-fest': ('Fresh--scaled', 1600), 'show-kids': ('Fresh-9277-scaled', 1600),
 'show-master': ('Fresh-2-scaled', 1400), 'show-duo': ('Dansvoorstelling-1141', 1024), 'show-finale': ('Fresh-9925-scaled', 1600),
 'show-vloer': ('Fresh-9534-scaled', 1600), 'show-groep': ('Fresh-9715-scaled', 1600), 'show-break': ('Fresh-9446-scaled', 1400),
 'event-1': ('Guulkes-Lakeside-Music-Night-vrijdag-Johan-Horst-2.', 1400), 'event-2': ('Guulkes-Lakeside-Music-Night-vrijdag-Johan-Horst-25', 1400),
 'event-3': ('Guulkes-Lakeside-Music-Night-vrijdag-Johan-Horst-33', 1400), 'event-4': ('Guulkes-Lakeside-Music-Night-vrijdag-Johan-Horst-61', 1400),
 'event-5': ('Guulkes-Lakeside-Music-Night-vrijdag-Johan-Horst-62', 1400), 'event-6': ('Bantopa', 1400),
 'duo': ('sophie-en-hilde', 1600), 'opening': ('Opening-Fresh-4047', 1200), 'nieuws-verhuisd': ('website-3', 1200), 'nieuws-overdracht': ('Dansschool-Fresh-2108230009', 780),
 'duo-podium': ('5.-Groot-must', 1200), 'kerst-1': ('Kerst-2026-Show-1', 962), 'kerst-2': ('Kerst-2026-Show-2', 962), 'kerst-3': ('Kerst-2026-Show-3', 962),
}
for naam, (deel, mw) in LIJST.items():
    im = Image.open(bron(deel)).convert('RGB')
    if im.width > mw: im = im.resize((mw, round(im.height * mw / im.width)), Image.LANCZOS)
    im.save(os.path.join(UIT, naam + '.webp'), quality=80, method=5)
# hero: danseres op het podium (bron van de roosterbanner)
h = Image.open('D:/Claude/fresh-rooster-widget/banner/bron.jpg').convert('RGB')
h.resize((2000, round(h.height * 2000 / h.width)), Image.LANCZOS).save(os.path.join(UIT, 'hero.webp'), quality=82, method=5)
Image.open(os.path.join(B, 'logo.webp')).save(os.path.join(UIT, 'logo.webp'), lossless=True)
print(len(os.listdir(UIT)), sum(os.path.getsize(os.path.join(UIT, f)) for f in os.listdir(UIT) if '.' in f) // 1024, 'KB')
