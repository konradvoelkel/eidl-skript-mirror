#!/usr/bin/env python3
"""Legt das mitgelieferte Site-Template dort ab, wo `myst build` es erwartet.

Hintergrund: MyST laedt das Site-Template bei jedem Lauf von
`https://github.com/myst-templates/book-theme/archive/refs/heads/main.zip`
nach — von einem *Branch*, nicht von einem Tag. Damit ist das Aussehen der Seite
eine unversionierte Abhaengigkeit an fremdem `main`, und jeder Netzausfall bricht
den Build (so am 2026-09-24/25 dreimal in Folge).

`site.template` kann in `myst.yml` **keinen** lokalen Pfad aufnehmen: Der Wert wird
als Template-*Name* gegen api.mystmd.org aufgeloest, und `file://`-URLs lehnt
node-fetch ab. Was funktioniert, ist das Verzeichnis vorzubelegen, in dem MyST das
Template zwischenspeichert — dann laedt es nichts nachher.

Genau das tut dieses Skript. Es ist idempotent und braucht kein Netz.

Es kennt **zwei Archivformen**: eine einzelne Wurzelebene (`dist-book/`, Theme 1.4.x) und
die Dateien unmittelbar im Archiv (Theme 2.x). Erkannt wird das an `template.yml`. Ebenso
kennt es **zwei Bündellayouts**: `build/index.js` mit `public/build/**/*.js` (1.4.x) und
`renderer/server/index.js` mit `renderer/client/**/*.js` (2.x). `server/server/index.js`
von 2.x bleibt unangetastet — das ist der Express-Teil für `myst start`, keines unserer
Muster kommt darin vor (gemessen am 2026-11-18: 0 Treffer), und `myst build --html`
benutzt ihn nicht.

Danach setzt es **deutsche Kastennamen** ein (seit 2026-11-02): Das Template schreibt in
den Kopf jedes `{prf:…}`-Kastens das `kind` mit großem Anfangsbuchstaben, also „Example 1“,
„Theorem 2“. Dieselbe Stelle steht zweimal im Template, im Bündel fürs Server-Rendering
(`build/index.js`) und in dem für den Browser (`public/build/_shared/…`); beide werden
gepatcht, sonst schreibt der Browser beim Hydrieren das Englische zurück. Gesucht wird nach
Struktur, nicht nach den minifizierten Namen; findet sich die Stelle nicht genau einmal je
Bündel, endet das Skript mit Fehler — dann hat sich das Template bewegt. Das PDF repariert
`devnotes/patch_myst_tex.py`.

Ebenso übersetzt es die **Bedienung** (seit 2026-11-02): Suche, Sprunglinks, Download-Menü,
Kopierknöpfe und die Beschriftungen für Screenreader. Jede Ersetzung ist ein genaues Muster
mit Kontext (`placeholder:"Search"`, nicht `"Search"` – dasselbe Wort ist im Suchdialog
auch ein interner Zustandsname), und jedes Muster muss im Server-Bündel genauso oft stehen
wie in den Browser-Bündeln, mindestens einmal. Eigennamen („Open Access“) und Wörter, die
im Deutschen gleich lauten („Navigation“, „Downloads“), bleiben.

Und es räumt zwei Stellen auf, an denen das Theme **Text in Markup versteckt oder Markup
in Text schreibt** (Audit vom 2026-11-29, §3 und §6.1): Die Kopfzeile eines Kastens ist im
Theme ein `<div>` mit `<span>`-Kindern, also kein Blockelement -- von 101 Kopfzeilen kamen
3 in der Textextraktion an, während die Körper mit 83,9 % durchkamen. Daraus wird ein
`<p>`, Klassen und `id` behalten (die `id` trägt die `aria-labelledby`-Beziehung).
Umgekehrt trägt der Überschriftenanker ein echtes „¶“ als Textknoten, 329 Stück über die
33 Seiten; das Zeichen wird geleert und kommt aus `_site/custom-style.css` als `::after`
zurück, am stabilen Haken `eidl-anker`. Kein `<h3>` für die Kopfzeilen: Das hätte die
Überschriftenhierarchie um 111 Einträge belastet.

Aufruf (vor `myst build`):

    python _site/vendor/install_template.py
"""

from __future__ import annotations

import re
import shutil
import sys
import zipfile
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent.parent
ARCHIV = WURZEL / "_site" / "vendor" / "book-theme.zip"
ZIEL = WURZEL / "_build" / "templates" / "site" / "myst" / "book-theme"

# Woran man erkennt, dass MyST das Template als vorhanden ansieht. Liegt eine
# dieser Dateien eine Ebene zu tief (im `book-theme-main/` des Archivs), laedt
# MyST trotzdem neu — deshalb wird der Wrapper beim Entpacken entfernt.
MARKER = "template.yml"

# Deutsche Namen der prf-Kästen; was hier fehlt, behält den englischen Namen.
KASTENNAMEN = {
    "proof": "Beweis", "theorem": "Satz", "lemma": "Lemma", "definition": "Definition",
    "example": "Beispiel", "remark": "Bemerkung", "corollary": "Folgerung",
    "proposition": "Proposition", "axiom": "Axiom", "conjecture": "Vermutung",
    "observation": "Beobachtung", "algorithm": "Algorithmus", "exercise": "Aufgabe",
}
# Das Leerzeichen zwischen Name und Nummer steht in 1.4.x in doppelten
# Anführungszeichen, in 2.x in Backticks; welches es ist, merkt sich Gruppe 3, damit die
# Ersetzung es wieder genauso schreibt.
KOPF = re.compile(r'kind:(\w+)\((\w)\),children:\[\1\(\2\),(["\'`]) \3,(\w)\]')
GEPATCHT = "/*eidl:kastennamen*/"

def tolerant(muster: str) -> str:
    """Läßt offen, welches Anführungszeichen gemeint ist.

    Der Bündler von Theme 2.x schreibt Zeichenketten in **Backticks**, der von 1.4.x in
    doppelten Anführungszeichen; Attributnamen bleiben in beiden doppelt gequotet
    (`"aria-label":` ` `Table of Contents` `). Jedes `"` im Muster darf deshalb auch
    `` ` `` oder `'` sein — gemessen am 2026-11-18: damit greifen in 2.1.1 alle 37
    Bedienungsmuster, und zwar gleich oft im Server- wie in den Browser-Bündeln.

    **Nicht auf die Prüftexte anwenden.** Die suchen den deutschen Text so, wie dieses
    Skript ihn geschrieben hat, und das ist immer mit doppelten Anführungszeichen.
    """
    return muster.replace('"', '["\'`]')


# (Muster, Ersatz, Prüftext): Prüftext steht nach dem Ersetzen im Bündel und zeigt einen
# früheren Lauf an. Die Muster sind reguläre Ausdrücke; Gruppen werden mitgenommen.
BEDIENUNG = [
    (r'"Skip to article frontmatter"', '"Zum Artikelkopf springen"', "Zum Artikelkopf springen"),
    (r'"Skip to article content"', '"Zum Inhalt springen"', "Zum Inhalt springen"),
    (r'"skip to content options"', '"Sprungmarken"', '"Sprungmarken"'),
    (r'"article frontmatter"', '"Artikelkopf"', '"Artikelkopf"'),
    (r'placeholder:"Search"', 'placeholder:"Suchen"', 'placeholder:"Suchen"'),
    (r'children:"Search"\}', 'children:"Suche"}', 'children:"Suche"}'),
    (r'"Search Website"', '"Website durchsuchen"', "Website durchsuchen"),
    (r'"Search articles and their contents using fuzzy-search and prefix-matching"',
     '"Durchsucht Titel und Text aller Kapitel; ungefähre Schreibweise und Wortanfänge genügen"',
     "Wortanfänge genügen"),
    (r'"No results found\."', '"Keine Treffer."', '"Keine Treffer."'),
    # Der Suchknopf trägt sein Wort in einem Span, der unter `sm` verborgen ist; mobil hatte er
    # deshalb keinen Namen (axe „Buttons must have discernible text“, Lighthouse Agentic 1/2).
    (r'(\{\.\.\.\w+,"aria-controls":\w+\["aria-expanded"\]\?\w+:void 0,)(className:\(0,[\w$]+\.default\)\("myst-search-bar")',
     r'\1"aria-label":"Suche",\2', '"aria-label":"Suche",className:'),
    (r'"sr-only",children:"Downloads"\}', '"sr-only",children:"Herunterladen"}', '"sr-only",children:"Herunterladen"}'),
    (r'title:"Download"\}', 'title:"Herunterladen"}', 'title:"Herunterladen"}'),
    (r'children:\["Download",(\w)\?` as \$\{\1\}`:""',
     r'children:["Herunterladen",\1?` (${\1})`:""', 'children:["Herunterladen",'),
    (r'children:\["Visit URL ",', 'children:["Öffnen: ",', 'children:["Öffnen: ",'),
    (r'"Open Menu"', '"Menü öffnen"', '"Menü öffnen"'),
    (r'"aria-label":"Table of Contents"', '"aria-label":"Inhaltsverzeichnis"', '"aria-label":"Inhaltsverzeichnis"'),
    # Neu in Theme 2.x: die Brotkrumen über dem Seitentitel. Sie bleiben sichtbar --
    # abschalten ließe sich das mit `hide_breadcrumbs: true` in der Template-Option --,
    # und ihr Name wird deutsch. „Pfad" statt einer Übersetzung von „breadcrumb": Der
    # Screenreader sagt dann „Pfad, Navigation", und das beschreibt, was dasteht.
    (r'"aria-label":"Breadcrumb"', '"aria-label":"Pfad"', '"aria-label":"Pfad"'),
    (r'"Open Folder"', '"Ordner öffnen"', '"Ordner öffnen"'),
    (r'"Toggle theme between light and dark mode"', '"Zwischen hellem und dunklem Design wechseln"',
     "Zwischen hellem und dunklem Design wechseln"),
    (r'"Launch in external computing interface"', '"In externer Rechenumgebung starten"',
     "In externer Rechenumgebung starten"),
    (r'"Copied!!":"Copy to Clipboard"', '"Kopiert":"In die Zwischenablage kopieren"',
     '"Kopiert":"In die Zwischenablage kopieren"'),
    (r'"Copy code to clipboard"', '"Code in die Zwischenablage kopieren"', "Code in die Zwischenablage kopieren"),
    (r'defaultMessage:"Copy Link",copiedMessage:"Link Copied"',
     'defaultMessage:"Link kopieren",copiedMessage:"Link kopiert"', 'copiedMessage:"Link kopiert"'),
    (r'"Author Details"', '"Zur Person"', '"Zur Person"'),
    (r'"Document Outline"', '"Gliederung"', '"Gliederung"'),
    (r'"Open Contents"', '"Inhaltsverzeichnis öffnen"', '"Inhaltsverzeichnis öffnen"'),
    (r'preamble:"Content License: "', 'preamble:"Lizenz: "', 'preamble:"Lizenz: "'),
    (r'"table content"', '"Tabelleninhalt"', '"Tabelleninhalt"'),
    # Der Kopf ueber der Seiten-Outline. **Nicht "Inhalt"**: Das ist die Gliederung
    # *dieser Seite*, nicht das Inhaltsverzeichnis des Buchs -- und mobil steht sie
    # genau dort, wo das Inhaltsverzeichnis waere (die Seitenleiste ist unter `lg`
    # ausgeblendet). Wer dort "INHALT" liest, haelt die Abschnittsliste eines Kapitels
    # fuer das Buch. Befund im SEO-Audit vom 2026-11-15, §4.
    (r'="Contents",top:', '="Auf dieser Seite",top:', '="Auf dieser Seite",top:'),
    (r'"Previous: ":"Next: "', '"Zurück: ":"Weiter: "', '"Zurück: ":"Weiter: "'),
    (r'`Link to this \$\{(\w)\}`', '`Link zu dieser Stelle`', "`Link zu dieser Stelle`"),
    (r'"aria-label":"Close"', '"aria-label":"Schließen"', '"aria-label":"Schließen"'),
    (r'"aria-label":"code block content"', '"aria-label":"Codeblock"', '"aria-label":"Codeblock"'),
    # Erläuterungen an den Lizenz-Symbolen; der Lizenzname selbst bleibt der offizielle.
    (r'title:"Credit must be given to the creator"', 'title:"Namensnennung erforderlich"',
     'title:"Namensnennung erforderlich"'),
    (r'title:"Adaptations must be shared under the same terms"',
     'title:"Bearbeitungen nur unter denselben Bedingungen weitergeben"', "unter denselben Bedingungen weitergeben"),
    (r'title:"Only noncommercial uses of the work are permitted"', 'title:"Nur nicht kommerzielle Nutzung erlaubt"',
     'title:"Nur nicht kommerzielle Nutzung erlaubt"'),
    (r'title:"No derivatives or adaptations of the work are permitted"', 'title:"Keine Bearbeitungen erlaubt"',
     'title:"Keine Bearbeitungen erlaubt"'),
    (r'title:"CC0: Work is in the worldwide public domain"', 'title:"CC0: gemeinfrei"', 'title:"CC0: gemeinfrei"'),
]


# Dasselbe Verfahren, aber keine Übersetzung: ein Eingriff in die Struktur.
#
# Das Theme rendert jeden Kasten als `<aside>` (und als `<details>`, wenn er aufklappbar
# ist). `<aside>` heißt „am Rande verwandt", und gängige Boilerplate-Entferner werfen es
# weg — gemessen am 2026-11-17 mit trafilatura: **94 von 97 Kästen** fielen aus der
# Extraktion, 13.989 von 93.610 Wörtern des Buchs, darunter sämtliche Definitionen und
# Sätze der beiden Hintergrundkapitel (SEO-Audit 2026-11-17, §2). In diesen Kästen stehen
# Definitionen, Beweise und die Literatur, nicht Randbemerkungen.
#
# Ersetzt wird deshalb `aside` durch `div`, und zwar **nur** im else-Zweig der drei
# Ternäre, die im if-Zweig `details` rendern (Admonition und die zwei prf-Fassungen). Das
# Muster hängt an `"details"` und nicht an `"aside"` allein; die Bündel enthalten das Wort
# `aside` dutzendfach in Tag-Listen fremder Bibliotheken, und die bleiben unberührt.
#
# `div` und nicht `section`: Ein `section` ohne zugänglichen Namen ist ohnehin kein
# Landmark, behauptet aber Struktur, die der Kasten nicht hat. Das Aussehen hängt an den
# Klassen und ändert sich nicht.
#
# **Seit dem 2026-11-18 trägt die Admonition dazu `role="note"`** (SEO-Audit vom
# 2026-11-18, §3). Der Preis des Umbaus war nämlich, dass die Kästen im
# Barrierefreiheitsbaum als `generic ''` erscheinen: Der Text kommt an, aber Art, Anfang,
# Ende und Titelbezug sind nicht mehr erkennbar. `<aside>` trug die implizite Rolle
# `complementary` — eine **Landmarke**, und 97 Landmarken in einem Buch sind für einen
# Screenreader ebenfalls schlecht. `role="note"` ist die Rolle eines Merkkastens und keine
# Landmarke; der Umbau geht damit nicht von „falsch, aber vorhanden" auf „nicht vorhanden",
# sondern auf richtig.
#
# **Die prf-Kästen bekommen `role="group"`** (seit 2026-11-27), und zwar nicht `role="note"`:
# Das heißt in ARIA „a section whose content is parenthetic or ancillary to the main
# content". Eine Definition oder ein Satz in einem Lehrbuch ist der Hauptinhalt und nicht
# beiläufig; die Rolle wäre dort falsch, und zwar für 48 Kästen. `group` ist die Rolle für
# „diese Elemente gehören zusammen" und braucht einen Namen — den liefert die Kopfzeile über
# `aria-labelledby`.
#
# Das war der Grund, warum es bis hierher offen blieb: Die Kopfzeile hat keine `id`, und die
# `identifier` des Kastens ist bei **allen 48** leer (nachgezählt am 2026-11-27 an der
# ausgelieferten Seite: null `myst-proof`-Kästen mit `id`). Der Name muss also aus etwas
# gebaut werden, das da ist. Da sind `kind` und `enumerator` — „Definition 1", „Satz 2" —,
# und `prf-<kind>-<enumerator>-titel` ist je Seite eindeutig: 48 Köpfe im ganzen Buch, jeder
# mit Nummer, kein Kopf zweimal auf derselben Seite.
#
# Dafür sind zwei Eingriffe nötig, weil die beiden Stellen verschiedene Variablen sehen. Der
# **Container** (`A`) kennt nur `id`, `className` und `children`; er reicht deshalb jetzt
# unbekannte Props an das `div` durch (`...EIDLX`). Die **Renderstelle** (`B`) kennt `kind`
# und `enumerator` und setzt damit `role`, `aria-labelledby` und die `id` der Kopfzeile. So
# bekommt die Rolle nur, wer sie bekommen soll: `A` greift auch für den Exercise-Kasten
# (dieselbe Komponente, zweite Kopie im Bündel), aber ohne Props von der Renderstelle ändert
# sich dort nichts.
#
# Unterschieden werden die Kästen an der Form ihres Props-Objekts, und das ist in beiden
# Bündeln gleich: die Admonition hat `{className:…}`, prf und Exercise haben `{id:…}`.
# Gezählt: 1 und 2, im Server- wie in den Browser-Bündeln; die Renderstelle der prf-Kästen
# gibt es genau einmal.
STRUKTUR = [
    (r'\?\(0,([\w$]+)\.jsx\)\("details",\{([^{}]*)\}\):\(0,([\w$]+)\.jsx\)\("aside",\{className:',
     r'?(0,\1.jsx)("details",{\2}):(0,\3.jsx)("div"/*eidl:kasten-div-note*/,{role:"note",className:',
     "/*eidl:kasten-div-note*/"),
    # A: der Kasten-Container reicht unbekannte Props an das div durch (prf und Exercise)
    (r'\(\{id:([\w$]+),dropdown:([\w$]+),className:([\w$]+),children:([\w$]+)\}\)=>\2\?'
     r'\(0,([\w$]+)\.jsx\)\("details",\{id:\1,className:\3,children:\4\}\):'
     r'\(0,\5\.jsx\)\("aside",\{id:\1,className:\3,children:\4\}\)',
     r'({id:\1,dropdown:\2,className:\3,children:\4,...EIDLX})=>\2?'
     r'(0,\5.jsx)("details",{id:\1,className:\3,children:\4}):'
     r'(0,\5.jsx)("div"/*eidl:kasten-div-props*/,{id:\1,...EIDLX,className:\3,children:\4})',
     "/*eidl:kasten-div-props*/"),
    # B: die prf-Renderstelle vergibt Rolle, Beschriftung und die id der Kopfzeile
    (r'\(\{title:([\w$]+),kind:([\w$]+),colorScheme:([\w$]+)="proof",dropdown:([\w$]+),'
     r'children:([\w$]+),identifier:([\w$]+),enumerator:([\w$]+),className:([\w$]+)\}\)\{'
     r'([\s\S]{0,200}?)\{id:\6,dropdown:\4,className:(\(0,[\w$]+\.default\)\("myst-proof my-5)'
     r'([\s\S]{0,600}?)\("div",\{className:(\(0,[\w$]+\.default\)\("myst-proof-title)',
     r'({title:\1,kind:\2,colorScheme:\3="proof",dropdown:\4,'
     r'children:\5,identifier:\6,enumerator:\7,className:\8}){'
     r'\9{id:\6,role:"group","aria-labelledby":("prf-"+\2+"-"+\7+"-titel"),dropdown:\4,className:\10'
     r'\11("p"/*eidl:kasten-titel-p*/,{id:("prf-"+\2+"-"+\7+"-titel"),'
     r'/*eidl:kasten-titel-id*/className:\12',
     "/*eidl:kasten-titel-p*/"),
    # C: die Kopfzeile der Admonition wird ein Absatz, aus demselben Grund wie B
    (r'\(0,([\w$]+)\.jsx\)\("div",\{className:\(0,([\w$]+)\.default\)\(("?)'
     r'(myst-admonition-header-text)',
     r'(0,\1.jsx)("p"/*eidl:admonition-titel-p*/,{className:(0,\2.default)(\3\4',
     "/*eidl:admonition-titel-p*/"),
]

# Der Überschriftenanker trägt ein echtes „¶“ als Textknoten, und das landet in jeder
# Textextraktion: 329 Stück, eins je Überschrift (Audit vom 2026-11-29, §6.1). Das Zeichen
# gehört in CSS, nicht in den Text. Zwei Eingriffe: Die Vorgabe für `children` wird leer,
# und der Anker bekommt die Klasse `eidl-anker`, an der `_site/custom-style.css` das Zeichen
# als `::after` wieder anhängt. Die Klasse, weil der Anker sonst keinen stabilen Haken hat
# -- nur Tailwind-Hilfsklassen und ein `aria-label`, das die Eindeutschung selbst setzt.
ANKER = [
    (r'children:([\w$]+)="¶"',
     r'children:\1=""/*eidl:pilcrow-css*/',
     "/*eidl:pilcrow-css*/"),
    (r'\(0,([\w$]+)\.default\)\(("?)(no-underline text-inherit hover:text-inherit)',
     r'/*eidl:anker-klasse*/(0,\1.default)(\2eidl-anker \3',
     "/*eidl:anker-klasse*/"),
]


def server_buendel() -> Path:
    """Das Bündel fürs Server-Rendering, in beiden Layouts."""
    for rel in ("build/index.js", "renderer/server/index.js"):
        pfad = ZIEL / rel
        if pfad.is_file():
            return pfad
    sys.exit(f"FEHLER: kein Server-Bündel in {ZIEL.relative_to(WURZEL)} — Layout bewegt?")


def browser_buendel() -> list[Path]:
    """Die Bündel fürs Hydrieren im Browser, in beiden Layouts."""
    for rel in ("public/build", "renderer/client"):
        ordner = ZIEL / rel
        if ordner.is_dir():
            return sorted(ordner.rglob("*.js"))
    sys.exit(f"FEHLER: keine Browser-Bündel in {ZIEL.relative_to(WURZEL)} — Layout bewegt?")


def bedienung_eindeutschen(liste: list | None = None, was: str = "Bedienung") -> int:
    """Wendet eine Ersetzungsliste an, in Server- und Browser-Bündeln gleich oft.

    Mit der Vorgabe sind das die Bedientexte; `STRUKTUR` benutzt dieselbe Maschinerie für
    den Umbau der Kästen.
    """
    liste = BEDIENUNG if liste is None else liste
    server = server_buendel()
    browser = browser_buendel()
    texte = {p: p.read_text(encoding="utf-8", errors="surrogateescape") for p in [server, *browser]}
    fehler = 0
    for muster, ersatz, pruef in liste:
        rx = re.compile(tolerant(muster))
        n_server = len(rx.findall(texte[server]))
        n_browser = sum(len(rx.findall(texte[p])) for p in browser)
        if n_server == n_browser == 0:
            if pruef in texte[server] and any(pruef in texte[p] for p in browser):
                continue  # schon übersetzt
            print(f"FEHLER: {was}: {muster!r} nicht gefunden — Template bewegt, oder "
                  f"{ZIEL.relative_to(WURZEL)} stammt aus einer älteren Patch-Fassung "
                  f"(dann einmal löschen)?", file=sys.stderr)
            fehler += 1
        elif n_server != n_browser:
            print(f"FEHLER: {muster!r} {n_server}x im Server-, {n_browser}x in den Browser-Bündeln",
                  file=sys.stderr)
            fehler += 1
        else:
            for p in texte:
                texte[p] = rx.sub(ersatz, texte[p])
    if fehler:
        return 1
    for p, t in texte.items():
        if t != p.read_text(encoding="utf-8", errors="surrogateescape"):
            p.write_text(t, encoding="utf-8", errors="surrogateescape")
            print(f"{was} angepasst: {p.relative_to(WURZEL)}")
    return 0


def kastennamen_eindeutschen() -> int:
    """Ersetzt im Kopf der prf-Kästen `Gross(kind)` durch den deutschen Namen."""
    tabelle = "{" + ",".join(f'{k}:"{v}"' for k, v in KASTENNAMEN.items()) + "}"
    buendel = [server_buendel(), *browser_buendel()]
    gefunden = 0
    for pfad in buendel:
        text = pfad.read_text(encoding="utf-8", errors="surrogateescape")
        if GEPATCHT in text:
            gefunden += 1
            continue
        treffer = KOPF.findall(text)
        if not treffer:
            continue
        if len(treffer) != 1:
            print(f"FEHLER: {len(treffer)} Kastenköpfe in {pfad.name}, erwartet 1", file=sys.stderr)
            return 1
        gross, k, q, nr = treffer[0]
        alt = f'kind:{gross}({k}),children:[{gross}({k}),{q} {q},{nr}]'
        neu = (f'kind:{gross}({k}),children:'
               f'[{GEPATCHT}({tabelle}[{k}]||{gross}({k})),{q} {q},{nr}]')
        pfad.write_text(text.replace(alt, neu), encoding="utf-8", errors="surrogateescape")
        print(f"Kastennamen eingedeutscht: {pfad.relative_to(WURZEL)}")
        gefunden += 1
    if gefunden != 2:
        print(f"FEHLER: Kastenkopf in {gefunden} statt 2 Bündeln gefunden — Template bewegt?", file=sys.stderr)
        return 1
    return 0


def main() -> int:
    if not ARCHIV.is_file():
        print(f"FEHLER: {ARCHIV.relative_to(WURZEL)} fehlt", file=sys.stderr)
        return 1

    if (ZIEL / MARKER).is_file():
        print(f"Template liegt schon in {ZIEL.relative_to(WURZEL)}.")
        return (kastennamen_eindeutschen() or bedienung_eindeutschen()
                or bedienung_eindeutschen(STRUKTUR, "Kastenelement")
                or bedienung_eindeutschen(ANKER, "Überschriftenanker"))

    ZIEL.parent.mkdir(parents=True, exist_ok=True)
    if ZIEL.exists():
        shutil.rmtree(ZIEL)

    # In einen Nachbarordner entpacken und dann die eine Wrapper-Ebene
    # (`book-theme-main/`) zum Zielnamen machen.
    roh = ZIEL.parent / "_entpackt"
    if roh.exists():
        shutil.rmtree(roh)
    with zipfile.ZipFile(ARCHIV) as archiv:
        archiv.extractall(roh)

    # Zwei Formen: `template.yml` liegt im Archiv ganz oben (Theme 2.x) -- dann wird das
    # Entpackte selbst zum Ziel --, oder es liegt eine Ebene tiefer in genau einem
    # Wurzelverzeichnis (`dist-book/`, Theme 1.4.x) -- dann diese Ebene.
    if (roh / MARKER).is_file():
        roh.rename(ZIEL)
    else:
        inhalt = [p for p in roh.iterdir() if p.is_dir()]
        if len(inhalt) != 1:
            print(
                f"FEHLER: {MARKER} liegt nicht im Archiv und es gibt nicht genau ein "
                f"Wurzelverzeichnis darin, gefunden: {[p.name for p in inhalt]}",
                file=sys.stderr,
            )
            return 1
        inhalt[0].rename(ZIEL)
        shutil.rmtree(roh)

    if not (ZIEL / MARKER).is_file():
        print(f"FEHLER: {MARKER} fehlt nach dem Entpacken", file=sys.stderr)
        return 1

    print(f"Template entpackt nach {ZIEL.relative_to(WURZEL)}")
    return (kastennamen_eindeutschen() or bedienung_eindeutschen()
            or bedienung_eindeutschen(STRUKTUR, "Kastenelement")
            or bedienung_eindeutschen(ANKER, "Überschriftenanker"))


if __name__ == "__main__":
    raise SystemExit(main())
