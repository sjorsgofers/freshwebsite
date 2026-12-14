# -*- coding: utf-8 -*-
"""Bouwt het ontwerpvoorstel (v2) voor dansschoolfresh.com als losse HTML-pagina's.

    python _bron/bouw.py

Teksten komen uit _bron/tekst/ (momentopname van de huidige site, alleen gelezen),
lesmomenten uit _bron/rooster.json (momentopname van het BuzzFlow-rooster).
Er is geen koppeling met de live WordPress-site.
"""
import os, re, json, html, collections

HIER = os.path.dirname(os.path.abspath(__file__))
UIT = os.path.dirname(HIER)
e = html.escape


# ------------------------------------------------------------------ bronnen
def lees(naam):
    """Geeft de secties van een pagina: [{'n': niveau, 't': titel, 'r': [regels]}]."""
    t = open(os.path.join(HIER, 'tekst', 't-%s.txt' % naam), encoding='utf-8').read()
    t = t.split('\nIMG:')[0]
    secs = [{'n': 0, 't': '', 'r': []}]
    for regel in t.split('\n'):
        m = re.match(r'## \[h(\d)\]\s*(.*)', regel)
        schoon = re.sub(r'\{[^}]*\}', '', regel).replace('\u00a0', ' ')
        schoon = re.sub(r'\s+', ' ', schoon).strip()
        if m:
            secs.append({'n': int(m.group(1)), 't': re.sub(r'\{[^}]*\}', '', m.group(2)).strip(), 'r': []})
        elif schoon and schoon != 'Ga naar de inhoud':
            secs[-1]['r'].append(schoon)
    return secs


def vind(secs, patroon, na=0):
    for i, s in enumerate(secs):
        if i >= na and re.search(patroon, s['t'], re.I):
            return s
    return {'n': 0, 't': '', 'r': []}


def alineas(regels, klasse=''):
    return ''.join('<p%s>%s</p>' % (klasse, e(r)) for r in regels)


def lijst(regels, klasse='vinklijst'):
    return '<ul class="%s">%s</ul>' % (klasse, ''.join('<li>%s</li>' % e(r) for r in regels))


ROOSTER = json.load(open(os.path.join(HIER, 'rooster.json'), encoding='utf-8'))
BIOS = json.load(open(os.path.join(HIER, 'bios.json'), encoding='utf-8'))
NIET_OPENBAAR = ('bonte avond groep', 're fresh', 'refresh', 'showteams')
DAGEN = ['maandag', 'dinsdag', 'woensdag', 'donderdag', 'vrijdag', 'zaterdag', 'zondag']

# sleutel, bronpagina, naam, van, tot, ondertitel
STIJLEN = [
    ('minimoves', 'minimoves', 'Minimoves', 1.5, 4, 'Peuterdans, samen met papa of mama'),
    ('kidsdance', 'kidsdance-2', 'Kidsdance', 3, 7, 'Kleuterdans: de eerste echte pasjes'),
    ('streetdance', 'streetdance', 'Streetdance', 6, 99, 'Het vervolg op Kidsdance, voor jong en oud'),
    ('hiphop', 'hiphop', 'Hiphop', 8, 99, 'Originele choreo’s op jouw niveau'),
    ('breakdance', 'breakdance', 'Breakdance', 4, 99, 'Freezes, footwork en battle training'),
    ('afro', 'afrodance', 'Afro', 8, 99, 'Zomerse uptempo beats vol energie'),
    ('modern', 'modern-3', 'Modern', 7, 99, 'Techniek, gevoel en expressie'),
    ('commercial', 'commercial', 'Commercial', 16, 99, 'Performance en uitstraling, vanaf 16 jaar'),
    ('ouderengym', 'ouderengym', 'Ouderengym', 50, 99, 'Soepel en actief blijven, 50+'),
]
LEEFTIJDEN = [  # sleutel, label, van, tot, toelichting
    ('peuters', 'Peuters', 1.5, 3, '1,5 – 3 jaar'), ('kleuters', 'Kleuters', 4, 6, '4 – 6 jaar'),
    ('kids', 'Kids', 7, 11, '7 – 11 jaar'), ('tieners', 'Tieners', 12, 17, '12 – 17 jaar'),
    ('volwassenen', 'Volwassenen', 18, 49, '18+'), ('50plus', '50-plus', 50, 99, '50+'),
]
DOCENTEN = [  # bestandsdeel, naam, functie
    ('sophie-mattens', 'Sophie Mattens', 'Eigenaresse Dansschool Fresh en Modern docent'),
    ('hilde-lambers', 'Hilde Lambers', 'Manager en Afro, Modern, Streetdance en Commercial docent'),
    ('elise-leyba', 'Elise Leyba', 'Streetdance, Modern en Kidsdance docent'),
    ('anke-de-leeuw', 'Anke de Leeuw', 'Hiphop, Streetdance en Kidsdance docent'),
    ('djay', 'Djay Wilmink', 'Hiphop docent'),
    ('indy-van-eijk', 'Indy van Eijk', 'Minimoves, Kidsdance en Hiphop docent'),
    ('doris-knapen', 'Doris Knapen', 'Hiphop docent'),
    ('jamie-dankers', 'Jamie Dankers', 'Hiphop, Streetdance en Kidsdance docent'),
    ('lucas-lenders', 'Lucas Lenders', 'Breakdance docent'),
    ('louis-mcwilliams', 'Louis McWilliams', 'Invaldocent Modern'),
    ('vienna-mcwilliams', 'Vienna McWilliams', 'Stagiaire'),
    ('jaylaya-santen', 'Jaylaya Santen', 'Stagiaire'),
    ('lizzy-meusen', 'Lizzy Meusen', 'Stagiaire'),
]


def lessen_van(stijl):
    ls = [l for l in ROOSTER['lessen'] if l['stijl'].lower() == stijl.lower()]
    return sorted(ls, key=lambda l: (DAGEN.index(l['dag']), l['tijd']))


def jaar(x):
    return ('%g' % x).replace('.', ',')


def leeftijd_tekst(van, tot):
    if tot >= 99:
        return 'vanaf %s jaar' % jaar(van)
    return '%s – %s jaar' % (jaar(van), jaar(tot))


def docentkaart(sleutel, naam, functie, basis=''):
    voornaam = naam.split()[0]
    bio = BIOS.get(voornaam, '')
    return '''<article class="docent%s" data-voornaam="%s">
  <div class="fd-podium"%s><span class="fd-knip"><img class="fd-schaduw" src="%simg/docent/docent-%s-borst-schaduw.webp" alt="" loading="lazy"><img class="fd-foto" src="%simg/docent/docent-%s-borst.webp" alt="%s" loading="lazy"></span>%s</div>
  <div class="fd-label"><h3 class="fd-naam">%s</h3><p class="fd-functie">%s</p></div>%s
</article>''' % (' heeft-bio' if bio else '', e(voornaam),
                 ' tabindex="0" role="button" aria-label="Meer over %s"' % e(naam) if bio else '',
                 basis, sleutel, basis, sleutel, e(naam), '<span class="fd-plus" aria-hidden="true"></span>' if bio else '',
                 e(naam), e(functie), '<div class="fd-bio"><p>%s</p></div>' % e(bio) if bio else '')


def persoon(sleutel, naam, rol, tel, tel_toon, mail):
    return '''<div class="persoon"><div class="pf"><img class="s" src="img/docent/docent-%s-borst-schaduw.webp" alt="" loading="lazy"><img src="img/docent/docent-%s-borst.webp" alt="%s" loading="lazy"></div>
<div class="pt"><small>%s</small><b>%s</b><a href="tel:%s">%s</a><a href="mailto:%s">%s</a></div></div>''' % (sleutel, sleutel, e(naam), e(rol), e(naam), tel, tel_toon, mail, mail)


HILDE = persoon('hilde-lambers', 'Hilde Lambers', 'Inschrijving & proefles', '0642880820', '+31 (0)6 42 88 08 20', 'hilde@dansschoolfresh.com')
SOPHIE = persoon('sophie-mattens', 'Sophie Mattens', 'Algemene informatie', '0638001782', '+31 (0)6 38 00 17 82', 'sophie@dansschoolfresh.com')

ICOON = {
    'zoek': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="square"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg>',
    'menu': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="square"><path d="M3 6h18M3 12h18M3 18h18"/></svg>',
    'lessen': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square"><path d="M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z"/></svg>',
    'rooster': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square"><path d="M4 6h16v14H4zM4 10h16M8 3v4M16 3v4"/></svg>',
    'proef': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="square"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    'euro': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square"><path d="M18 6.5A7 7 0 1 0 18 17.5M4 10h9M4 14h9"/></svg>',
}

MENU = [('over.html', 'Over Fresh'), ('lessen.html', 'Lesaanbod'), ('rooster.html', 'Rooster'), ('LID', 'Lidmaatschap'),
        ('shows.html', 'Shows'), ('workshops.html', 'Workshops'), ('events.html', 'Boekingen')]
TAPE = ['Join the Fresh Family', 'Gratis proefles', 'Weert & Stramproy', 'Van peuter tot 50-plus', 'Recreatief of prestatiegericht']
ZOEK = []  # wordt gevuld tijdens het bouwen


def tape(zwart=False, woorden=TAPE, link=''):
    rij = ''.join('<span>%s</span>' % e(w) for w in woorden * 3)
    if link:
        return '<a class="tape" href="%s" rel="noopener" aria-label="%s"><div class="tape-baan" aria-hidden="true">%s%s</div></a>' % (link, e(' '.join(woorden)), rij, rij)
    return '<div class="tape%s" aria-hidden="true"><div class="tape-baan">%s%s</div></div>' % (' is-zwart' if zwart else '', rij, rij)


VERHUISD = ['Dansschool Fresh is verhuisd', 'Kom langs op Houtstraat 17 in Weert', 'Route bekijken →']


FOCUS = {'commercial': '19% 50%'}
# YouTube per stijl (Hiphop, Commercial, Afro, Modern en Streetdance door Sjors aangeleverd op 10-12-2026; de rest van de huidige site).
VIDEO = {'minimoves': 'brGyjhj78Gk', 'kidsdance': 'p-Di5-itCdI', 'breakdance': 'sG63k5apgVY', 'hiphop': 'CCLx_UjuZc0',
         'commercial': 'cDGRN4JwPz0', 'afro': 'roLPlb0Bq_k', 'modern': 'iH-25CHwC04', 'streetdance': '_gsVSG_66q4'}


def stijltegel(s, kaal=False):
    sleutel, bron, naam, van, tot, onder = s
    ls = lessen_van(naam)
    locs = sorted(set(l['locatie'] for l in ls)) or ['Weert']
    focus = ' style="object-position:%s"' % FOCUS[sleutel] if sleutel in FOCUS else ''
    if kaal:
        return '<a class="stijl toon" href="les-%s.html"><img src="img/%s.webp" alt="" loading="lazy"%s><span class="stijl-tekst"><b>%s</b></span></a>' % (sleutel, sleutel, focus, e(naam))
    return ('<a class="stijl toon" href="les-%s.html" data-href="les-%s.html" data-van="%s" data-tot="%s" data-naam="%s">'
            '<img src="img/%s.webp" alt="" loading="lazy"%s><span class="plaat">%s</span>'
            '<span class="stijl-tekst"><b>%s</b><small>%s · %s</small></span></a>') % (
        sleutel, sleutel, van, tot, e(naam), sleutel, focus, e(leeftijd_tekst(van, tot)), e(naam), e(onder), ' & '.join(locs))


SHOWTEAMS = ('<a class="stijl toon" href="events.html"><img src="img/showteams.webp" alt="" loading="lazy"><span class="plaat">Op auditie</span>'
             '<span class="stijl-tekst"><b>Showteams</b><small>Show- en wedstrijdteams · ook te boeken voor jouw event</small></span></a>')


SHOWTEAMS_KAAL = '<a class="stijl toon" href="events.html"><img src="img/showteams.webp" alt="" loading="lazy"><span class="stijl-tekst"><b>Showteams</b></span></a>'


def kop_html(actief):
    items = ''
    for url, naam in MENU:
        if url == 'lessen.html':
            stijlen = ''.join('<a href="les-%s.html">%s</a>' % (s[0], e(s[2])) for s in sorted(STIJLEN, key=lambda s: s[2].lower()))
            leeft = ''.join('<a href="lessen.html?leeftijd=%s">%s · %s</a>' % (l[0], e(l[1]), e(l[4])) for l in LEEFTIJDEN)
            items += ('<li class="heeft-uitklap"><button aria-expanded="false" class="%s">Lesaanbod <span class="hoek"></span></button>'
                      '<div class="uitklap"><div class="binnen"><div><h3>Per stijl</h3><div class="stijlen">%s</div></div>'
                      '<div class="rij"><h3>Per leeftijd</h3>%s</div>'
                      '<div class="tip"><h3>Weet je het nog niet?</h3><p>Kies je leeftijd en zie welke lessen bij je passen. Of kom gewoon een keer gratis meedoen.</p>'
                      '<a class="knop is-klein" href="lessen.html">Alle lessen <span class="pijl">→</span></a></div></div></div></li>') % (
                'is-actief' if actief == url else '', stijlen, leeft)
        elif url == 'LID':
            items += ('<li class="heeft-uitklap"><button aria-expanded="false" class="%s">Lidmaatschap <span class="hoek"></span></button>'
                      '<div class="uitklap is-smal"><div class="binnen"><div><h3>Lidmaatschap</h3><div class="stijlen is-rij">'
                      '<a href="tarieven.html">Tarieven</a><a href="inschrijven.html">Inschrijven</a><a href="uitschrijven.html">Uitschrijven</a>'
                      '</div></div></div></div></li>') % ('is-actief' if actief == 'tarieven.html' else '')
        else:
            items += '<li><a href="%s"%s>%s</a></li>' % (url, ' class="is-actief"' if actief == url else '', naam)
    mm_stijlen = ''.join('<a href="les-%s.html">%s</a>' % (s[0], e(s[2])) for s in sorted(STIJLEN, key=lambda s: s[2].lower()))
    return '''<header class="kopbalk"><div class="binnen">
  <a class="merk" href="index.html" aria-label="Dansschool Fresh, naar home"><img src="img/logo.webp" alt="Dansschool Fresh" width="58" height="58"></a>
  <ul class="hoofdmenu">%s</ul>
  <div class="kopacties">
    <button class="icoonknop" data-open="zoek" aria-label="Zoeken">%s</button>
    <a class="knop" href="proefles.html">Gratis proefles</a>
    <button class="icoonknop menuknop" data-open="menu" aria-label="Menu openen">%s</button>
  </div>
</div></header>

<div class="mobielmenu" aria-label="Menu">
  <div class="mm-kop"><a class="merk" href="index.html"><img src="img/logo.webp" alt="Dansschool Fresh" width="46" height="46"></a><button class="kruis is-licht" data-sluit="menu" aria-label="Menu sluiten"></button></div>
  <ul class="mm-lijst">
    <li><details><summary>Over Fresh</summary><div class="mm-sub"><a href="over.html">Ons verhaal</a><a href="over.html#team">Team</a><a href="over.html#locaties">Locaties</a><a href="nieuws.html">Nieuws</a><a href="over.html#vacatures">Vacatures</a></div></details></li>
    <li><details><summary>Lesaanbod</summary><div class="mm-sub"><a class="breed" href="lessen.html">Alle lessen en keuzehulp →</a>%s</div></details></li>
    <li><a href="rooster.html">Rooster</a></li>
    <li><details><summary>Lidmaatschap</summary><div class="mm-sub"><a href="tarieven.html">Tarieven</a><a href="inschrijven.html">Inschrijven</a><a href="uitschrijven.html">Uitschrijven</a><a href="wijzigen.html">Les wijzigen</a><a href="leden.html">Alles voor leden</a><a href="faq.html">Veelgestelde vragen</a></div></details></li>
    <li><a href="shows.html">Shows</a></li>
    <li><a href="workshops.html">Workshops</a></li>
    <li><a href="events.html">Boekingen</a></li>
    <li><a href="contact.html">Contact</a></li>
  </ul>
  <div class="mm-voet donker"><a class="knop" href="proefles.html">Plan een gratis proefles</a><p>Houtstraat 17, Weert · <a href="tel:0638001782">06 38 00 17 82</a></p></div>
</div>

<nav class="onderbalk" aria-label="Snel naar">
  <button data-open="menu">%s Menu</button>
</nav>''' % (items, ICOON['zoek'], ICOON['menu'], mm_stijlen, ICOON['menu'])


ZOEK_HTML = '''<div class="zoek" role="dialog" aria-label="Zoeken"><button class="kruis is-licht zoek-sluit" data-sluit="zoek" aria-label="Zoeken sluiten"></button><div class="binnen">
  <p class="oogje">Waar ben je naar op zoek?</p>
  <label class="zoekveld">%s<span class="sr">Zoekterm</span><input type="search" placeholder="Bijv. opzeggen, hiphop, parkeren" autocomplete="off"></label>
  <div class="zoek-snel"><h3>Vaak gezocht</h3><div class="snel">
    <a href="proefles.html">Gratis proefles plannen</a><a href="rooster.html">Lesrooster</a><a href="tarieven.html">Wat kost het?</a><a href="inschrijven.html">Inschrijven</a>
    <a href="wijzigen.html">Les erbij of omruilen</a><a href="uitschrijven.html">Opzeggen</a><a href="leden.html#vakanties">Vakanties</a><a href="workshops.html#kinderfeestjes">Kinderfeestje</a><a href="contact.html">Contact</a>
  </div></div>
  <div class="zoekres" aria-live="polite"></div>
</div></div>''' % ICOON['zoek']

VOET = '''<footer class="voet"><div class="binnen">
  <div class="voet-rij">
    <div><a class="merk" href="index.html"><img src="img/logo.webp" alt="Dansschool Fresh" width="72" height="72"></a>
      <address>Hoofdlocatie: Houtstraat 17<br>6001 SJ Weert<br><a href="mailto:sophie@dansschoolfresh.com">sophie@dansschoolfresh.com</a><br><a href="tel:0638001782">+316 38 00 17 82</a></address>
      <div class="social"><a href="https://instagram.com/dansschoolfresh" rel="noopener">Instagram</a><a href="https://www.facebook.com/DansschoolFresh/" rel="noopener">Facebook</a><a href="https://www.youtube.com/channel/UC2nQHK4a7PYqG-UHoIpUraQ" rel="noopener">YouTube</a></div></div>
    <div><h4>Dansen</h4><ul><li><a href="lessen.html">Lesaanbod</a></li><li><a href="rooster.html">Lesrooster</a></li><li><a href="tarieven.html">Tarieven</a></li><li><a href="proefles.html">Gratis proefles</a></li><li><a href="inschrijven.html">Inschrijven</a></li></ul></div>
    <div><h4>Fresh</h4><ul><li><a href="over.html">Over Fresh</a></li><li><a href="over.html#team">Team</a></li><li><a href="shows.html">Shows</a></li><li><a href="nieuws.html">Nieuws</a></li><li><a href="over.html#vacatures">Vacatures</a></li></ul></div>
    <div><h4>Workshops & boekingen</h4><ul><li><a href="workshops.html">Workshops</a></li><li><a href="workshops.html#kinderfeestjes">Kinderfeestjes</a></li><li><a href="events.html">Boekingen</a></li><li><a href="over.html#locaties">Locaties</a></li><li><a href="contact.html">Contact</a></li></ul></div>
    <div><h4>Ik ben al lid</h4><ul><li><a href="leden.html">Alles voor leden</a></li><li><a href="wijzigen.html">Les wijzigen</a></li><li><a href="uitschrijven.html">Uitschrijven</a></li><li><a href="faq.html">Veelgestelde vragen</a></li><li><a href="voorwaarden.html">Algemene voorwaarden</a></li></ul></div>
  </div>
  <div class="voet-onder"><span>Copyright © 2026 Dansschool Fresh</span><span><a href="voorstel.html">Dit is een ontwerpvoorstel, niet de live website</a></span></div>
</div></footer>'''


VANAF = ['']


def pagina(bestand, titel, inhoud, actief='', omschrijving='', extra_kop='', zoek=None):
    if zoek is not False:
        ZOEK.append({'s': 'Pagina', 't': zoek[0] if zoek else titel, 'u': bestand, 'k': zoek[1] if zoek else '', 'o': omschrijving})
    doc = '''<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
<title>%s | Dansschool Fresh (ontwerpvoorstel)</title>
<meta name="description" content="%s">
<link rel="preload" href="fonts/oswald.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/fresh.css">
<link rel="icon" href="img/logo.webp">%s
</head>
<body>
<a class="sr" href="#inhoud">Ga naar de inhoud</a>
%s
%s
<main id="inhoud">
%s
</main>
%s
<script src="js/zoekindex.js"></script>
<script src="js/fresh.js"></script>
</body>
</html>
''' % (e(titel), e(omschrijving), extra_kop, kop_html(actief), ZOEK_HTML, inhoud, VOET)
    # De teksten van de huidige site noemen nog de oude prijzen; de tarievenpagina is leidend.
    # Op verzoek van Sjors (10-12-2026) vervallen bij de kledingvraag over voorstellingen.
    doc = doc.replace(' Deze kledingvoorschriften gelden voor leerlingen tot 12 jaar.', '')
    # Kids (€26,50) geldt tot 8 jaar; voor stijlen die pas vanaf 8 jaar of ouder beginnen is Bronze (€30,50) het laagste tarief.
    doc = doc.replace('vanaf €25,50', 'vanaf ' + (VANAF[0] or '€26,50')).replace('vanaf €29,50', 'vanaf €30,50')
    open(os.path.join(UIT, bestand), 'w', encoding='utf-8', newline='\n').write(doc)


def paginakop(kruimels, titel_html, lead='', beeld='', knoppen='', feiten='', woord=''):
    kr = '<nav class="kruimel" aria-label="Kruimelpad"><a href="index.html">Home</a>%s</nav>' % ''.join(
        '<span>%s</span>' % (('<a href="%s">%s</a>' % (k[1], e(k[0]))) if isinstance(k, tuple) else e(k)) for k in kruimels)
    return '''<section class="paginakop korrel%s"><div class="binnen">
  <div>%s<h1 class="kop kop-l">%s</h1>%s%s%s</div>
  %s
</div>%s</section>''' % ('' if beeld else ' geen-beeld', kr, titel_html,
                         '<p class="lead">%s</p>' % lead if lead else '', feiten,
                         '<div class="knoppen">%s</div>' % knoppen if knoppen else '',
                         '<figure class="kader kantel-r toon"><img src="img/%s.webp" alt=""></figure>' % beeld if beeld else '',
                         '<span class="hero-woord kop lijnkop" aria-hidden="true">%s</span>' % woord if woord else '')


def slot(titel='Join the <span class="lijnkop">Fresh</span> Family', tekst='Schrijf je in bij Dansschool Fresh en start morgen al met jouw favoriete les!',
         knoppen='<a class="knop" href="inschrijven.html">Ik wil mij inschrijven <span class="pijl">→</span></a><a class="knop is-wit" href="proefles.html">Eerst een gratis proefles</a>'):
    return '''<section class="slot"><div class="binnen"><div><h2 class="kop kop-l">%s</h2><p>%s</p></div><div class="knoppen">%s</div></div>
<span class="hero-woord kop" aria-hidden="true">Fresh</span></section>''' % (titel, tekst, knoppen)


def vragenblok(paren, voorvoegsel=''):
    uit = ''
    for i, (v, a) in enumerate(paren):
        vid = ' id="%s%d"' % (voorvoegsel, i) if voorvoegsel else ''
        uit += '<details%s><summary>%s</summary><div class="antwoord tekst">%s</div></details>' % (vid, e(v), alineas(a))
    return '<div class="vragen">%s</div>' % uit


def vraagparen(regels):
    paren = []
    for r in regels:
        if r.endswith('?') and len(r) < 120:
            paren.append((r, []))
        elif paren:
            paren[-1][1].append(r)
    return [p for p in paren if p[1]]


def momenten(ls, maxn=99):
    uit = ''
    for l in ls[:maxn]:
        extra = '<span class="vol">Vol · wachtlijst</span>' if l['vol'] else ''
        uit += ('<div class="moment"><div class="tijd"><small>%s</small><b>%s</b></div><div class="info"><b>%s</b>'
                '<span>%s · %s · %d min</span></div>%s</div>') % (l['dag'][:2], l['tijd'], e(l['label']), e(l['docent']), e(l['locatie']), l['duurMinuten'], extra)
    return '<div class="momenten">%s</div>' % uit


def formulier(velden, knop):
    """velden: lijst van ('h', titel) | (label, soort, opties/hint, breed)"""
    uit = ''
    for v in velden:
        if v[0] == 'h':
            uit += '<h3>%s</h3>' % e(v[1]); continue
        label, soort = v[0], v[1]
        extra = v[2] if len(v) > 2 else ''
        breed = ' breed' if len(v) > 3 and v[3] else ''
        vid = 'v-' + re.sub(r'[^a-z]', '', label.lower())[:18]
        if soort == 'select':
            veld = '<select id="%s"><option>Kies…</option>%s</select>' % (vid, ''.join('<option>%s</option>' % e(o) for o in extra))
        elif soort == 'tekstvak':
            veld = '<textarea id="%s"></textarea>' % vid
        elif soort == 'vink':
            uit += '<label class="vink breed"><input type="checkbox"> <span>%s</span></label>' % label; continue
        else:
            veld = '<input id="%s" type="%s">' % (vid, soort)
        hint = '<small>%s</small>' % e(extra) if extra and soort not in ('select',) else ''
        uit += '<div class="veld%s"><label for="%s">%s</label>%s%s</div>' % (breed, vid, e(label), veld, hint)
    return '<form class="formulier" data-demoform novalidate>%s<div class="breed"><button class="knop" type="submit">%s <span class="pijl">→</span></button></div></form>' % (uit, e(knop))


# ================================================================== HOME
def bouw_home():
    h = lees('home')
    intro = vind(h, 'Urban dansschool')
    proef = vind(h, 'Meld je aan')
    tekst_proef, punten = proef['r'][0], proef['r'][1:7]
    team = ''.join(docentkaart(*d) for d in DOCENTEN[:9]) + '<a class="teamlink" href="over.html#team"><b>Bekijk het hele team</b><i>→</i></a>'
    chips = ''.join('<a class="chip" href="lessen.html?leeftijd=%s">%s<small>%s</small></a>' % (l[0], e(l[1]), e(l[4])) for l in LEEFTIJDEN)
    inhoud = '''
<section class="hero heeft-video">
  <div class="hero-media"><img src="video/hero-laad.webp" alt="" fetchpriority="high">
    <video muted loop playsinline preload="none" poster="video/hero-laad.webp" data-webm="video/hero.webm" data-mp4="video/hero.mp4" aria-hidden="true" tabindex="-1"></video></div>
  <div class="binnen"><div class="hero-tekst">
    <span class="label">Dansschool Fresh</span>
    <h1 class="kop kop-xl"><span class="regel">Dé dansschool</span><span class="regel">van <span class="blauw">Weert</span></span><span class="regel lijnkop">en omgeving</span></h1>
  </div></div>
  <button class="hero-pauze" aria-pressed="false" hidden>Pauzeer video</button>
</section>

<div class="melding"><div class="binnen"><span>Dansschool Fresh is verhuisd: kom langs op Houtstraat 17 in Weert!</span><a href="https://maps.app.goo.gl/K6tDf6ENced4HaoF8" rel="noopener">Route bekijken →</a></div></div>

<section class="vlak"><div class="binnen twee">
  <div class="blok toon"><span class="label">Fresh Family</span><h2 class="kop kop-m">%s</h2><div class="tekst">%s</div>
    <div class="knoppen"><a class="pijllink" href="over.html">Ontdek meer over Fresh →</a></div></div>
  <figure class="kader is-zwart kantel-l toon v1" style="aspect-ratio:4/3"><img src="img/show-highschool.webp" alt="Leerlingen tijdens de eindshow Fresh High School" loading="lazy"></figure>
</div></section>

%s

<section class="vlak donker korrel" id="lesaanbod"><div class="binnen">
  <div class="sectiekop"><div><span class="label">Kies de les die bij je past</span><h2 class="kop kop-l">Lesaanbod</h2></div>
    <p>Bekijk ons gevarieerde lesaanbod. Voor beginners tot gevorderden en van jong tot oud. Voor ieder wat wils.</p></div>
  <div class="stijlrij is-veeg">%s</div>
  <div class="keuze-rij" style="margin-top:34px"><span class="oogje" style="align-self:center;margin-right:8px">Voor wie zoek je?</span>%s</div>
</div></section>

<section class="vlak papier" id="team"><div class="binnen">
  <div class="sectiekop"><div><span class="label">Het team</span><h2 class="kop kop-l">Maak kennis met onze docenten</h2></div>
    </div>
  <div class="teamstrook">%s</div>
</div></section>

<section class="vlak"><div class="binnen twee">
  <figure class="kader kantel-r toon" style="aspect-ratio:1/1"><img src="img/kidsdance.webp" alt="Kidsdance op het podium" loading="lazy"></figure>
  <div class="blok toon v1"><span class="label">Join our Fresh Family</span><h2 class="kop kop-m">Meld je aan voor een gratis proefles</h2>
    <div class="tekst"><p>%s</p></div>
    %s
    <div class="knoppen"><a class="knop" href="proefles.html">Gratis proefles <span class="pijl">→</span></a><a class="knop is-lijn" href="tarieven.html">Ontdek onze memberships</a></div></div>
</div></section>

%s

<section class="vlak donker korrel"><div class="binnen">
  <div class="sectiekop"><div><span class="label">Op het podium</span><h2 class="kop kop-l">Shows</h2></div>
    <p>Elk schooljaar sluiten we feestelijk af met een spectaculaire theatershow in het Munttheater in Weert. En in december is er de kerstshow.</p></div>
  <ul class="showlijst">
    <li><a href="kerstshow.html"><time>12 en 13 december 2026</time><b>Kerstshow 2026: De Magische Kerstster</b><i>Alles over de show →</i></a></li>
    <li><a href="shows.html"><time>15 t/m 18 juli 2027</time><b>Eindshows 2027</b><i>Munttheater Weert →</i></a></li>
  </ul>
  <div class="mozaiek" style="margin-top:44px">
    <figure class="a toon"><img src="img/show-jungle.webp" alt="Eindshow Jungle" loading="lazy"></figure>
    <figure class="b toon v1"><img src="img/show-zwartwit.webp" alt="Fresh Masterclass" loading="lazy"></figure>
    <figure class="d toon"><img src="img/show-kids.webp" alt="Jonge dansers tijdens de eindshow" loading="lazy"></figure>
    <figure class="e toon v1"><img src="img/modern.webp" alt="Modern" loading="lazy"></figure>
  </div>
</div></section>

%s''' % (e(intro['t'] or 'Dé urban dansschool in Weert en omstreken'), alineas(intro['r'][:2]), tape(),
         ''.join(stijltegel(s, True) for s in STIJLEN) + SHOWTEAMS_KAAL, chips, team, e(tekst_proef), lijst(punten, 'vinklijst twee-kol'), tape(True), slot())
    pagina('index.html', 'Dé dansschool van Weert en omgeving', inhoud, '', 'Urban dansschool in Weert en Stramproy. Bekijk het lesaanbod en plan een gratis proefles.',
           zoek=('Home', 'start begin'))


# ================================================================== LESSEN
def bouw_lessen():
    chips = '<button class="chip is-aan" data-alle data-van="0" data-tot="99" aria-pressed="true">Alles</button>' + ''.join(
        '<button class="chip" data-sleutel="%s" data-label="%s" data-van="%s" data-tot="%s" aria-pressed="false">%s<small>%s</small></button>' % (
            l[0], e(l[1].lower()), l[2], l[3], e(l[1]), e(l[4])) for l in LEEFTIJDEN)
    inhoud = paginakop(['Lessen'], 'Kies de les die <span class="lijnkop">bij je past</span>',
                       'Bekijk ons gevarieerde lesaanbod. Voor beginners tot gevorderden en van jong tot oud. Voor ieder wat wils.',
                       beeld='show-finale', woord='Lessen') + '''
<section class="vlak is-krap papier"><div class="binnen">
  <div class="keuze" data-keuze>
    <span class="oogje">Keuzehulp</span><h2 class="kop kop-m">Voor wie zoek je een les?</h2>
    <div class="keuze-rij">%s</div>
    <p class="keuze-uitkomst" aria-live="polite">Je ziet alle <b>%d stijlen</b>. Kies een leeftijd om te filteren.</p>
  </div>
  <div class="stijlrij">%s</div>
</div></section>

<section class="vlak"><div class="binnen twee">
  <div class="blok toon"><span class="label">Kies jouw moment om te dansen</span><h2 class="kop kop-m">Ontdek wanneer jouw les start</h2>
    <div class="tekst"><p>In het lesrooster zie je per dag alle lessen van Weert en Stramproy, met docent, leeftijd en of er nog plek is. Je plant er meteen je gratis proefles.</p></div>
    <div class="knoppen"><a class="knop" href="rooster.html">Bekijk het lesrooster <span class="pijl">→</span></a></div></div>
  <div class="toon v1">%s</div>
</div></section>
%s''' % (chips, len(STIJLEN), ''.join(stijltegel(s) for s in STIJLEN) + SHOWTEAMS,
         momenten([l for l in sorted(ROOSTER['lessen'], key=lambda l: (DAGEN.index(l['dag']), l['tijd'])) if l['stijl'].lower() not in NIET_OPENBAAR and l['dag'] == 'woensdag'][:6]),
         slot())
    pagina('lessen.html', 'Lesaanbod', inhoud, 'lessen.html', 'Alle dansstijlen van Dansschool Fresh, met keuzehulp op leeftijd.',
           zoek=('Lesaanbod', 'lessen stijlen dansstijlen aanbod keuzehulp leeftijd peuter kleuter kind tiener volwassenen'))


def bouw_stijl(s):
    sleutel, bron, naam, van, tot, onder = s
    VANAF[0] = '€26,50' if van < 8 else '€30,50'
    secs = lees(bron)
    eerste = [x for x in secs if x['n'] == 2][0]
    kenm = vind(secs, 'kenmerken')
    benieuwd = vind(secs, 'benieuwd')
    battle = vind(secs, 'battle')
    kleding = vind(secs, 'kledingadvies')
    proef = vind(secs, '^gratis proefles')
    show = vind(secs, 'jaarlijkse theatershow')
    ls = lessen_van(naam)
    namen = []
    for l in ls:
        for n in re.split(r'\s*&\s*', l['docent']):
            if n and n not in namen: namen.append(n)
    docs = [d for d in DOCENTEN if d[1].split()[0] in namen]
    locs = sorted(set(l['locatie'] for l in ls)) or ['Weert']
    feiten = '<p class="klein" style="margin-top:22px;font-size:16px;letter-spacing:.02em">%s  /  %s  /  %s</p>' % (
        e(leeftijd_tekst(van, tot).capitalize()), e(' & '.join(locs)), '%d lesmoment%s per week' % (len(ls), '' if len(ls) == 1 else 'en'))
    showdeel = ''
    if show['r']:
        paren = vraagparen(show['r'][2:])
        showdeel = '''<section class="vlak donker korrel"><div class="binnen twee is-boven">
  <div class="blok toon"><span class="label">Munttheater</span><h2 class="kop kop-m">Jaarlijkse theatershow</h2><div class="tekst">%s</div>
    <div class="knoppen"><a class="pijllink" href="shows.html">Alles over de shows →</a></div></div>
  <div class="toon v1">%s</div>
</div></section>''' % (alineas(show['r'][:2]), vragenblok(paren))
    docdeel = ''
    if docs:
        docdeel = '''<section class="vlak papier"><div class="binnen">
  <div class="sectiekop"><div><span class="label">Van wie krijg je les?</span><h2 class="kop kop-m">%s docenten</h2></div><a class="pijllink" href="over.html#team">Het hele team →</a></div>
  <div class="docenten%s">%s</div>
</div></section>''' % (e(naam), ' is-vijf' if len(docs) >= 5 else ' is-vier' if len(docs) == 4 else '', ''.join(docentkaart(*d) for d in docs))
    videodeel = ''
    if sleutel in VIDEO:
        videodeel = '''
<section class="vlak is-krap donker korrel"><div class="binnen">
  <div class="sectiekop"><div><span class="label">Video</span><h2 class="kop kop-m">%s in beeld</h2></div></div>
  <button class="yt kader toon" data-yt="%s" aria-label="Speel de video van %s af"><img src="img/yt-%s.webp" alt="" loading="lazy"><span class="yt-speel"><i></i>Speel video</span></button>
</div></section>
''' % (e(naam), VIDEO[sleutel], e(naam), sleutel)
    inhoud = paginakop([('Lessen', 'lessen.html'), naam], e(naam), e(onder), beeld=sleutel, feiten=feiten,
                       knoppen='<a class="knop" href="proefles.html?stijl=%s">Plan een proefles <span class="pijl">→</span></a><a class="knop is-lijn" href="#momenten">Lesmomenten</a>' % sleutel,
                       woord=e(naam)) + '''
<section class="vlak"><div class="binnen twee is-boven breedsmal">
  <div class="blok toon"><span class="label">%s</span><h2 class="kop kop-m">%s</h2><div class="tekst lead">%s</div>
    %s%s</div>
  <aside class="toon v1">
    <div class="kaart is-schaduw"><h3 class="kop kop-s">Kenmerken %s</h3>%s</div>
    <div class="kaart" style="margin-top:26px"><h3 class="kop kop-s">Kledingadvies les</h3>%s</div>
  </aside>
</div></section>
%s
<section class="vlak is-krap papier" id="momenten"><div class="binnen">
  <div class="sectiekop"><div><span class="label is-zwart">Wanneer?</span><h2 class="kop kop-m">%s in het rooster</h2></div>
    <a class="knop" href="rooster.html?stijl=%s">Open het rooster <span class="pijl">→</span></a></div>
  %s
  <p class="klein" style="margin-top:16px">Momentopname van het rooster. In het lesrooster zie je altijd de actuele tijden en of er plek is.</p>
</div></section>
%s
<section class="vlak"><div class="binnen twee">
  <div class="blok toon"><span class="label">Gratis proefles</span><h2 class="kop kop-m">Kom een keer meedoen</h2><div class="tekst">%s</div>
    <div class="knoppen"><a class="knop" href="proefles.html?stijl=%s">Plan een proefles <span class="pijl">→</span></a></div></div>
  <div class="toon v1"><p class="oogje" style="margin-bottom:12px">Meer informatie?</p>%s</div>
</div></section>
%s
%s''' % (e(eerste['t'].capitalize()) if eerste['t'].lower() != naam.lower() else 'De les', 'Wat is %s?' % e(naam), alineas(eerste['r']),
         '<h3 class="kop kop-s" style="margin:34px 0 10px">%s</h3><div class="tekst">%s</div>' % (e(benieuwd['t']), alineas(benieuwd['r'])) if benieuwd['r'] else '',
         '<h3 class="kop kop-s" style="margin:30px 0 10px">%s</h3><div class="tekst">%s</div>' % (e(battle['t']), alineas(battle['r'])) if battle['r'] else '',
         e(naam), lijst(kenm['r']), lijst(kleding['r']), videodeel, e(naam), sleutel,
         momenten(ls) if ls else '<p>De lesmomenten vind je in het lesrooster.</p>', docdeel,
         alineas(proef['r'][:2]), sleutel, HILDE, showdeel, slot())
    pagina('les-%s.html' % sleutel, naam, inhoud, 'lessen.html', '%s bij Dansschool Fresh: %s.' % (naam, onder),
           zoek=(naam, 'les dansles stijl ' + onder + ' ' + bron))


# ================================================================== ROOSTER
def bouw_rooster():
    w = open('D:/Claude/fresh-rooster-widget/redesign/lesrooster-v2.html', encoding='utf-8').read()
    w = w.replace('https://dansschoolfresh.com/wp-content/uploads/2026/12/', 'img/docent/')
    wacht = '''<script>
/* Demo: het rooster leest live mee met BuzzFlow, maar een aanmelding wordt hier NIET verstuurd. */
(function(){var echt=window.fetch;window.fetch=function(u,o){
  if(o&&o.method&&String(o.method).toUpperCase()!=='GET'){
    setTimeout(function(){window.freshMeld&&window.freshMeld('Demo','Dit is een ontwerpvoorstel: je aanmelding is niet verstuurd.');},300);
    return Promise.resolve(new Response(JSON.stringify({ok:true,demo:true}),{status:200,headers:{'Content-Type':'application/json'}}));}
  return echt.apply(this,arguments);};})();
</script>'''
    a = '<h1 class="fr-title">Lesrooster <span id="fr-titel-loc">Weert</span></h1>'
    assert w.count(a) == 1
    for bestand, kop, titel, oms, zoek in (
            ('rooster.html', 'Lesrooster', 'Lesrooster', 'Het actuele lesrooster van Weert en Stramproy, met gratis proefles.',
             ('Lesrooster', 'rooster tijden wanneer lestijden wachtlijst vol weert stramproy')),
            ('proefles.html', 'Proefles', 'Gratis proefles', 'Plan een gratis proefles bij Dansschool Fresh in Weert of Stramproy.',
             ('Gratis proefles', 'proefles proberen proefles aanvragen plannen gratis eerste les kennismaken'))):
        w2 = w.replace(a, '<div>' + a.replace('Lesrooster', kop) + '<p class="fr-sub">Kies een dag en plan direct je gratis proefles.</p></div>')
        inhoud = '''<div class="rooster-om"><div class="binnen"><div class="roostervel">
%s
%s
</div></div></div>''' % (wacht, w2)
        pagina(bestand, titel, inhoud, bestand, oms, zoek=zoek)


# ================================================================== TARIEVEN
def bouw_tarieven():
    t = lees('tarieven')
    plannen = [x for x in t if 'membership' in x['t'].lower()]
    grenzen = [(1, 1, True), (1, 1, False), (1.5, 2, False), (2.5, 4, False), (5, 5, False), (6, 6, False)]
    kaarten = ''
    for p, (mn, mx, kids) in zip(plannen, grenzen):
        naam = p['t'].replace(' membership', '').replace('Gold ** ', 'Gold**').replace(' **', '**').strip()
        prijs = p['r'][0]
        punten = [r for r in p['r'][2:6]]
        kaarten += ('<article class="tarief toon" data-min="%s" data-max="%s" data-prijs="%s"%s><span class="label jouw">Jouw membership</span>'
                    '<h3>%s</h3><p class="uur">%s</p><p class="prijs">%s<small>per maand</small></p>%s'
                    '<a class="knop is-klein" href="proefles.html">Proefles <span class="pijl">→</span></a></article>') % (
            mn, mx, e(prijs), ' data-kids' if kids else '', e(naam), e(punten[2]), e(prijs), lijst([punten[3], punten[0], punten[1]], ''))
    extra = [r for r in plannen[-1]['r'] if r.startswith('Dans je meer')]
    uren = ''.join('<button class="chip" data-uren="%s">%s uur</button>' % (u, str(u).replace('.', ',')) for u in (1, 1.5, 2, 2.5, 3, 4, 5, 6, 7))
    faq = lees('faq')
    betaal = vraagparen(vind(faq, 'Lidmaatschap')['r'])
    inhoud = paginakop(['Tarieven'], 'Tarieven', 'Je membership hangt af van hoeveel uur je per week danst. Alle dagen, alle vestigingen.', woord='Tarieven') + '''
<section class="vlak is-krap papier"><div class="binnen">
  <div class="keuze" data-tariefkiezer>
    <span class="oogje">Rekenhulp</span><h2 class="kop kop-m">Hoeveel uur dans je per week?</h2>
    <div class="keuze-rij">%s</div>
    <label class="vink" style="margin-top:18px"><input type="checkbox" id="tk-jong"> <span>De leerling is jonger dan 8 jaar</span></label>
    <p class="keuze-uitkomst" aria-live="polite">Kies je aantal uren en we markeren het juiste membership.</p>
  </div>
  <div class="tarieven">%s</div>
  <p style="margin-top:28px;max-width:70ch">%s Bij inschrijving betaal je eenmalig €10,- inschrijfgeld.</p>
</div></section>

<section class="vlak"><div class="binnen">
  <div class="sectiekop"><div><span class="label">Zo werkt het</span><h2 class="kop kop-m">Van proefles tot lid</h2></div></div>
  <ol class="stappen">
    <li class="toon"><b>Plan een gratis proefles</b><p>Kies een les in het rooster en doe een keer mee. Zo ontdek je of de stijl en de groep bij je passen.</p></li>
    <li class="toon v1"><b>Schrijf je in</b><p>Bevalt het? Vul het inschrijfformulier in en kies je les(sen) en membership.</p></li>
    <li class="toon v2"><b>Dans mee</b><p>Je betaalt per maand via automatische incasso en werkt met je groep toe naar de shows.</p></li>
  </ol>
  <div class="knoppen" style="margin-top:40px"><a class="knop" href="proefles.html">Gratis proefles <span class="pijl">→</span></a><a class="knop is-lijn" href="inschrijven.html">Direct inschrijven</a></div>
</div></section>

<section class="vlak papier"><div class="binnen twee is-boven smalbreed">
  <div class="blok"><span class="label is-zwart">Lidmaatschap & betaling</span><h2 class="kop kop-m">Goed om te weten</h2><p>Staat je vraag er niet bij? Kijk bij de <a class="tekstlink" href="faq.html">veelgestelde vragen</a>.</p></div>
  %s
</div></section>
%s''' % (uren, kaarten, e(extra[0]) if extra else '', vragenblok(betaal), slot())
    pagina('tarieven.html', 'Tarieven', inhoud, 'tarieven.html', 'Memberships van Dansschool Fresh, vanaf €26,50 per maand.',
           zoek=('Tarieven en memberships', 'prijs kosten wat kost contributie lesgeld membership kids bronze silver gold abonnement betalen'))


# ================================================================== SHOWS
# Shows voor het beeldoverzicht op shows.html. Een show toevoegen = een regel erbij (nieuwste bovenaan).
# image = bestand in img/ (zonder .webp), verticalLabel = shownaam staand in het smalle paneel, bottomLabel = jaartal onderaan
# ('' = volgnummer, None = niets), href = eigen pagina (None = demomelding), focus = object-position van de foto.
SHOWS = [
    dict(id='kerstshow-2026', title='Kerstshow 2026: De Magische Kerstster', image='acc-kerst', focus='50% 47%', verticalLabel='Kerstshow: De Magische Kerstster', bottomLabel='2026',
         subtitle='12 en 13 december 2026', detailPrimary='Kerstshow / Munttheater Weert',
         detailSecondary='Een familieshow voor de feestdagen.', href='kerstshow.html'),
    dict(id='jungle', title='Fresh Eindshow 2026: Jungle', image='acc-jungle', verticalLabel='Eindshow: Jungle', bottomLabel='2026',
         subtitle='19, 20 en 21 juni 2026', detailPrimary='Eindshow / Munttheater Weert',
         detailSecondary='De grote theatershow aan het einde van het seizoen.'),
    dict(id='freedom', title='Fresh Masterclass: Freedom', image='acc-freedom', verticalLabel='Masterclass: Freedom', bottomLabel='2026',
         subtitle='4 april 2026', detailPrimary='Masterclass',
         detailSecondary='Een voorstelling waar de liefde voor dans voorop staat.'),
    dict(id='high-school', title='Fresh High School', image='acc-highschool', verticalLabel='Fresh High School', bottomLabel='2025',
         subtitle='28 en 29 juni 2025', detailPrimary='Eindshow / Munttheater Weert',
         detailSecondary='De grote theatershow aan het einde van het seizoen.'),
    dict(id='masterclass', title='Fresh Masterclass', image='acc-masterclass', verticalLabel='Fresh Masterclass', bottomLabel='2024',
         subtitle='17 november 2024', detailPrimary='Masterclass',
         detailSecondary='Een voorstelling waar de liefde voor dans voorop staat.'),
    dict(id='fresh-fest', title='Fresh Fest', image='acc-fest', verticalLabel='Fresh Fest', bottomLabel='2024',
         subtitle='28 en 29 juni 2024', detailPrimary='Eindshow / Munttheater Weert',
         detailSecondary='De grote theatershow aan het einde van het seizoen.'),
    dict(id='circus', title='Eindshow 2023: Circus', image='acc-circus', verticalLabel='Eindshow: Circus', bottomLabel='2023',
         subtitle='1 en 2 juli 2023', detailPrimary='Eindshow / Munttheater Weert',
         detailSecondary='De grote theatershow aan het einde van het seizoen.'),
]


# Inhoud van de showpagina's (show-<id>.html), overgenomen van de huidige site. De foto's staan in
# _bron/showfotos.json (img/show-<id>-NN.webp). tekst = alinea's, links = knoppen naar alle beelden, yt = YouTube-id.
DRIVE = 'https://drive.google.com/drive/folders/%s?usp=sharing'
SHOWINFO = {
    'jungle': dict(soort='Eindshow', tekst=[
        'Wat een spektakel was het dit jaar! In maar liefst 5 uitverkochte voorstellingen namen onze dansers je mee op een waanzinnig avontuur. Het verhaal? Een kantoormedewerker die de dagelijkse deadlines niet meer aankan, besluit te vluchten op vakantie… maar crasht midden in de jungle! Daar ontmoet ze Tarzan en ontdekken ze samen de geheimen van het wildparadijs. Aan het einde staat ze voor de ultieme keuze: blijft ze in de jungle bij haar grote liefde, of keert ze terug naar de realiteit?',
        'Herbeleef de magie, de energie en het danstalent!'],
        links=[("Kijk de show terug", '#terugkijken'), ("Bekijk foto's", DRIVE % '1ben6PEmPqUMzAuveTXvWF9JnWU1hFX-B')]),
    'freedom': dict(soort='Masterclass', tekst=[
        'De beste dansers van Dansschool Fresh hebben alles gegeven om van FREEDOM een show te maken vol liefde, kracht en emotie. Een voorstelling die raakte, verraste en verbond — met momenten van pure energie, maar ook met ruimte voor gevoel. Een lach en een traan.'],
        links=[('Kijk de hele show', '#terugkijken'), ('Alle dansen los', '#dansen')]),
    'high-school': dict(soort='Eindshow', tekst=[
        'Onze jaarlijkse eindshow stond dit keer helemaal in het teken van Fresh High School! Vier shows lang knalde de energie van het podium. Van football tot zomerse bijbaantjes en van cheerleaders tot het ultieme schoolfeest – alles kwam voorbij. Wat een feest!'],
        links=[('Bekijk ze hier!', DRIVE % '1JxTLBF39IRV5o8I9PKqUZmjOXCoVwxbN')]),
    'masterclass': dict(soort='Masterclass', tekst=[
        'Dansschool Fresh heeft onwijs veel talent in huis, niet alleen de leerlingen maar ook de docenten hebben bijzonder veel danservaring. Dit talent verdiende een bijzonder podium. Op zondag 17 november 2024 gaven de leerlingen en docenten van Dansschool Fresh daarom één voorstelling, Masterclass. Het was een voorstelling waar de liefde voor dans voorop stond en voelbaar was, dans van het aller hoogste niveau.'],
        links=[('Bekijk ze hier!', DRIVE % '19Pe8kVcqVrbO0P3pkBjVfzGlkY4sXrku')]),
    'fresh-fest': dict(soort='Eindshow', tekst=[
        'De jaarlijkse eindshow, met dit keer het thema: Fresh Fest. De docenten en leerlingen van Dansschool Fresh namen je mee in een waar festival-weekend. Van haasten naar het festival tot de tofste headliners, ze dansten je er zo doorheen!'],
        links=[('Bekijk ze hier!', DRIVE % '1TGfbn57EfcwwxqsS0TGI_6hZu-JFyjsy')]),
    'circus': dict(soort='Eindshow', tekst=[],
        links=[('Bekijk ze hier!', DRIVE % '1E4odfhsok6OtVwbx9l3FcN-rLepUIWlU')]),
}


def show_href(s):
    if s.get('href'): return s['href']
    return 'show-%s.html' % s['id'] if s['id'] in SHOWINFO else None


def showvideo_deel(s, sv):
    """Terugkijkdeel van een showpagina: voorstellingen met dag (Jungle) of hele show plus catalogus (Freedom)."""
    if not sv: return ''
    if sv.get('shows'):
        delen = ''
        for i, v in enumerate(sv['shows'], 1):
            delen += """<div class="terugkijk" id="show-%d">
  <div class="terugkijk-kop"><div><span class="label">%s</span><h3 class="kop kop-m">%s</h3></div><a class="tekstlink" href="https://drive.google.com/file/d/%s/view" target="_blank" rel="noopener">Open in Google Drive →</a></div>
  <button class="yt kader toon" data-drive="%s" aria-label="Speel de video van %s af"><img src="img/drive-%s-%d.webp" alt="" loading="lazy"><span class="yt-speel"><i></i>Speel video</span></button>
</div>""" % (i, e(v['wanneer']), e(v['naam']), v['drive'], v['drive'], e(v['naam']), s['id'], i)
        keuze = ''.join('<a class="knop%s" href="#show-%d">%s</a>' % ('' if i == 1 else ' is-lijn', i, e(v['naam'])) for i, v in enumerate(sv['shows'], 1))
        return """
<section class="vlak donker korrel" id="terugkijken"><div class="binnen">
  <div class="sectiekop"><div><span class="label">Video</span><h2 class="kop kop-l">Kijk de show <span class="lijnkop">terug</span></h2><p class="lead">Kies jouw voorstelling en kijk de hele show terug.</p></div></div>
  <div class="knoppen terugkijk-keuze">%s</div>
%s
</div></section>""" % (keuze, delen)
    kaarten = ''
    for i, v in enumerate(sv['stukken'], 1):
        kaarten += ('<button class="dans" data-yt="%s" data-titel="%s" data-download="%s" aria-label="Speel %s af">'
                    '<span class="dans-beeld"><img src="img/yt-%s-%02d.webp" alt="" width="640" height="360" loading="lazy"><i></i></span>'
                    '<span class="dans-tekst"><em>%02d</em><b>%s</b></span></button>') % (
            v['yt'], e(v['titel']), e(v.get('download', '')), e(v['titel']), s['id'], i, i, e(v['titel']))
    return """
<section class="vlak is-krap donker korrel" id="terugkijken"><div class="binnen">
  <div class="sectiekop"><div><span class="label">Video</span><h2 class="kop kop-l">Kijk de hele show <span class="lijnkop">terug</span></h2></div>
    <a class="tekstlink" href="https://youtu.be/%s" target="_blank" rel="noopener">Open op YouTube →</a></div>
  <button class="yt kader toon" data-yt="%s" aria-label="Speel de hele show %s af"><img src="img/yt-%s-heel.webp" alt="" loading="lazy"><span class="yt-speel"><i></i>Speel de hele show</span></button>
</div></section>
<section class="vlak" id="dansen"><div class="binnen">
  <div class="sectiekop"><div><span class="label is-zwart">%d dansen</span><h2 class="kop kop-l">Alle dansen <span class="lijnkop">los bekijken</span></h2><p class="lead">Kies een dans; de video speelt hier direct af.</p></div></div>
  <div class="dansspeler" hidden>
    <div class="dansspeler-kop"><div><span class="label is-zwart">Nu in beeld</span><h3 class="kop kop-s" data-danstitel></h3></div>
      <div class="dansspeler-links"><a class="tekstlink" data-dansyt href="#" target="_blank" rel="noopener">Open op YouTube →</a><a class="tekstlink" data-dansdl href="#" target="_blank" rel="noopener">Download →</a></div></div>
    <div class="dansspeler-beeld kader"></div>
  </div>
  <div class="dansen">%s</div>
</div></section>""" % (sv['heel'], sv['heel'], e(s['title']), s['id'], len(sv['stukken']), kaarten)


def bouw_showpaginas():
    fotos = json.load(open(os.path.join(HIER, 'showfotos.json'), encoding='utf-8'))
    showvideos = json.load(open(os.path.join(HIER, 'showvideos.json'), encoding='utf-8'))
    for nr, s in enumerate(SHOWS):
        info = SHOWINFO.get(s['id'])
        if not info: continue
        knoppen = ''.join('<a class="knop%s" href="%s"%s>%s <span class="pijl">→</span></a>' % (' is-lijn' if i else '', e(u), '' if u.startswith('#') else ' target="_blank" rel="noopener"', e(t))
                          for i, (t, u) in enumerate(info['links']))
        beelden = '''<div class="kaart is-schaduw toon v1"><h2 class="kop kop-s">Benieuwd naar alle showbeelden?</h2>%s<div class="knoppen">%s</div></div>''' % (
            '<p>%s</p>' % e(info['noot']) if info.get('noot') else '', knoppen)
        if info['tekst']:
            deel = '''<section class="vlak"><div class="binnen twee is-boven breedsmal">
  <div class="blok toon"><span class="label">%s</span><h2 class="kop kop-m">Terugblik</h2><div class="tekst lead">%s</div></div>
  <aside>%s</aside>
</div></section>''' % (e(info['soort']), ''.join('<p>%s</p>' % e(a) for a in info['tekst']), beelden)
        else:
            deel = '<section class="vlak is-krap"><div class="binnen" style="max-width:720px">%s</div></section>' % beelden
        video = showvideo_deel(s, showvideos.get(s['id']))
        if info.get('yt') and not video:
            video = '''
<section class="vlak is-krap donker korrel"><div class="binnen">
  <div class="sectiekop"><div><span class="label">Video</span><h2 class="kop kop-m">De show in beeld</h2></div></div>
  <button class="yt kader toon" data-yt="%s" aria-label="Speel de video van %s af"><img src="img/yt-%s.webp" alt="" loading="lazy"><span class="yt-speel"><i></i>Speel video</span></button>
</div></section>''' % (info['yt'], e(s['title']), s['id'])
        galerij = ''.join('<button class="galerij-foto" data-groot="img/%s.webp" aria-label="Foto %d van %s vergroten"><img src="img/%s.webp" alt="" width="%d" height="%d" loading="lazy"></button>' % (
            f[0], i, e(s['title']), f[0], f[1], f[2]) for i, f in enumerate(fotos.get(s['id'], []), 1))
        buren = ''
        for richting, j in (('Nieuwere show', nr - 1), ('Oudere show', nr + 1)):
            if 0 <= j < len(SHOWS) and show_href(SHOWS[j]):
                buren += '<a class="showbuur" href="%s"><span>%s</span><b>%s</b></a>' % (show_href(SHOWS[j]), richting, e(SHOWS[j]['title']))
            else:
                buren += '<span></span>'
        inhoud = paginakop([('Shows', 'shows.html'), s['title']], e(s['title']), e(s['subtitle']), beeld=s['image'], woord=e(s['bottomLabel'])) + deel + video + '''
<section class="vlak papier"><div class="binnen">
  <div class="sectiekop"><div><span class="label is-zwart">Foto's</span><h2 class="kop kop-m">Beelden van de show</h2></div></div>
  <div class="galerij">%s</div>
</div></section>
<section class="vlak is-krap"><div class="binnen"><div class="showburen">%s</div>
  <div class="knoppen" style="margin-top:28px"><a class="pijllink" href="shows.html">Alle shows →</a></div></div></section>
%s''' % (galerij, buren, slot('Ook meedansen <span class="lijnkop">op het podium?</span>', 'Schrijf je in bij Dansschool Fresh en dans volgend jaar ook mee!',
                                '<a class="knop" href="proefles.html">Gratis proefles <span class="pijl">→</span></a><a class="knop is-wit" href="inschrijven.html">Inschrijven</a>'))
        pagina('show-%s.html' % s['id'], s['title'], inhoud, 'shows.html', '%s van Dansschool Fresh, %s: terugblik met beelden.' % (s['title'], s['subtitle']),
               zoek=(s['title'], 'show terugblik foto beelden video ' + info['soort']))


def showaccordeon(shows):
    """Horizontaal beeldoverzicht: een paneel per show, klapt open bij hover, focus of tik."""
    uit = ''
    for nr, s in enumerate(shows, 1):
        cijfer = s.get('bottomLabel', '')
        if cijfer == '': cijfer = '%02d' % nr
        doel = 'href="%s"' % show_href(s) if show_href(s) else 'href="#" data-demo="Deze show heeft nog geen eigen pagina in het voorstel."'
        uit += ('<a class="acc-paneel" %s aria-expanded="false" aria-label="%s, %s">'
                '<img src="img/%s.webp" alt="" loading="lazy"%s>'
                '<span class="acc-staand" aria-hidden="true"><i>%s</i><b>%s</b></span>'
                '<span class="acc-info"><b>%s</b></span>'
                '%s</a>') % (
            doel, e(s['title']), e(s['subtitle']), s['image'],
            ' style="object-position:%s"' % s['focus'] if s.get('focus') else '',
            e(s['verticalLabel']), e(s['verticalLabel']), e(s['title']),
            '<span class="acc-cijfer" aria-hidden="true">%s</span>' % e(cijfer) if cijfer else '')
    return '<div class="acc" style="--n:%d">%s</div>' % (len(shows), uit)


def bouw_shows():
    s = lees('shows')
    lijst_html = showaccordeon(SHOWS)
    soorten = ''
    for naam, klasse in (('Eindshow', ''), ('Kerstshow', ' v1'), ('masterclass', ' v2')):
        sec = vind(s, '^' + naam + '$')
        soorten += '<div class="kaart toon%s"><h3 class="kop kop-s">%s</h3><p>%s</p></div>' % (klasse, e(naam.capitalize()), e(' '.join(sec['r'])))
    mee = vind(s, 'meedansen')
    inhoud = paginakop(['Shows'], 'Op het <span class="lijnkop">podium</span>',
                       'Elk schooljaar sluiten we bij Dansschool Fresh feestelijk af met een spectaculaire theatershow in het Munttheater in Weert.',
                       beeld='shows-kop', woord='Shows') + '''
<section class="vlak donker korrel"><div class="binnen">
  <div class="sectiekop"><div><span class="label">Show informatie</span><h2 class="kop kop-m">Agenda en terugblik</h2></div></div>
</div>
%s
</section>

<section class="vlak papier"><div class="binnen">
  <div class="sectiekop"><div><span class="label is-zwart">Drie keer per jaar</span><h2 class="kop kop-m">Onze voorstellingen</h2></div></div>
  <div class="kaartrij">%s</div>
</div></section>

<section class="vlak"><div class="binnen">
  <div class="mozaiek">
    <figure class="a toon"><img src="img/show-publiek.webp" alt="" loading="lazy"></figure><figure class="b toon v1"><img src="img/show-zwartwit.webp" alt="" loading="lazy"></figure>
    <figure class="c toon v1"><img src="img/show-duo.webp" alt="" loading="lazy"></figure><figure class="d toon"><img src="img/show-circus.webp" alt="" loading="lazy"></figure>
    <figure class="e toon v1"><img src="img/show-solo.webp" alt="" loading="lazy"></figure><figure class="f toon"><img src="img/show-groep.webp" alt="" loading="lazy"></figure>
    <figure class="b toon v1"><img src="img/show-fest.webp" alt="" loading="lazy"></figure>
  </div>
</div></section>
%s''' % (lijst_html, soorten, slot('Ook meedansen <span class="lijnkop">op het podium?</span>', e(' '.join(mee['r'][1:2]) or 'Schrijf je in bij Dansschool Fresh en dans volgend jaar ook mee!'),
                                    '<a class="knop" href="proefles.html">Gratis proefles <span class="pijl">→</span></a><a class="knop is-wit" href="inschrijven.html">Inschrijven</a>'))
    pagina('shows.html', 'Shows', inhoud, 'shows.html', 'Eindshow, kerstshow en masterclass van Dansschool Fresh in het Munttheater.',
           zoek=('Shows', 'show voorstelling eindshow kerstshow masterclass munttheater optreden kaarten tickets'))

    k = lees('kerstshow-2026')
    intro = vind(k, 'MAGISCHE KERSTSTER')
    plan = vind(k, 'showplanning')
    kaart = vind(k, 'Kaartverkoop')
    vrij = vind(k, 'vrijwilligers')
    tijden = [r for r in intro['r'] if re.match(r'(Zaterdag|Zondag) \d', r)]
    rest = [r for r in intro['r'] if r not in tijden and not r.lower().startswith(('bekijk', 'kom je'))]
    inhoud = paginakop([('Shows', 'shows.html'), 'Kerstshow 2026'], 'Kerstshow 2026: <span class="lijnkop">De Magische Kerstster</span>', e(rest[0]) if rest else '',
                       knoppen='<a class="knop" href="https://www.munttheater.nl/agenda/de-magische-kerstster-dansschool-fresh#bestel-tickets" rel="noopener">Koop tickets <span class="pijl">→</span></a><a class="knop is-lijn" href="#planning">Showplanning</a>',
                       beeld='show-kids', woord='Kerst') + '''
<section class="vlak"><div class="binnen twee is-boven">
  <div class="blok"><span class="label">Het verhaal</span><h2 class="kop kop-m">De Magische Kerstster</h2><div class="tekst">%s</div></div>
  <div class="kaart is-zwart"><h3 class="kop kop-s">Wanneer?</h3>%s<p style="margin-top:14px"><a class="tekstlink" href="https://www.munttheater.nl/agenda/de-magische-kerstster-dansschool-fresh#bestel-tickets" rel="noopener">%s</a></p></div>
</div></section>
<section class="vlak papier" id="planning"><div class="binnen">
  <div class="sectiekop"><div><span class="label is-zwart">Voor dansers en ouders</span><h2 class="kop kop-m">De showplanning</h2></div></div>
  <div class="tekst smal">%s</div>
  <div class="kaartrij" style="margin-top:34px">
    <a class="kaart" href="img/kerst-1.webp"><h3 class="kop kop-s">Show 1</h3><img src="img/kerst-1.webp" alt="Planning show 1" loading="lazy"></a>
    <a class="kaart" href="img/kerst-2.webp"><h3 class="kop kop-s">Show 2</h3><img src="img/kerst-2.webp" alt="Planning show 2" loading="lazy"></a>
    <a class="kaart" href="img/kerst-3.webp"><h3 class="kop kop-s">Show 3</h3><img src="img/kerst-3.webp" alt="Planning show 3" loading="lazy"></a>
  </div>
</div></section>
<section class="vlak" id="vrijwilligers"><div class="binnen twee">
  <div class="blok"><span class="label">Vrijwilligers</span><h2 class="kop kop-m">Kom je backstage helpen?</h2><div class="tekst">%s</div>
    <div class="knoppen"><a class="knop" href="mailto:hilde@dansschoolfresh.com">Meld je aan bij Hilde <span class="pijl">→</span></a></div></div>
  <figure class="kader kantel-r" style="aspect-ratio:4/3"><img src="img/show-vloer.webp" alt="" loading="lazy"></figure>
</div></section>''' % (alineas(rest[1:]), lijst(tijden), e(' '.join(kaart['r'][:1])), alineas(plan['r'][:2]), alineas([r for r in vrij['r'] if len(r) > 40][:3]))
    oud_inhoud = inhoud
    # Terugkijkpagina: staat klaar in _bron/kerstvideos.json; vervangt kerstshow.html pas als daar "live": true staat.
    kv_pad = os.path.join(HIER, 'kerstvideos.json')
    kv = json.load(open(kv_pad, encoding='utf-8')) if os.path.exists(kv_pad) else None
    nieuw = None
    if kv:
        delen = []
        for i, s in enumerate(kv['shows'], 1):
            if s.get('yt'):
                speler = ('<button class="yt kader toon" data-yt="%s" aria-label="Speel de video van %s af"><img src="img/yt-kerst-%d.webp" alt="" loading="lazy">'
                          '<span class="yt-speel"><i></i>Speel video</span></button>' % (s['yt'], e(s['naam']), i))
                extra = '<a class="tekstlink" href="https://youtu.be/%s" target="_blank" rel="noopener">Open op YouTube →</a>' % s['yt']
            else:
                speler = '<div class="terugkijk-leeg kader toon">De video van deze show volgt</div>'
                extra = ''
            delen.append('''<div class="terugkijk" id="show-%d">
  <div class="terugkijk-kop"><div><span class="label is-zwart">%s</span><h2 class="kop kop-m">%s</h2></div>%s</div>
  %s
</div>''' % (i, e(s['wanneer']), e(s['naam']), extra, speler))
        knoppen = ''.join('<a class="knop%s" href="#show-%d">%s</a>' % ('' if i == 1 else ' is-lijn', i, e(s['naam'])) for i, s in enumerate(kv['shows'], 1))
        nieuw = paginakop([('Shows', 'shows.html'), 'Kerstshow 2026'], 'Kerstshow 2026: <span class="lijnkop">De Magische Kerstster</span>',
                          'Op 12 en 13 december 2026 stonden we drie keer in het Munttheater. Kijk hier jouw show terug.',
                          knoppen=knoppen, beeld='acc-kerst', woord='Kerst') + '''
<section class="vlak papier"><div class="binnen">
%s
</div></section>''' % '\n'.join(delen) + slot('Dans mee in de volgende show', 'Ontdek jouw favoriete les en wie weet sta jij volgend jaar ook op het podium.',
                                                '<a class="knop" href="proefles.html">Gratis proefles <span class="pijl">→</span></a><a class="knop is-wit" href="shows.html">Alle shows</a>')
    if nieuw and kv.get('live'):
        pagina('kerstshow.html', 'Kerstshow 2026', nieuw, 'shows.html', 'Kijk de kerstshow De Magische Kerstster van 12 en 13 december 2026 terug.',
               zoek=('Kerstshow 2026: De Magische Kerstster', 'kerst kerstshow terugkijken video show film'))
    else:
        pagina('kerstshow.html', 'Kerstshow 2026', oud_inhoud, 'shows.html', 'Alles over de kerstshow De Magische Kerstster op 12 en 13 december 2026.',
               zoek=('Kerstshow 2026: De Magische Kerstster', 'kerst kerstshow planning kleedkamer tickets kaarten vrijwilligers backstage'))
        if nieuw:
            pagina('kerstshow-concept.html', 'Kerstshow 2026', nieuw, 'shows.html', 'Concept terugkijkpagina.', zoek=False)


# ================================================================== OVER + NIEUWS
def bouw_over():
    o = lees('over-ons')
    welkom = vind(o, 'welkom bij')
    org = vind(o, 'de organisatie')
    ZOEK.append({'s': 'Pagina', 't': 'Team en docenten', 'u': 'over.html#team', 'k': 'docent docenten leraar juf wie geeft les ' + ' '.join(d[1] for d in DOCENTEN), 'o': 'De docenten van Dansschool Fresh.'})
    groei = vind(o, 'de groei')
    weert = vind(lees('dansschool-weert'), '^Dansschool Weert')
    stram = vind(lees('dansschool-stramproy'), '^Dansschool Stramproy')
    soll = vind(o, '^Solliciteren')
    functies = [r for r in soll['r'] if r.startswith(('Docent', 'Vervang'))]
    inhoud = paginakop(['Over Fresh'], 'Welkom bij <span class="lijnkop">Dansschool Fresh</span>', e(welkom['r'][0]), beeld='duo-podium', woord='Family') + '''
<section class="vlak is-krap"><div class="binnen twee breedsmal">
  <div class="blok toon"><span class="label">Sinds 2012</span><h2 class="kop kop-m">De groei van Dansschool Fresh</h2><div class="tekst">%s</div>
    <div class="knoppen"><a class="knop" href="proefles.html">Gratis proefles <span class="pijl">→</span></a></div></div>
  <figure class="kader is-zwart kantel-r toon v1" style="aspect-ratio:1/1;max-width:440px;width:100%%;justify-self:center"><img src="img/opening.webp" alt="Opening van de nieuwe locatie aan de Houtstraat" loading="lazy"></figure>
</div></section>

<section class="vlak is-krap papier" id="team"><div class="binnen">
  <div class="sectiekop"><div><span class="label is-zwart">Het team</span><h2 class="kop kop-m">Maak kennis met onze docenten</h2></div>
    </div>
  <div class="docenten">%s</div>
</div></section>

<section class="vlak is-krap"><div class="binnen twee">
  <figure class="kader is-zwart kantel-l toon" style="aspect-ratio:16/9"><img src="img/duo.webp" alt="Sophie Mattens en Hilde Lambers" loading="lazy"></figure>
  <div class="blok toon v1"><span class="label">De organisatie</span><h2 class="kop kop-m">Een gouden duo</h2><div class="tekst">%s</div></div>
</div></section>

<section class="vlak donker korrel"><div class="binnen"><p class="citaat toon">“Ik kwam voor het dansen en ging weg met <span class="blauw">vrienden voor het leven</span>”</p></div></section>

<section class="vlak papier" id="locaties"><div class="binnen">
  <div class="sectiekop"><div><span class="label is-zwart">Twee locaties</span><h2 class="kop kop-m">Weert en Stramproy</h2></div></div>
  <div class="kaartrij is-twee">
    <div class="kaart is-schaduw toon"><div class="adres"><b>Dansschool Weert</b><p>Hoofdlocatie · Houtstraat 17, 6001 SJ Weert</p></div><div class="tekst" style="margin:16px 0">%s</div>%s
      <div class="knoppen" style="margin-top:22px"><a class="knop is-klein" href="rooster.html">Rooster Weert <span class="pijl">→</span></a><a class="pijllink" href="https://maps.app.goo.gl/7xudetYYdGsBzwEo9" rel="noopener">Route →</a></div></div>
    <div class="kaart is-schaduw toon v1"><div class="adres"><b>Dansschool Stramproy</b><p>Kidsdance, streetdance en breakdance</p></div><div class="tekst" style="margin:16px 0">%s</div>%s
      <div class="knoppen" style="margin-top:22px"><a class="knop is-klein" href="rooster.html">Rooster Stramproy <span class="pijl">→</span></a></div></div>
  </div>
</div></section>

<section class="vlak" id="vacatures"><div class="binnen twee is-boven">
  <div class="blok"><span class="label">Vacatures</span><h2 class="kop kop-m">Solliciteer en word dansdocent bij Fresh!</h2><div class="tekst"><p>%s</p></div>%s</div>
  <div class="kaart is-schaduw">%s</div>
</div></section>
%s''' % (alineas(groei['r'][:4]), ''.join(docentkaart(*d) for d in DOCENTEN), alineas(org['r']), alineas(weert['r'][:2]), lijst(weert['r'][2:5]), alineas(stram['r'][:2]), lijst(stram['r'][2:5]),
         e(soll['r'][0]), lijst(functies),
         formulier([('Naam', 'text'), ('E-mailadres', 'email'), ('Telefoonnummer', 'tel'), ('Functie', 'select', functies),
                    ('Upload hier je CV', 'file', '', True), ('Motivatie', 'tekstvak', '', True)], 'Verstuur'), slot())
    pagina('over.html', 'Over Fresh', inhoud, 'over.html', 'Het verhaal van Dansschool Fresh, de locaties en vacatures.',
           zoek=('Over Fresh, team, locaties en vacatures', 'over ons verhaal geschiedenis locatie adres weert stramproy houtstraat vacature solliciteren werken'))

    n = lees('nieuws')
    items = [x for x in n if x['n'] == 2 and x['r'] and 'Lees meer' in ' '.join(x['r'])]
    beelden = ['nieuws-verhuisd', 'nieuws-overdracht']
    kaarten = ''
    for i, it in enumerate(items[:2]):
        kaarten += '''<article class="twee toon" style="margin-bottom:70px"><figure class="kader %s" style="aspect-ratio:4/3"><img src="img/%s.webp" alt="" loading="lazy"></figure>
<div class="blok"><span class="label">Nieuws</span><h2 class="kop kop-m">%s</h2><p>%s</p><div class="knoppen"><a class="pijllink" href="#" data-demo="Het volledige bericht staat op de huidige site en krijgt dezelfde nieuwe opmaak; het zit niet in dit voorstel.">Lees meer →</a></div></div></article>''' % (
            'kantel-l' if i % 2 == 0 else 'kantel-r is-zwart', beelden[i], e(it['t'].capitalize() if it['t'].isupper() else it['t']), e(it['r'][0]))
    inhoud = paginakop([('Over Fresh', 'over.html'), 'Nieuws'], 'Nieuws', woord='Nieuws') + '<section class="vlak"><div class="binnen">%s</div></section>%s' % (kaarten, slot())
    pagina('nieuws.html', 'Nieuws', inhoud, 'over.html', 'Nieuws van Dansschool Fresh.', zoek=('Nieuws', 'nieuws verhuisd verhuizing houtstraat'))


# ================================================================== BOEK ONS
def bouw_boekons():
    w = lees('workshops')
    intro = w[1]['r'] if len(w) > 1 else []
    punten = [r for r in intro if len(r) < 60 and r not in ('Kinderfeestjes', 'Schoolworkshops', 'Huwelijksdans', 'Vrijgezellenfeest')]
    blokken = ''
    # Dezelfde foto's als op de huidige workshoppagina (achtergronden van de vier blokken daar).
    data = [('Kinderfeestjes', 'kinderfeestjes', 'ws-kinderfeestjes', 'hilde'), ('Schoolworkshops', 'school', 'ws-school', 'hilde'),
            ('Huwelijksdans', 'huwelijk', 'ws-huwelijk', 'sophie'), ('Vrijgezellenfeest', 'vrijgezel', 'ws-vrijgezel', 'sophie')]
    plek = {}
    for i, (naam, anker, beeld, wie) in enumerate(data):
        sec = vind(w, '^' + naam)
        tekst = [r for r in sec['r'] if len(r) > 70]
        punt = [r for r in sec['r'] if len(r) <= 70 and not r.lower().startswith(('meer info', 'denk aan'))]
        fig = '<figure class="kader %s toon" style="aspect-ratio:4/3"><img src="img/%s.webp" alt="" loading="lazy"%s></figure>' % ('kantel-l' if i % 2 else 'kantel-r is-zwart', beeld, ' style="object-position:%s"' % plek[beeld] if beeld in plek else '')
        blok = '''<div class="blok toon v1"><span class="label">Workshop</span><h2 class="kop kop-m">%s</h2><div class="tekst">%s</div>%s
<div class="knoppen"><a class="knop" href="mailto:%s@dansschoolfresh.com">Meer info of boeken? <span class="pijl">→</span></a></div></div>''' % (
            e(naam), alineas(tekst), lijst(punt) if punt else '', wie)
        blokken += '<section class="vlak%s" id="%s"><div class="binnen twee">%s</div></section>' % (' papier' if i % 2 else '', anker, (blok + fig) if i % 2 else (fig + blok))
    ankers = ''.join('<a class="knop is-lijn is-klein" href="#%s">%s</a>' % (a, n) for n, a, _, _ in data)
    inhoud = paginakop(['Workshops'], 'Workshops bij <span class="lijnkop">Dansschool Fresh</span>', e(intro[0]) if intro else '',
                       knoppen=ankers, woord='Workshops') + '''
<section class="vlak is-krap donker"><div class="binnen">%s</div></section>
%s
%s''' % (lijst(punten, 'vinklijst twee-kol'), blokken,
         slot('Boek jouw workshop <span class="lijnkop">bij Fresh!</span>', e(vind(w, 'Boek jouw workshop')['r'][0]),
              '<a class="knop" href="contact.html">Contact opnemen <span class="pijl">→</span></a><a class="knop is-wit" href="events.html">Fresh op jouw event</a>'))
    pagina('workshops.html', 'Workshops', inhoud, 'workshops.html', 'Kinderfeestjes, schoolworkshops, huwelijksdans en vrijgezellenfeesten bij Dansschool Fresh.',
           zoek=('Workshops', 'workshop kinderfeestje verjaardag feestje school ckv huwelijksdans openingsdans bruiloft vrijgezellenfeest boeken'))

    b = lees('boekingen')
    ev = vind(b, 'op jouw event')
    waar = vind(b, 'waarvoor')
    chor = vind(b, 'Choreografie op maat')
    boek = vind(b, '^boek dansschool fresh')
    inhoud = paginakop(['Boekingen'], 'Dansschool Fresh <span class="lijnkop">op jouw event</span>', e(ev['r'][0]),
                       knoppen='<a class="knop" href="contact.html">Boeking aanvragen <span class="pijl">→</span></a>', beeld='showteams', woord='Showtime') + '''
<section class="vlak"><div class="binnen twee is-boven">
  <div class="blok toon"><span class="label">Boekingen</span><h2 class="kop kop-m">Waarvoor kun je ons boeken?</h2><div class="tekst"><p>%s</p></div></div>
  <div class="toon v1">%s</div>
</div></section>
<section class="vlak donker korrel"><div class="binnen">
  <div class="sectiekop"><div><span class="label">Impressie</span><h2 class="kop kop-m">Een impressie van onze optredens</h2></div></div>
  <div class="mozaiek">
    <figure class="a toon"><img src="img/event-1.webp" alt="" loading="lazy"></figure><figure class="b toon v1"><img src="img/event-3.webp" alt="" loading="lazy"></figure>
    <figure class="c toon v1"><img src="img/event-2.webp" alt="" loading="lazy"></figure><figure class="d toon"><img src="img/event-5.webp" alt="" loading="lazy"></figure>
    <figure class="e toon v1"><img src="img/event-6.webp" alt="" loading="lazy"></figure><figure class="f toon"><img src="img/event-4.webp" alt="" loading="lazy"></figure>
  </div>
</div></section>
<section class="vlak papier"><div class="binnen twee">
  <div class="blok toon"><span class="label is-zwart">Sophie Mattens</span><h2 class="kop kop-m">Choreografie op maat</h2><div class="tekst"><p>%s</p></div>
    <div class="knoppen"><a class="knop" href="mailto:sophie@dansschoolfresh.com">Neem contact op met Sophie <span class="pijl">→</span></a></div></div>
  <div class="toon v1">%s</div>
</div></section>
%s''' % (e(waar['r'][0]), lijst(waar['r'][1:]), e(chor['r'][0]), SOPHIE,
         slot('Boek <span class="lijnkop">Dansschool Fresh</span>', e(boek['r'][0]),
              '<a class="knop" href="mailto:sophie@dansschoolfresh.com">Meer info of direct boeken? <span class="pijl">→</span></a>'))
    pagina('events.html', 'Boekingen', inhoud, 'events.html', 'Boek de dansers van Dansschool Fresh voor jouw event.',
           zoek=('Boekingen en optredens', 'boeken boeking optreden event festival bedrijfsfeest bruiloft showteam choreografie'))


# ================================================================== LEDEN + FORMULIEREN
MAANDEN = ['', 'januari', 'februari', 'maart', 'april', 'mei', 'juni', 'juli', 'augustus', 'september', 'oktober', 'november', 'december']


def datum(s):
    j, m, d = s.split('-')
    return '%d %s %s' % (int(d), MAANDEN[int(m)], j)


def bouw_leden():
    vak = ''
    for v in ROOSTER['vakanties']:
        if v['tot'] < '2026-12-10': continue
        wanneer = datum(v['van']) if v['van'] == v['tot'] else '%s t/m %s' % (datum(v['van']), datum(v['tot']))
        vak += '<li><div class="rij"><time>%s</time><b style="font-size:clamp(20px,2.2vw,28px)">%s</b><i></i></div></li>' % (e(wanneer), e(v['reden']))
    inhoud = paginakop(['Ik ben al lid'], 'Alles voor <span class="lijnkop">leden</span>', 'Les erbij of omruilen, vakanties, opzeggen en de afspraken: hier staat alles bij elkaar.', woord='Leden') + '''
<section class="vlak is-krap papier"><div class="binnen">
  <div class="routes">
    <a class="route is-blauw" href="wijzigen.html"><b>Les erbij of omruilen</b><span>Geef een wijziging in je lessen door, wij regelen de rest.</span><i>→</i></a>
    <a class="route" href="rooster.html"><b>Lesrooster</b><span>Actuele tijden, afgelaste lessen en vakanties.</span><i>→</i></a>
    <a class="route" href="faq.html"><b>Veelgestelde vragen</b><span>Betaling, groepsapps, kleding en studioregels.</span><i>→</i></a>
    <a class="route" href="uitschrijven.html"><b>Uitschrijven</b><span>Lidmaatschap opzeggen. Let op de opzegtermijn van één maand.</span><i>→</i></a>
  </div>
</div></section>
<section class="vlak donker korrel" id="vakanties"><div class="binnen">
  <div class="sectiekop"><div><span class="label">Geen les</span><h2 class="kop kop-m">Vakanties en sluitingsdagen</h2></div><p>Rechtstreeks uit het lesrooster, dus altijd gelijk aan wat de docenten zien.</p></div>
  <ul class="showlijst">%s</ul>
</div></section>
<section class="vlak"><div class="binnen twee is-boven">
  <div class="blok"><span class="label">Hulp nodig?</span><h2 class="kop kop-m">Je kunt altijd bij ons terecht</h2><p>Voor vragen over je inschrijving, lessen of betaling.</p>
    <div class="knoppen"><a class="pijllink" href="voorwaarden.html">Algemene voorwaarden →</a></div></div>
  <div style="display:grid;gap:18px">%s%s</div>
</div></section>''' % (vak, HILDE, SOPHIE)
    pagina('leden.html', 'Ik ben al lid', inhoud, '', 'Alles voor leden van Dansschool Fresh: les wijzigen, vakanties, uitschrijven.',
           zoek=('Ik ben al lid', 'lid leden vakantie vakanties gesloten sluitingsdagen les wijzigen omruilen extra les groepsapp'))

    lessen_opt = sorted(set('%s · %s %s (%s)' % (l['label'], l['dag'], l['tijd'], l['locatie']) for l in ROOSTER['lessen'] if l['stijl'].lower() not in NIET_OPENBAAR))
    ins = lees('inschrijven')
    welkom = vind(ins, 'Inschrijven dansschool')
    memb = [r for r in welkom['r'] if '€' in r and 'p/m' in r]
    inhoud = paginakop([('Tarieven', 'tarieven.html'), 'Inschrijven'], 'Join the <span class="lijnkop">Fresh Family</span>', e(welkom['r'][0]), woord='Welkom') + '''
<section class="vlak is-krap papier"><div class="binnen twee is-boven breedsmal">
  <div class="kaart is-schaduw">%s</div>
  <aside style="display:grid;gap:18px"><div class="kaart is-zwart"><h3 class="kop kop-s">Eerst proberen?</h3><p>Nieuwe leerlingen hebben recht op één gratis proefles.</p><div class="knoppen" style="margin-top:16px"><a class="knop is-klein" href="proefles.html">Plan een proefles <span class="pijl">→</span></a></div></div>%s
    <p class="klein">De lessen worden (deels) vergoed via Stichting Leergeld / Jeugdfonds Sport & Cultuur? Geef dit aan op het formulier.</p></aside>
</div></section>''' % (formulier([('h', 'Gegevens leerling'), ('Voornaam *', 'text'), ('Achternaam *', 'text'), ('Geboortedatum *', 'date'), ('Telefoonnummer *', 'tel'),
                                 ('E-mailadres *', 'email'), ('Adres (straat + huisnummer) *', 'text'), ('Postcode *', 'text'),
                                 ('h', 'Lessen'), ('Locatie *', 'select', ['Weert', 'Stramproy']), ('Kies je les(sen) *', 'select', lessen_opt),
                                 ('Lidmaatschap *', 'select', memb, True),
                                 ('De lessen worden (deels) vergoed via Stichting Leergeld / Jeugdfonds Sport &amp; Cultuur', 'vink'),
                                 ('Opmerking (niet verplicht)', 'tekstvak', '', True),
                                 ('h', 'Machtiging automatische incasso'), ('Naam rekeninghouder *', 'text'), ('IBAN-rekeningnummer *', 'text'),
                                 ('BIC', 'text', 'Alleen invullen bij een buitenlandse (niet-Nederlandse) rekening.'), ('Plaats *', 'text'),
                                 ('Ik ga akkoord met de <a class="tekstlink" href="voorwaarden.html">algemene voorwaarden</a> van Dansschool Fresh en geef toestemming om eenmalig 10 euro inschrijfkosten en de maandelijkse contributie te incasseren.', 'vink')],
                                'Inschrijven'), HILDE)
    pagina('inschrijven.html', 'Inschrijven', inhoud, 'tarieven.html', 'Schrijf je in bij Dansschool Fresh.',
           zoek=('Inschrijven', 'inschrijven aanmelden lid worden inschrijfformulier incasso'))

    m = lees('mutatie')
    inhoud = paginakop([('Ik ben al lid', 'leden.html'), 'Les wijzigen'], 'Les erbij of <span class="lijnkop">omruilen</span>',
                       'Ben je al lid bij Fresh en wil je een les erbij of je huidige les omruilen? Vul hieronder je gegevens in, dan regelen wij de rest.', woord='Wijzigen') + '''
<section class="vlak is-krap papier"><div class="binnen twee is-boven breedsmal">
  <div class="kaart is-schaduw">%s</div>
  <aside style="display:grid;gap:18px"><p class="oogje">Vragen of hulp nodig?</p><p>Twijfel je over welke les bij je past? Neem gerust contact op, we helpen je graag verder.</p>%s%s</aside>
</div></section>''' % (formulier([('Voornaam leerling *', 'text'), ('Achternaam leerling *', 'text'),
                                 ('Geboortedatum *', 'date', 'We gebruiken je geboortedatum om je huidige inschrijving terug te vinden.'),
                                 ('Locatie *', 'select', ['Weert', 'Stramproy']), ('Les(sen) *', 'select', lessen_opt, True),
                                 ('Wat wil je? *', 'select', ['Deze les komt erbij', 'Deze les vervangt mijn huidige les'], True),
                                 ('Opmerking (optioneel)', 'tekstvak', '', True)], 'Wijziging doorgeven'), HILDE, SOPHIE)
    pagina('wijzigen.html', 'Les wijzigen', inhoud, '', 'Geef een extra les of een wissel door.',
           zoek=('Les erbij of omruilen', 'wijzigen wijziging mutatie les erbij extra les omruilen wisselen andere les'))

    u = lees('uitschrijven')
    tekst = vind(u, 'Uitschrijven dansschool')['r'][:3]
    termijn = [r for r in u[-1]['r'] if r.startswith('Bij het beëindigen')] or [r for s in u for r in s['r'] if r.startswith('Bij het beëindigen')]
    redenen = ['Geen tijd meer', 'Te druk met school/werk', 'Blessure of gezondheid', 'Financiële reden', 'Verhuizing', 'Andere hobby/sport', 'Niet tevreden', 'Anders']
    inhoud = paginakop([('Ik ben al lid', 'leden.html'), 'Uitschrijven'], 'Uitschrijven', e(tekst[0]), woord='Tot ziens') + '''
<section class="vlak is-krap papier"><div class="binnen twee is-boven breedsmal">
  <div><div class="tekst" style="margin-bottom:26px">%s</div><div class="kaart is-schaduw">%s</div></div>
  <aside style="display:grid;gap:18px"><div class="kaart is-zwart"><h3 class="kop kop-s">Opzegtermijn</h3><p>%s</p></div>%s%s</aside>
</div></section>''' % (alineas(tekst[1:]), formulier([('Voornaam leerling *', 'text'), ('Achternaam leerling *', 'text'), ('E-mailadres *', 'email'), ('Telefoonnummer', 'tel'),
                                                      ('Reden van uitschrijven', 'select', redenen, True), ('Toelichting (niet verplicht)', 'tekstvak', '', True)], 'Uitschrijven aanvragen'),
                       e(termijn[0]) if termijn else '', HILDE, SOPHIE)
    pagina('uitschrijven.html', 'Uitschrijven', inhoud, 'tarieven.html', 'Lidmaatschap bij Dansschool Fresh opzeggen.',
           zoek=('Uitschrijven', 'uitschrijven opzeggen stoppen lidmaatschap beëindigen opzegtermijn afmelden'))


# ================================================================== CONTACT, FAQ, VOORWAARDEN
def bouw_contact():
    f = lees('faq')
    groepen = [x for x in f if x['n'] == 2 and x['r']]
    nav, blokken, tel = '', '', 0
    for g in groepen:
        paren = vraagparen(g['r'])
        anker = re.sub(r'[^a-z]', '', g['t'].lower())[:12]
        nav += '<a class="chip" href="#%s">%s</a>' % (anker, e(g['t']))
        uit = ''
        for v, a in paren:
            uit += '<details id="vraag-%d"><summary>%s</summary><div class="antwoord tekst">%s</div></details>' % (tel, e(v), alineas(a))
            ZOEK.append({'s': 'Vraag', 't': v, 'u': 'faq.html#vraag-%d' % tel, 'k': g['t'], 'o': (a[0][:140] + '…') if len(a[0]) > 140 else a[0]})
            tel += 1
        blokken += '<div id="%s" style="margin-bottom:60px"><h2 class="kop kop-m" style="margin-bottom:14px">%s</h2><div class="vragen">%s</div></div>' % (anker, e(g['t']), uit)
    inhoud = paginakop([('Contact', 'contact.html'), 'Veelgestelde vragen'], 'Veelgestelde <span class="lijnkop">vragen</span>',
                       'Heb je een vraag? We hebben hier de veelgestelde vragen handig voor je op een rijtje gezet!',
                       knoppen='<button class="knop" data-open="zoek">Zoek in de vragen <span class="pijl">→</span></button>', woord='FAQ') + '''
<section class="vlak is-krap"><div class="binnen"><div class="keuze-rij" style="margin:0 0 50px">%s</div><div class="smal">%s</div></div></section>
%s''' % (nav, blokken, slot('Staat je vraag <span class="lijnkop">er niet bij?</span>', 'Neem gerust contact met ons op, we helpen je graag verder.',
                            '<a class="knop" href="contact.html">Contact opnemen <span class="pijl">→</span></a>'))
    pagina('faq.html', 'Veelgestelde vragen', inhoud, '', 'Veelgestelde vragen over lessen, lidmaatschap, betaling en shows.',
           zoek=('Veelgestelde vragen', 'faq vraag vragen antwoord hulp'))

    inhoud = paginakop(['Contact'], 'Neem gerust <span class="lijnkop">contact</span> met ons op',
                       'Heb je vragen of opmerkingen? Vul hieronder je gegevens in en we nemen zo spoedig mogelijk contact met je op.', woord='Contact') + '''
<section class="vlak is-krap papier"><div class="binnen twee is-boven breedsmal">
  <div class="kaart is-schaduw">%s</div>
  <aside style="display:grid;gap:18px">%s%s
    <div class="kaart"><div class="adres"><b>Hoofdlocatie</b><p>Houtstraat 17<br>6001 SJ Weert</p></div><p class="klein" style="margin-top:8px">Gratis parkeren voor de deur en onder de Boshoverbrug.</p>
      <div class="knoppen" style="margin-top:14px"><a class="pijllink" href="https://maps.app.goo.gl/7xudetYYdGsBzwEo9" rel="noopener">Route →</a></div></div>
    <div class="kaart is-zwart"><h3 class="kop kop-s">FAQ</h3><p>We hebben onze veelgestelde vragen handig voor je op een rijtje gezet. Neem eens een kijkje, misschien staat jouw antwoord er al tussen!</p>
      <div class="knoppen" style="margin-top:16px"><a class="knop is-klein" href="faq.html">FAQ bekijken <span class="pijl">→</span></a></div></div></aside>
</div></section>''' % (formulier([('Voornaam', 'text'), ('Achternaam', 'text'), ('Telefoonnummer', 'tel'), ('Email', 'email'), ('Vraag of opmerking', 'tekstvak', '', True)], 'Versturen'), HILDE, SOPHIE)
    pagina('contact.html', 'Contact', inhoud, '', 'Neem contact op met Dansschool Fresh.',
           zoek=('Contact', 'contact bellen mailen telefoon e-mail adres route parkeren hilde sophie'))

    v = lees('algemene-voorwaarden')
    art = ''
    for s in v:
        if re.match(r'Artikel', s['t']):
            art += '<h2>%s</h2>%s' % (e(s['t']), alineas(s['r']))
    inhoud = paginakop(['Algemene voorwaarden'], 'Algemene <span class="lijnkop">voorwaarden</span>', woord='Afspraken') + \
        '<section class="vlak is-krap"><div class="binnen"><div class="smal artikelen">%s</div></div></section>' % art
    pagina('voorwaarden.html', 'Algemene voorwaarden', inhoud, '', 'De algemene voorwaarden van Dansschool Fresh.',
           zoek=('Algemene voorwaarden', 'voorwaarden regels huisregels aansprakelijkheid contributie'))


# ================================================================== VOORSTEL
def bouw_voorstel():
    oud = [('Home', []), ('Over ons', ['Docenten', 'Vacatures', 'Nieuws', 'Algemene voorwaarden']),
           ('Lesaanbod', ['Afrodance', 'Breakdance', 'Commercial', 'Hiphop', 'Kidsdance', 'Minimoves', 'Modern', 'Ouderengym', 'Streetdance']),
           ('Lesrooster', []), ('Shows', []), ('Workshops', ['Kinderfeestjes', 'Schoolworkshops', 'Huwelijksdans', 'Vrijgezellenfeest']),
           ('Boekingen', []), ('Lidmaatschap', ['Tarieven', 'Proefles', 'Inschrijven', 'Uitschrijven']), ('Contact', ['FAQ'])]
    nieuw = [('Over Fresh', ['verhaal', 'team', 'locaties', 'nieuws', 'vacatures']), ('Lesaanbod', ['9 stijlen', 'keuzehulp op leeftijd']),
             ('Rooster', ['met gratis proefles']), ('Lidmaatschap', ['tarieven', 'inschrijven', 'uitschrijven']), ('Shows', ['agenda', 'kerstshow']),
             ('Workshops', ['kinderfeestjes', 'scholen', 'bruiloft']), ('Boekingen', ['Fresh op jouw event']),
             ('Vaste knop: Gratis proefles', []), ('Zoeken', ['pagina’s en alle veelgestelde vragen']),
             ('Onderaan: Ik ben al lid', ['les wijzigen', 'vakanties', 'uitschrijven', 'FAQ', 'voorwaarden']), ('Onderaan: Contact', [])]

    def boom(rij):
        return '<ul class="boom">%s</ul>' % ''.join('<li><b>%s</b>%s</li>' % (e(a), '<ul>%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in b) if b else '') for a, b in rij)
    punten = [
        ('Je kunt niet vinden wat je zoekt', 'Het menu heeft 31 items in 9 groepen. Proefles en rooster zijn dezelfde pagina onder twee namen, tarieven zitten onder “Lidmaatschap”, en wie al lid is moet zoeken naar wijzigen of opzeggen.',
         'Zeven hoofdkeuzes, met Tarieven, Inschrijven en Uitschrijven samen onder Lidmaatschap. Eén vaste knop “Gratis proefles” en een zoekfunctie die ook alle veelgestelde vragen doorzoekt.'),
        ('De docenten staan verstopt', 'Het team staat onderaan de pagina Over ons, na het verhaal van de school.',
         'De docenten staan in twee rijen op de homepage, direct onder het verhaal op Over Fresh (het eerste menu-item) en op elke stijlpagina zie je wie die les geeft. De look met spuitschaduw en popup is ongewijzigd.'),
        ('Standaard banners en vakken', 'Elke pagina begint met een brede foto met een titel erop, daaronder gelijke vakken.',
         'Geen fotobanners meer. Een pagina opent met een grote titel op zwart en één gekantelde foto in een kader. Vlakken wisselen af tussen zwart, papier en wit, met een tape-strook als overgang.'),
        ('Op mobiel toont het niet mooi', 'Lange pagina’s met alles onder elkaar; het menu is een lange uitklaplijst.',
         'Eerst ontworpen voor de telefoon: vaste balk onderaan met Lessen, Rooster, Proefles, Tarieven en Menu, stijlen en docenten om doorheen te vegen, en een menu op volledig scherm met grote letters.'),
        ('Indeling van de pagina’s', 'Stijlpagina’s vertellen niet wanneer de les is of wie hem geeft; daarvoor moet je naar het rooster en terug.',
         'Elke stijlpagina toont de lesmomenten uit het rooster, de docenten, kenmerken en kledingadvies bij elkaar. Tarieven heeft een rekenhulp op aantal uren. De pagina Lessen filtert op leeftijd.'),
    ]
    paginas = [('index.html', 'Home', 'Opening, wegwijzer, lesaanbod, team'), ('lessen.html', 'Lessen', 'Overzicht met keuzehulp op leeftijd'),
               ('les-hiphop.html', 'Stijlpagina', 'Voorbeeld: Hiphop (alle 9 zijn gebouwd)'), ('rooster.html', 'Rooster', 'De bestaande widget, ongewijzigd'), ('proefles.html', 'Proefles', 'Zelfde widget, met de titel Proefles'),
               ('tarieven.html', 'Tarieven', 'Met rekenhulp en uitleg'), ('over.html#team', 'Team', 'Docenten, op de pagina Over Fresh'),
               ('shows.html', 'Shows', 'Agenda en terugblik'), ('kerstshow.html', 'Kerstshow 2026', 'Praktische showpagina'),
               ('workshops.html', 'Workshops', 'Kinderfeestjes, scholen, bruiloft'), ('events.html', 'Boekingen', 'Fresh boeken voor een event'),
               ('over.html', 'Over Fresh', 'Verhaal, team, locaties, vacatures'), ('nieuws.html', 'Nieuws', ''),
               ('leden.html', 'Ik ben al lid', 'Wijzigen, vakanties, opzeggen'), ('inschrijven.html', 'Inschrijven', 'Formulier (demo)'),
               ('wijzigen.html', 'Les wijzigen', 'Formulier (demo)'), ('uitschrijven.html', 'Uitschrijven', 'Formulier (demo)'),
               ('contact.html', 'Contact', ''), ('faq.html', 'Veelgestelde vragen', 'Doorzoekbaar'), ('voorwaarden.html', 'Algemene voorwaarden', '')]
    inhoud = paginakop(['Ontwerpvoorstel'], 'Voorstel nieuwe <span class="lijnkop">website</span>',
                       'Dit is een lokaal ontwerpvoorstel om te bespreken. Er is niets aan dansschoolfresh.com gewijzigd en dit voorstel staat nergens online.', woord='Voorstel') + '''
<section class="vlak is-krap"><div class="binnen">
  <div class="sectiekop"><div><span class="label">Wat lossen we op</span><h2 class="kop kop-m">Van probleem naar voorstel</h2></div></div>
  %s
</div></section>
<section class="vlak papier"><div class="binnen">
  <div class="sectiekop"><div><span class="label is-zwart">Menu</span><h2 class="kop kop-m">Van 31 menu-items naar 7</h2></div><p>Alle bestaande pagina’s en teksten blijven bestaan; ze staan alleen op een logischer plek.</p></div>
  <div class="vergelijk"><div class="kaart"><h3 class="kop kop-s">Nu</h3>%s</div><div class="kaart is-schaduw"><h3 class="kop kop-s">Voorstel</h3>%s</div></div>
</div></section>
<section class="vlak"><div class="binnen">
  <div class="sectiekop"><div><span class="label">Bekijken</span><h2 class="kop kop-m">Alle pagina’s in dit voorstel</h2></div></div>
  <div class="paginalijst">%s</div>
</div></section>
<section class="vlak papier"><div class="binnen twee is-boven">
  <div class="blok"><span class="label is-zwart">Blijft gelijk</span><h2 class="kop kop-m">Wat niet verandert</h2>%s</div>
  <div class="blok"><span class="label is-zwart">Te bespreken</span><h2 class="kop kop-m">Open punten</h2>%s</div>
</div></section>''' % (
        ''.join('<div class="punt"><div><h3>%s</h3><p class="was">%s</p></div><div class="wordt"><b>Voorstel</b><p>%s</p></div></div>' % (e(a), e(b), e(c)) for a, b, c in punten),
        boom(oud), boom(nieuw),
        ''.join('<a href="%s"><b>%s</b><span>%s</span></a>' % (u, e(t), e(o)) for u, t, o in paginas),
        lijst(['Logo, Fresh-blauw, zwart en wit', 'De look van de docenten (spuitschaduw, label, popup)', 'Het lesrooster met BuzzFlow-koppeling en proeflesformulier',
               'De teksten en informatie van de huidige site', 'De formulieren voor inschrijven, wijzigen en uitschrijven (zelfde velden)']),
        lijst(['De foto bij Ouderengym is maar 300 pixels breed; een grotere foto is nodig.',
               'De terugblikken per show en de nieuwsberichten zijn nog niet omgezet.', 'Showteams, Bonte avond en RE FRESH: wel of niet tonen in het openbare rooster?',
               'Het logo is nu alleen klein beschikbaar; voor scherpe weergave is het origineel nodig.']))
    pagina('voorstel.html', 'Ontwerpvoorstel', inhoud, '', 'Toelichting bij het ontwerpvoorstel.', zoek=False)


# ================================================================== BOUWEN
if __name__ == '__main__':
    bouw_home(); bouw_lessen()
    for s in STIJLEN: bouw_stijl(s)
    VANAF[0] = ''; bouw_rooster(); bouw_tarieven(); bouw_shows(); bouw_showpaginas(); bouw_over(); bouw_boekons(); bouw_leden(); bouw_contact(); bouw_voorstel()
    open(os.path.join(UIT, 'js', 'zoekindex.js'), 'w', encoding='utf-8', newline='\n').write('window.FRESH_ZOEK=' + json.dumps(ZOEK, ensure_ascii=False) + ';\n')
    print(len([f for f in os.listdir(UIT) if f.endswith('.html')]), 'pagina\'s,', len(ZOEK), 'zoekitems')
