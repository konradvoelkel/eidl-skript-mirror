# Erledigt — eidl-skript

Die Erledigt-Historie, am 2026-09-27 aus `TODO.md` herausgelöst. Dort stehen nur noch die
offenen Punkte; hier steht, was erledigt wurde und warum — das erklärt manche Entscheidung,
die sonst willkürlich aussieht.

Datierte Protokolle größerer Umbauten liegen daneben als `build-log-<datum>.md`.

## Nach Themen (aus den Abschnitten von `TODO.md`)

### Beamer-Folien

- **Deck 9 gekürzt (2026-11-04).** Die fünf Graphen-Rahmen sind nach
  `../slides/parkplatz-vl14-graphen.tex` ausgezogen, weil der Plan die Graphen seit demselben Tag in
  VL 14 führt; Deck und Datei heißen jetzt „VL 09 VAE und word2vec“, 15 statt 20 Seiten, 0 zu volle
  Rahmen. Die knapp 26 Minuten, die der Ablaufplan des Decks den Graphen gab, gehen an den VAE und an
  die Fragerunde — mit dem Hinweis auf die Notizseite, dass 2025 der KL-Term in der Sitzung falsch
  herum begründet wurde (Sigma explodiere statt Sigma gegen null). Dazu `DECK_STAND` in
  `folienlinks.py` um die Zeile für VL 9 leichter, und `--schreiben` hat die Folienzeilen nachgezogen:
  word2vec läuft jetzt bis Folie 15, das Graphen-Kapitel hat **keine** Folienzeile mehr, bis Deck 14
  umgeschnitten ist. Das Herausnehmen einer solchen Zeile kann `folienlinks.py` seitdem auch
  (`entfernen`), und `--check` meldet eine Zeile, die zu keiner Sitzung mehr gehört, als „ÜBRIG“ —
  vorher wäre sie still falsch geblieben.

- **Die Decks bauen im CI (2026-11-04).** Neuer Job `build-slides`, `pages` legt sie als
  /folien/vlNN.pdf ab. Drei Dinge waren dafuer noetig und haben je einen Versuch gekostet:
  das Image braucht `texlive-luatex` (die Decks sind LuaLaTeX, das Buch XeLaTeX),
  `texlive-pictures` fuer das TikZ des Themes und die Schrift als Debian-Paket; das Theme
  darf nicht ins Repository und kommt als Secure File; und die Secure File laesst sich
  **nicht** im kaniko-Job holen, weil dessen busybox-wget kein TLS kann -- dafuer gibt es
  jetzt den Job `fetch-theme` mit Python aus der Standardbibliothek. Die Schutzzeile in
  `build-slides` hat sich sofort bewaehrt: Beim ersten Lauf ohne Theme im Image stand eine
  Zeile im Log, die sagt was zu tun ist, statt fuenfzehn LaTeX-Fehlern.

  **Fuenf Anlaeufe, fuenf verschiedene Ursachen** — der Reihe nach, weil jede einzelne
  typisch ist:

  1. `wget` aus busybox (kaniko:debug) kann kein TLS gegen diesen Server. Deshalb der
     eigene Job `fetch-theme` mit Python.
  2. `snapshot.debian.org` antwortete mit 503 fuer **ein** Paket und riss den Image-Bau
     mit. Jetzt `Acquire::Retries=5`.
  3. Das Archiv lag im Kontext und kam trotzdem nicht ins Image: `.dockerignore` beginnt
     mit `*`, und die Ausnahme fehlte. Das fehlertolerante `COPY` schweigt dann — der
     Image-Bau war gruen, und erst `build-slides` merkte es.
  4. `fc-list: command not found` — `fontconfig` fehlte. luaotfload findet eine Schrift
     ueber den Familiennamen nur ueber diese Datenbank.
  5. `File 'sourcecodepro.sty' not found` — der Header laedt sie fuer die
     Schreibmaschinenschrift, sie kommt aus `texlive-fonts-extra`.

  Und eine Lehre ueber das Pruefen selbst: Die Schrift wird jetzt mit `pdffonts` **am
  gebauten Deck** geprueft, nicht mit `fc-list` im Container. Der Job sah dort eine leere
  Liste, obwohl der Image-Bau unmittelbar davor "Schrift da: 14 Schnitte" gemeldet hatte.
  Die richtige Frage ist ohnehin nicht, was fontconfig kennt, sondern was im PDF steht.

  Ergebnis (Pipeline 184943): 15 Decks im CI gebaut, Seitenzahlen wie lokal, **0 zu volle
  Rahmen in allen**, SourceSans3 eingebettet, und /folien/vl01.pdf bis vl15.pdf liefern
  200. `#page=` trifft: Seite 9 von vl04.pdf ist "Entropie und Logit".

- **Das HHU-Theme liegt als Secure File im Projekt (2026-11-04).** Es gehoert nicht ins
  Repository: kein Lizenzvermerk, kein Autor, und `fig/` enthaelt die HHU-Bildmarke — der
  GitHub-Spiegel ist oeffentlich. Hochgeladen wurde `hhubeamer.tar.gz` (797 KB, nur die vier
  Theme-Dateien und das Bildverzeichnis, ohne die Bauartefakte, die im Systemverzeichnis
  daneben liegen) unter Einstellungen → CI/CD → Secure files. `build-image` holt es mit dem
  Job-Token in den Kontext; bewusst ohne den Installer von gitlab.com, der ein
  unangeheftetes Skript als root ausfuehren wuerde.

- **Mark-I-Foto: Rechtefrage geklärt und das Bild ersetzt (2026-11-04).** Die Rechteangabe
  bei Cornell (`ss:550351`) lautet wörtlich „For information regarding copyright for this
  image, send inquiries to rarerepro@cornell.edu“ — keine Lizenz, keine Aussage; die
  Sammlung ist die der Universität, kein Bundeswerk. Damit war das Foto für ein öffentlich
  ausgeliefertes Deck nicht brauchbar. An seiner Stelle steht jetzt eine Aufnahme der U.S.
  Navy vom 24.06.1960 (Public Domain, National Museum of the U.S. Navy über Wikimedia
  Commons), die obendrein mehr zeigt: die Kamera mit dem Cornell-C vor dem Fotozellenraster.
  Folientext und Notiz sind nachgezogen, Nachweis in `../slides/README.md`.

### Inhalt (Skript)

- [x] **Drei Eingriffe aus §7 des vierten Audits**, 2026-11-30 (Entscheidung Konrad: „die
  Kastentitel als `<p>`, das Pilcrow per CSS, die drei inhaltlichen Eingriffe"). Alle drei
  hängen an GSC-Zahlen, und alle drei sind auch ohne die Zahlen richtig:

  **Kapitel 11, Übersichtstabelle.** `/aktivierungsfunktionen/` ist die Seite mit den
  meisten Impressionen und null Klicks (84, Position 15,2) — und im Haupttext kamen `tanh`
  und Softmax gar nicht vor, „Nichtlinearität" kein einziges Mal. Das Kapitel ist eine
  ReLU-Vertiefung, und das ist didaktisch richtig sortiert; was fehlte, war die Übersicht
  davor. Neuer Abschnitt „Die gebräuchlichen Funktionen im Überblick“: sechs Zeilen mit
  Formel, Wertebereich und dem Ort im Netz, mit Querverweis auf die Logistische Regression,
  wo Sigmoid, `tanh` und Softmax zu Hause sind. Der Vorwärtsverweis im Absatz davor zeigt
  jetzt auf den übernächsten Abschnitt, nicht mehr auf den nächsten.

  **Kapitel 9, Richtigstellung ans Ende.** 125 der ersten 200 sichtbaren Wörter von
  `/backpropagation/` waren eine Korrektur zu Minute 1:26 der Aufzeichnung — wer „was ist
  Backpropagation" gefragt hatte, las sie nach 46 guten Wörtern. Der Kasten ist jetzt der
  letzte Abschnitt des Kapitels und damit auch in der Gliederung auffindbar; unter der
  Aufzeichnung steht ein Einzeiler, der dorthin verweist. Gemessen: Vorspann vor dem ersten
  Abschnitt **156 → 82 Wörter**, Apparat in den ersten 200 Wörtern **75,5 % → 21,5 %**.

  **Kapitel 20, Kernthema nach vorn.** `/transformer/` begann mit 364 Wörtern
  BLEU-Messgeschichte, bevor der erste Architekturabsatz kam. „Transformer technisch“ steht
  jetzt direkt hinter der Einleitung, die beiden Historie-Abschnitte dahinter, mit einem
  Satz, der von der Architektur zu der Zahl überleitet, an der sie gemessen wurde. Gemessen:
  „Encoder" fällt erstmals bei Wort **419 → 78**, die BLEU-Geschichte beginnt bei Wort
  **66 → 290**.

  Nicht gemacht und weiter offen (beides in `TODO.md`): eine Zusammenfassung je Kapitel und
  `id` an den 69 Glossarbegriffen.

- [x] **Anwendungsdemo im Kapitel „Autograd und Berechnungsgraph“** (10), 2026-11-13 (Entscheidung
  Konrad: „Ja, Kapitel 10“). Neuer Abschnitt „Autograd bei der Arbeit: Dreiecke gegen Quadrate“
  vor der Übung: die Verteilung, ein Generator als Datenquelle, `IterableDataset` und
  `DataLoader`, die Trainingsschleife — ein MLP (295.554 Parameter) kommt in 3000 Schritten zu je
  128 frisch gezogenen Bildern auf 0,922 auf 10.000 neuen Bildern, gegen 0,707 für handgebaute
  Merkmale ohne die Form. Dazu ein Beispielraster als Abbildung (`vl11-formen-beispiele`) und eine
  dritte Übungsaufgabe zur Worker-Falle.

  Warum überhaupt und warum **dort**:

  * **Die Lücke war echt.** Im ganzen Buch wurde nirgends ein Klassifikator auf Bildern von Anfang
    bis Ende trainiert; Kapitel 06 hat die Fünf-Zeilen-Schleife, aber auf 50 Punkten einer
    verrauschten Geraden. `Dataset`/`DataLoader` standen im Code zum ersten Mal in Kapitel 14
    (Autoencoder, unüberwacht, nebenbei), `yield` kam gar nicht vor. Nach Kapitel 09 kann der Leser
    Gradienten von Hand rechnen und hat noch nichts trainiert, das er ansehen kann.
  * **Kein eigenes Kapitel.** Ein eingeschobenes Kapitel hätte 10 bis 27 umnummeriert: 159 Verweise
    in 30 Dateien, dazu Folien und Blätter. Kapitel 10 war mit 161 Zeilen das kürzeste im Teil
    *Lernen* und rein mechanisch (Graph, Freezing, geteilte Gewichte); die Demo ist seine
    Auszahlung. API-seitig ist alles da (`nn.Module`, `nn.Linear`, Schleife aus 06, `backward()`
    aus 10 selbst); Vorgriffe sind nur `nn.ReLU`/`nn.Sequential` auf 11 — den macht Kapitel 09
    bereits ausdrücklich — und `Adam` auf 26.
  * **Kapitel 13 wird dadurch kürzer, nicht länger.** Dort nahm die Einführung der Verteilung drei
    Fünftel des Abschnitts „Mehr Daten oder mehr Epochen?“ ein (30 von 51 Zeilen: Codeblock,
    Umkreis-Erklärung, Flächen-Absatz, Abkürzungstabelle), bevor die eigentliche Frage drankam. Das
    steht jetzt in 10, in 13 blieb ein Absatz Rückverweis mit den beiden Zahlen, die man zum Lesen
    der Abbildung braucht (0,707 und 0,506). Kapitel 13: 209 → 181 Zeilen.
  * **Die Verteilung ist ein eigenes Modul geworden** (`devnotes/formen.py`, reines NumPy). Zwei
    Skripte in verschiedenen Abhängigkeitsgruppen brauchen sie: `make_formen_daten.py` mit torch
    zum Trainieren und `make_figures.py` ohne torch für das Beispielraster. Hätte man sie
    verdoppelt, zeigte die Abbildung früher oder später eine Nachzeichnung statt der Daten, mit
    denen gerechnet wurde. Steht als Regel im Playbook (§3.8q).
  * **Seitenzahl:** 145 → 148 lokal (Kapitel 10 wächst um gut drei Seiten, Kapitel 13 wird um
    eine knappe kürzer). HTML ohne Warnungen, 0 LaTeX-Fehler, 0 fehlende Glyphen, weiterhin
    5 überlange Zeilen — der neue Abschnitt hat keine hinzugefügt.
  * **Gegenprobe zum Refactor:** Nach dem Herauslösen reproduziert der Lauf alle alten Zahlen exakt
    (Abkürzungen, alle neun Stichprobengrößen, Strom 0,922) — der Zufallsstrom ist derselbe
    geblieben.

  Neu mitgemessen, weil die Demo `Adam` zeigt und das Kapitel sagt, warum nicht `SGD`: am
  selben Strom, mit demselben Budget und denselben Initialisierungen kommt `SGD` auf 0,606
  (Lernrate 0,01) oder 0,763 (Lernrate 0,1, Einzelwerte 0,688 bis 0,807), `Adam` auf 0,922.
  Die Adam-Zeile läuft absichtlich durch die Voreinstellung von `trainiere` und wiederholt
  damit die ersten drei Ströme aus dem Hauptlauf exakt — eine billige Gegenprobe.

  Glossar: zwei neue Einträge („Generator, Koroutine“ und „`Dataset`, `IterableDataset`,
  `DataLoader`“). Nicht übernommen, weil nicht versionierbar: die Durchsatzzahlen (3.966 gegen
  17.277 Bilder/s) — eine Zeitmessung gehört nicht in eine JSON, die byte-gleich reproduzierbar
  sein soll. Sie stehen mit Rechner-Vorbehalt in der TODO für „Training in der Praxis“.

- [x] **Abschnitt „Mehr Daten oder mehr Epochen?“ im Kapitel „Universelle Approximation“** (13),
  2026-11-13. Hängt hinten an „Approximieren heißt nicht generalisieren“ und beantwortet die Frage,
  die Nakkiran et al. im Absatz davor aufwerfen (Double Descent über der Zahl der Trainingsbeispiele),
  an einer Verteilung, die man vollständig hinschreiben kann: Dreiecke gegen Quadrate, 32x32
  Graustufen, Fläche und Drehung gezogen statt Eckpunkte. Ein MLP (295.554 Parameter) bekommt für
  jede Stichprobengröße dasselbe Budget — 3000 Schritte zu 128 Beispielen, dieselbe
  Initialisierung —, und nur die Zahl verschiedener Bilder ändert sich: N = 64 lernt auswendig
  (Train 1,000) und bleibt auf neuen Bildern bei 0,508, also Raten; der unendliche Strom kommt auf
  0,922. Die Lücke schließt sich von +0,492 auf +0,035.

  Vier Dinge, die beim Bauen nicht selbstverständlich waren:

  * **Die Fläche wird vorgegeben**, sonst ist „Tinte zählen“ fast die Antwort (Dreieck und Quadrat
    gleicher Fläche unterscheiden sich im Umfang um 14%). Wie weit die Abkürzungen danach noch
    tragen, steht als Tabelle im Kapitel und wird vom Skript mitgemessen: Tinte 0,544, Bounding-Box
    0,677, alle vier zusammen 0,707 — das ist die Latte. Ein lineares Modell auf den Rohpixeln bleibt
    bei 0,506, deshalb ist die Aufgabe für ein MLP überhaupt interessant.
  * **Mit Zurücklegen ziehen, nicht `shuffle=True`.** Beim ersten Lauf war die Batchgröße bei N = 64
    auf 64 begrenzt, dieser eine Lauf sah also halb so viele Beispiele wie alle anderen — die
    Abbildung hätte zwei Dinge auf einmal verglichen. Jetzt zieht jeder Lauf dieselben 384.000
    Beispiele i.i.d. aus seiner Menge, genau wie der Strom aus der Verteilung.
  * **Fünf Wiederholungen, Median.** Mit einem Seed war die Kurve nicht monoton (N = 16384 fiel unter
    N = 8192), und eine Abbildung über Stichprobengrößen darf nicht an der Ziehung hängen. Dieselbe
    Vorkehrung wie bei Double Descent, dort mit 200 Datensätzen.
  * **torch bleibt aus der `figures`-Gruppe draußen.** `devnotes/make_formen_daten.py` rechnet die
    50 Läufe einmal (rund neun Minuten) und legt sie als versionierte JSON ab, `make_figures.py`
    zeichnet nur noch daraus. Begründung in `../CLAUDE.md`.

  Ehrlich festgehalten: Die Interpolationsschwelle liegt zwischen N = 512 und N = 1024 und damit
  mehr als zwei Größenordnungen unter der Parameterzahl. Ob das an der Kapazität oder am Budget
  liegt, ist **nicht sauber** zu beantworten — mit zehnfachem Budget erreichen bei N = 1024 zwei von
  drei Läufen die 1,000, der dritte bleibt bei 0,81, und bei fünffachem Budget liegt der Median
  unter dem bei einfachem. Das steht so im Kapitel, statt der glatten Fassung. Einen zweiten
  Abstieg über N zeigt die Messung nicht; bei neun Stützstellen ist das keine Aussage über sein
  Nichtvorhandensein.

- [x] **Double Descent im Kapitel „Universelle Approximation“** (13), 2026-11-02 (Entscheidung Konrad: als
  zweite Hälfte von 13, nicht als eigenes Kapitel). Abschnitt „Approximieren heißt nicht generalisieren“:
  U-Kurve, Spitze bei p = n (Singulärwerte), zweiter Abstieg mit der Lösung minimaler Norm, Basisabhängigkeit
  (Legendre unnormiert gegen orthonormiert: dieselbe Lösung für p ≤ n, 0,091 gegen 0,43 bei p = 100),
  Satz samt Beweis „GD ab w = 0 findet die Lösung minimaler Norm“, Ausblick auf Belkin et al. 2019 und
  Nakkiran et al. 2019. Ehrlich festgehalten: Der zweite Abstieg (0,091) schlägt hier das klassische
  Optimum (0,018 bei p = 4) nicht. Ein Versuch mit stärkerer Gradstrafe (Merkmale mal (2k+1)^-a) war
  nicht monoton besser und ist deshalb nicht im Text. Abbildung `vl11-double-descent.png` aus
  `make_figures.py` (eigener Zufallsgenerator je Datensatz, verschiebt den globalen `rng` nicht).
  Übungsaufgabe 3 ist jetzt die Lösung minimaler Norm durch zwei Punkte mit drei Merkmalen
  (Antwortprobe ‖w‖² = 3/2 gegen 2 für die Gerade); sie ersetzt die Treppenfunktion, die schwächste der
  drei, weil ein Übungsabschnitt höchstens drei Aufgaben hat. PDF lokal 131 auf 134 Seiten.
- [x] **Fachliche Durchsicht der Prosafassung**, abgeschlossen am 2026-09-29: alle 27 Kapitel und das
  Glossar auf den drei Achsen A1 (stimmt es), A2 (passt es zu Plan, Folien, Klausur) und A3 (trägt es
  beim Lesen). **Alle 126 Formelblöcke nachgerechnet**, jede Bibliotheksaussage gegen die `.venv`
  geprüft, jede Quelle gegen Modellkarte, arXiv-API oder Verlagsscan. Gefunden und behoben: 31 F,
  8 N, 30 K. Die schwersten waren die, die beim Nachbauen zubeißen und nichts melden — zwei ReLUs,
  die keinen Buckel ergeben können (Kap. 13); `ReLU(x)+ReLU(y)` gegen `ReLU(x+y)` (12); Softmax
  zweimal, im Modell *und* in `CrossEntropyLoss` (14); der DoG-Filter als erste statt zweiter
  Ableitung (20); `nn.Embedding` transponiert (16); BPE ohne Iterationsschritt (19). Dazu die
  Lernrate auf ein Symbol vereinheitlicht (Skript *und* VL-02-Folie) und zwei Markup-Fallen neu in
  `CLAUDE.md`. Protokoll mit Gegenrechnung je Befund: `devnotes/durchsicht/durchsicht-2026-10.md`
  (gitignored). Nachfolger ist der Sprachdurchgang, siehe `TODO.md`.
- [x] **Die Antwortenbox in Kapitel 01** (drei Fragen zum HPCwire-Artikel, im PDF offen): Entscheidung
  Konrad 2026-09-27 — **so lassen**. Es ist kein Vertraulichkeitsproblem, nur ein didaktisches, und die
  Fragen stehen ohnehin direkt darüber.

- [x] Termine, Räume und Verteilung geklärt am 2026-09-24 (Quelle LSF 278733): Vorlesung Mi 12:30–14:00 in
  HS 5E (25.21), 14.10.2026–03.02.2027; Übung Do 10:30–12:00 in 25.22.U1.52, ab der ersten Woche. Material und
  Abgaben über **ILIAS** (Kurs 2165367); Fragen laufen über den Rocket.Chat-Kanal `#eidl-2026` (angelegt
  2026-09-25, Einladungslink ohne Ablauf), inhaltlich wie organisatorisch – kein Forum.
- [x] **Übungsleitung 2026/27: Konrad selbst** (2026-09-24). Elisa Kleinfeld steht in LSF als „begleitend“,
  korrigiert aber nur die Übungsblätter und hält die Übungsgruppe nicht. Die ILIAS-Kursseite nennt – wie
  2025/26 – niemanden namentlich.

### Vorlesungsplan (`kurs-2026-27.md`)

- [x] VL-Tabelle am 2026-09-20 aus dem *Ist* der Aufzeichnungen 2025 neu gebaut (Entscheidung Konrad): jede Woche
  nur, was 2025 in 90 Minuten geschafft wurde; VL 1 ohne Perzeptron, VL 5 = Loss + Gradientenabstieg, VL 6 nur
  Backpropagation, Transformer komplett in VL 10, „Optimierer“ (26) und „Adversarial Attacks“ (27) als Reserve.

### Übungsblätter

- **Blatt 6 und 7 getauscht (2026-11-04, vertagt seit 2026-09-24).** Der Wochenplan 2026/27 ist gegenüber
  2025/26 ab Woche 7 verschoben (Autoencoder jetzt VL 8), dadurch kam der Iris-Autoencoder eine Woche *vor*
  seiner Vorlesung heraus, während die Backpropagation zwei Wochen hinter ihrer lag. Von den drei Optionen
  (tauschen, Blatt 6 anpassen, so lassen) ist es der Tausch geworden, und zwar der der **Inhalte**: Blatt 6
  ist jetzt die Backpropagation (25.11., 8 Punkte), Blatt 7 der Iris-Autoencoder (02.12., 6 Punkte). Damit
  bleiben Nummern, Termine und Übungseinheiten in ILIAS unverändert und `blattNN.pdf` gehört weiter zu
  `sheet-NN` – die Befürchtung in der Checkliste, ein Tausch betreffe „Abgabetermine *und* Dateien“, gilt nur
  für das Tauschen der Nummern. Offen bleibt ein Handgriff in ILIAS: `autoencoder-good-output.png` gehört an
  Übungseinheit 7. Der Autoencoder-Teil liegt jetzt auf dem Tag seiner Vorlesung, nicht mehr davor; ganz
  auflösen ließe sich das nur mit einer Verschiebung der ganzen Kette um eine Woche, und die bricht an
  Blatt 8/9, der Winterpause und den Probeklausur-Terminen.


- [x] **Lösungsvorschläge aus dem Skript heraus** (2026-09-27, auf Konrads Hinweis): 15 Blöcke aus den
  Blättern 0, 1, 3 und 5 herausgenommen (heute in `uebungen-2025/loesungen/`) — ein Ordner wie
  `transcripts/`, in Sciebo, aber nicht im Repo. Vorher standen sie im veröffentlichten PDF (aufgeklappt, nicht einmal versteckt) und
  auf der Website als aufklappbare Box. PDF jetzt 133 statt 137 Seiten, `grep -c Lösungsvorschlag` = 0.
- [x] **Entschieden am 2026-09-27: `part-exercises/` ganz aus dem TOC**, statt dessen pro Kapitel ein
  kleiner Übungsabschnitt. Die zwölf Blätter liegen in `uebungen-2025/blaetter/` (gitignored, Sciebo),
  die Lösungen daneben. PDF dadurch 110 statt 133 Seiten; `--min-pages` im `build-pdf`-Job auf 100.
- [x] **`notebooks/latent-classifier.ipynb`** hängt seit 2026-09-27 als `downloads:` am Kapitel
  „LLMs benutzen“ (21) statt am früheren Blatt 11; die Kapitel 21 und 27 verweisen darauf.
- [x] **Die 23 Übungsabschnitte sind eingebaut** (2026-09-27): je ein `## Übung` vor der
  „Weiterlesen“-Box, ein bis drei Aufgaben, ein `Tipp:` je Aufgabe, keine Lösung, statt dessen eine
  Antwortprobe. 04, 17, 21 und 22 haben bewusst keinen. Das Vorschlagsdokument
  `uebungen-pro-kapitel.md` ist damit aufgegangen und gelöscht; die Form steht jetzt in `CLAUDE.md`.
  Kapitel 09 hatte schon eine eigene Übungsaufgabe am Ende — die ist in den Abschnitt gewandert.
- [x] **Historie umgeschrieben** (2026-09-27, Konrads Entscheidung — niemand sonst hat eine Kopie des
  Repos). `git filter-repo --path part-exercises/ --invert-paths` über alle 61 Commits, danach
  force-push auf `main`. Damit sind die Lösungsvorschläge auch aus der Vergangenheit des öffentlichen
  Repos verschwunden. Sicherung der alten Historie:
  `~/files/work/__backups/eidl-skript/eidl-skript-vor-history-rewrite-2026-09-27.bundle`.
  **Zu beachten:** GitLab hält die alten Objekte noch eine Weile vor — sie sind über ihre SHA
  erreichbar, bis die Housekeeping-Läufe sie einsammeln. Wer sicher gehen will, stößt in den
  Projekteinstellungen unter *Settings → Repository → Housekeeping* einen Lauf an.
- [x] **Punkte und Bestehensgrenzen der Blätter 1, 3 und 5** nach den neuen Aufgaben 4b, 2b und 1b
  angepasst: je +1 Punkt, Bestehensgrenze bleibt „die Hälfte“. Blatt 1 hatte Konrad am 2026-10-12 schon
  so gebaut (11 Punkte); Blatt 3 und 5 stehen seit dem 2026-10-21 auf 9 Punkten, also 4,5 zum Bestehen.
  Die Punktzahl steht an zwei Stellen je Blatt in seiner `blattNN.tex` unter `../../exercises/`:
  in `\Punktegesamt` und im Punktesatz über der ersten Aufgabe.

- [x] **Abgabetermine 2026/27 bestätigt (Konrad, 2026-09-24)** und in ILIAS eingetragen: Blatt 0 ohne Abgabe;
  1: 21.10., 2: 28.10., 3: 04.11., 4: 11.11., 5: 18.11., 6: 25.11., 7: 02.12., 8: 09.12., 9: 16.12.2026,
  10: 13.01., 11: 20.01.2027, Probeklausur als Take-Home mit Abgabe 27.01.2027 — jeweils Mittwoch 12:00.
- [x] **[Entscheidung 2026-09-20]** Englische Fassungen (`sheetNN.tex`) fallen weg, solange die Vorlesung deutsch
  ist.

### Klausur

- [x] Termine aus LSF (2026-09-24): **Erstklausur Do 11.02.2027**, LSF-Fenster 8:30–11:30, Hörsäle 5F (25.21)
  und 2D (22.01); **Zweitklausur Mo 15.03.2027**, Fenster 8:30–11:30, Hörsaal 5D (25.21). Geschrieben wird
  jeweils 9:00–10:30 (90 Minuten, Entscheidung Konrad 2026-09-24); so steht es auf der ILIAS-Seite.

### Notebooks

- [x] **Alle 24 Python-Blöcke am 2026-09-24 ausgeführt** (Venv auf `/media/konrad/xtraspace/eidl-venv`, CPU).
  Ergebnis und Korrekturen: `codecheck-2026-09-24.md`. Kurz: `import torch` in „Autograd“ (10) ergänzt,
  Beispieldaten in „Logistische Regression“ (06), Imports + `IMAGESIZE` in „Autoencoder“ (14), `data` aus
  `ASML.csv` in „Faltung und CNNs“ (20), gemessene Wahrscheinlichkeiten in „LLMs benutzen“ (21);
  `ollama`, `pydantic`, `sacremoses` in `pyproject.toml` nachgetragen.
- [x] **[Entscheidung 2026-09-25] Autoencoder-Training (14) bleibt wie es ist.** Mit SGD `lr=1e-2` und
  15 Epochen sinkt der MSE nur von 0.231 auf 0.228, die Rekonstruktion bleibt Matsch – und genau das soll man
  einmal gesehen haben, bevor die Tricks-Liste (mehr Epochen, Lernrate, Adam) danach aufräumt. Gemessene
  Vergleichswerte für den Hörsaal: SGD `lr=1e-1` → 0.072, Adam `lr=1e-3` → 0.019.

### Beamer-Folien (Schritt 4 des Migrationsplans)

- [x] **[Entscheidung 2026-09-20]** Die Folien 2026/27 werden **aus dem Skript heraus neu erzeugt**, nicht aus den
  Google-Slides 2025. Grund: Von neun Unstimmigkeiten, die 2025 im Hörsaal auffielen, waren fünf Folienfehler, die
  das Skript schon richtig hat (Softmax-Minus, BLEU-Mittel, Wasserstein-Wertebereich, Top-k-Vergleichszeichen,
  Softmax-Abstand in „Latente Räume“).
- [x] **Alle 15 Decks stehen** (2026-09-25, `slides/`): ein Deck pro Vorlesungswoche, gebaut aus den Kapiteln
  laut `kurs-2026-27.md`, gemeinsamer Header, Bilder per `\graphicspath` direkt aus `images/`. Alle bauen mit
  `latexmk -lualatex` ohne zu volle Rahmen (14–23 Folien je Deck). Textarm gehalten: die Folie ist der
  Gesprächsanlass, die Ausführung steht in `\note{}`.
- [x] **Durchsicht der Decks 2026-09-25** (`folien-review-2026-09-25.md`), am selben Tag umgesetzt: Schrift
  (Source Sans Pro statt Serifen-Fallback, Mathe kursiv), Frametitle mit Breitenbegrenzung, drei Titel
  gekürzt, Item-Labels als `description`, Blatt-Verweise ohne Nummern („Übungsblatt“), Codezeile VL 3,
  `build.sh`-Glob.
- [x] **VL 1 gegengelesen und nachgezogen** (2026-10-02, `folien-review-vl01-2026-10-02.md`): Ablaufplan in
  Deck-Reihenfolge (Definition vor Semesterplan; Befund A4 für dieses Deck), Notizseite ohne Vorschaubild in
  `\scriptsize` (Befund A5, im Header, gilt für alle Decks), Auflösung der Quizfrage als Folie „Training,
  Validation, Test“ und als Absatz im Kapitel (das Glossar verwies dafür auf ein Kapitel, in dem das Wort
  nicht vorkam), Take-Home-Folie, „Note: nur die Klausur, ohne Hilfsmittel“ auf der Organisatorisches-Folie,
  Folie 2010–2015 mit Halbsätzen und einem lesbaren Bild statt drei Briefmarken, Mark-I-Foto mit deutscher
  Unterschrift und Bildnachweis (`slides/README.md`), „2021 Diffusionsmodelle schlagen GANs“ mit DDPM 2020
  in Notiz und Kapitel, Vibecoding, PyTorch ohne `\texttt`, „dynamisch typisiert“. Im Header `german.sty`
  durch babel ersetzt – vorher trennte kein Deck Silben, das Log sagte es in einer Zeile –, `\emph` in der
  Markenfarbe `#6f59a6`, `pdfsubject`. Die Umfrage-Ansage war falsch: Das ILIAS-Fenster schließt um 13:55,
  die Notiz sagte „bis morgen“. Gegenprobe: 16 Decks bauen, Seitenzahlen unverändert (VL 1: 23 → 25), 0 zu
  volle Rahmen, Sprachprüfungen null, HTML-Bau ohne Warnungen.
- [x] **VL 2 gegengelesen und nachgezogen** (2026-10-02, `folien-review-vl02-2026-10-02.md`): σ gegen τ auf
  zwei Folien und in der Neuron-Abbildung (Wurzel `make_figures.py`, das Bild steht auch im Kapitel und in
  VL 1), neue Folien „XOR, aufgelöst“ (mit dem VL-7-Bild) und „Die fünf Antworten für das Perzeptron“ als
  Take-Home, Bias-Update auf der Drei-Fälle-Folie, Zwei-Panel-Abbildung für die Regel bei der Arbeit, die
  drei Hörsaalfragen von 2025 in den Notizen, Hugging-Face-Ausblick, Iris auf der Blattfolie. Gegenprobe:
  20 → 22 Folien, 0 zu volle Rahmen, Notizenfassung passt, Sprachprüfung null, HTML-Bau ohne Warnungen.
- [x] Dozentennotizen sind in den Decks (2026-09-25): je Folie ein `\note{}` mit den Dialogmustern aus
  `transcripts/*/notiz.md`, dazu auf jeder Titelfolie ein Minuten-Ablaufplan aus der jeweiligen Aufzeichnung.
  Drin sind u.a. der Type-Check (VL 2), die offen gehaltene Zufalls-Frage (VL 5), „Quizfrage nicht auflösen“
  (VL 1), „beim GAN Lab früh aufhören“ (VL 13) und die Vibecoding-Vorbereitung (VL 15).
- [x] Externe Werkzeuge am 2026-09-24 geprüft: TensorFlow Playground (09), Loss Landscape Explorer (08),
  GAN Lab (22), Ollama (21) antworten alle mit 200. Ebenso alle 67 externen Links im Skript – bis auf einen
  toten (`muhark.github.io`, word2vec from scratch), jetzt ersetzt durch das offizielle PyTorch-Tutorial
  „Word Embeddings: Encoding Lexical Semantics“. Der HPCwire-Artikel (01) blockt `curl` mit 403, im Browser
  ist er da. Vor jedem Semester wiederholen.

### ILIAS (Kurs 2026/27, ref_id 2165367)

- [x] Am 2026-09-24 aufgesetzt: Objekte und Seitengestaltung aus dem Kurs 2025/26 (1948423) übernommen
  (Lösungshinweise-Dateien dabei ausgelassen), Kursseite auf 2026/27 umgeschrieben (Ankündigung, Raum und Zeit,
  Themenliste, Material mit Skript-Link, Externe Resourcen inkl. UDL/MML, 19-zeilige Wochentabelle),
  Übungstermine für alle 12 Übungseinheiten gesetzt, Umfragefenster gesetzt,
  Kalender und Neuigkeiten deaktiviert. Der Kurs ist noch **offline**.
- [x] Am 2026-09-25 umgestellt: Absatz „Raum und Zeit“ verlinkt den Rocket.Chat-Kanal `#eidl-2026`
  samt Einladungslink, das Forum-Objekt ist gelöscht (der Block „Foren“ verschwand mit ihm).

### Infrastruktur
- [x] **React #418 auf jeder Seite: Ursache gefunden, zwei Stellen**, 2026-12-03 (lokal
  behoben, noch nicht committet). Bisect über die `pages`-Schritte auf einer Kopie von
  `_build/html`, je Schritt Konsole im Browser (Playwright, 5 s nach `load`): Rohbuild und
  nach `dead_css.py` sauber, #418 ab `tools/vendor_assets.py`; mit dessen Fix sauber bis
  `trailing_slash.py`, #418 wieder ab `tools/no_css_dialog.py`. (1) `vendor_assets.py`
  nahm `integrity`/`crossorigin` nur im HTML vom KaTeX-Link, das Bundle rendert den Link
  im Client weiter mit beidem: Server- und Client-Baum weichen ab. Gegenproben: JS ohne
  SRI oder HTML mit SRI, beides leer. (2) `no_css_dialog.py` leerte nur das HTML; die
  Komponente im Bundle gab den `<dialog>` weiter zurück. Jetzt gibt sie `null` zurück
  (`return null;` vorgesetzt). Ganze Kette danach, alle `--check` grün, auf `/`, `/rnn/`,
  `/backpropagation/` keine Fehlermeldung. Am gerenderten DOM ohne `hydration.py` gemessen:
  Canonical, `og:*`, `twitter:card`, `ld+json`, `lang` bleiben stehen; verloren gehen der
  Titelzusatz der Landingpage, dazu kommt ein wurzelrelatives `og:image`. Der Wächter bleibt.
  Docs nachgezogen (`CLAUDE.md`, Docstrings von `hydration.py`, `image_dims.py`,
  `outline_reserve.py`, `trailing_slash.py`, `zitierzeile.py`). Offen: die ausgelieferte Seite
  nach dem Deploy; ob der Wächter entfallen kann.
- [x] **mystmd 1.13.0 auf 1.15.0, und `ty` als Typprüfer**, 2026-12-02. `pyproject.toml`,
  `uv.lock` und `Dockerfile` zusammen angehoben (Theme 2.1.1 war schon das neueste). Gegen
  1.13.0 am selben Baum gemessen: `patch_myst_tex.py` greift weiter, PDF 158 Seiten, der
  Text per `pdftotext` zeilengleich; die 33 HTML-Seiten und ihre JSON unterscheiden sich
  nur in den zufälligen `key`- und `id`-Werten. Der Hinweis „implizite Überschrift" zu
  `#richtigstellung-zur-aufzeichnung` ist behoben (explizites Label, derselbe Anker).
  `ty` 1.0.0 ersetzt nichts, es gab hier keinen Typprüfer (mypy steht nur in eipy):
  `uv run ty check tools devnotes _site/vendor/install_template.py`, zwölf Befunde, zehn
  davon echte (`re.search(...)` ohne Prüfung auf `None`) behoben, zwei fehlende Module
  (`playwright`, `language_tool_python`) in `[tool.ty.analysis]` erlaubt. Nicht in der CI.
- [x] **Kastenkopfzeilen sind Absätze, das Pilcrow ist CSS**, 2026-11-30, §3 und §6.1 des
  vierten Audits. Zwei Eingriffe in derselben Patch-Schicht
  (`_site/vendor/install_template.py`), beide am gerenderten DOM gemessen, einmal gegen
  einen lokal gebauten Vorher-Stand:

  Die Kopfzeile eines Kastens war ein `<div>` mit `<span>`-Kindern, also kein
  Blockelement, und fiel deshalb aus jeder Textextraktion: von 111 Kopfzeilen kamen 11 an,
  während die Körper mit 83,9 % durchkamen. Jetzt ist sie ein `<p>` — Klassen und `id`
  bleiben, weil die `id` die `aria-labelledby`-Beziehung trägt —, und es kommen **110 von
  111** an. Kein `<h3>`: das hätte die Überschriftenhierarchie um 111 Einträge belastet.
  Zwei Regeln, weil prf-Kästen und Admonitions verschiedene Stellen im Bündel sind (48 und
  63). Die Ränder, die ein `<p>` im Prosa-Kontext erbt (20 px oben und unten, wo das `div`
  0 hatte), nimmt `_site/custom-style.css` wieder weg; Schriftgröße und Zeilenhöhe
  stimmten schon vorher, gegen die ausgelieferte Seite verglichen.

  Umgekehrt trug der Überschriftenanker ein echtes „¶“ als Textknoten — 329 Stück, eins je
  Überschrift. Die Vorgabe für `children` ist jetzt leer, der Anker trägt die Klasse
  `eidl-anker`, und das Zeichen kommt als `::after` zurück. `:empty` steht dabei nicht zur
  Zierde in der Regel: Dieselbe Komponente baut auch die 169 Gleichungsnummern, die ihren
  Inhalt mitbringen; ohne die Einschränkung hinge hinter jeder ein zweites Zeichen.

  Zusammen: Extraktionslänge **+2.284 Zeichen** über die 33 Seiten, Pilcrow **329 → 0**,
  Kopfzeilen in der Extraktion **11 → 110**. Das PDF wächst durch die Tabelle im Kapitel 11
  (siehe „Inhalt“) von 156 auf 157 Seiten, bei unverändert 0 LaTeX-Fehlern und 5 überlangen
  Zeilen.

  Eine Falle dabei, die jetzt laut ist statt leise: `install_template.py` entpackt das
  Template nur, wenn es noch nicht liegt, und überspringt eine Regel, deren Marker schon im
  Bündel steht. Ein Baum aus einer älteren Patch-Fassung hätte die neuen Regeln also still
  ausgelassen. Jede der vier Regeln hat deshalb ihren **eigenen** Marker, und die
  Fehlermeldung nennt jetzt neben „Template bewegt?" auch den alten Baum als Ursache.

  **Was dabei nicht gewacht wird:** die CSS-Seite. Verschwände `.eidl-anker:empty::after`
  aus dem Stylesheet, bliebe der Anker leer und das Zeichen wäre weg -- ohne daß ein
  `--check` anschlägt. Der Verlust wäre kosmetisch, nicht inhaltlich (der Anker behält sein
  `aria-label` und seine Funktion), deshalb hat das hier keinen eigenen Prüfschritt
  bekommen. Umgekehrt ist die Markup-Seite laut: Jede der vier Regeln bricht den Bau, wenn
  ihre Stelle im Bündel nicht mehr steht.

- [x] **Der Fehlerkasten bleibt auch nach der Hydration weg**, 2026-11-17, Punkt 6 des
  zweiten Audits. `no_css_dialog.py` nimmt den Kasten „Site not loading correctly?" aus dem
  Artefakt, React baute ihn aus der Nutzlast wieder auf: unsichtbar für Menschen
  (`display:none`), aber erster Knoten im Body und damit erstes Wort für jeden Extraktor,
  der den gerenderten Text liest. Der Wächter in `tools/hydration.py` räumt ihn jetzt bei
  jedem Lauf ab, und `--check-rendered` prüft das mit. Gemessen, neu gegen live: lokal ist
  der Kasten weg und der Text beginnt mit „Zum Artikelkopf springen", live beginnt er mit
  „Sit…" — dem Anfang der Fehlermeldung.

- [x] **„In Worten" auch in den zwei Formelkapiteln**, 2026-11-17, Punkt 8. `08` und `09`
  haben je rund zwanzig Display-Blöcke und trugen keine einzige Marke. Jetzt drei: die
  Kettenregel in der kompakten Form und der MSE in `08`, die schichtweise Vorwärtsrechnung
  in `09`.

- [x] **Die Startseite**, 2026-11-17, Punkt 12. Die `description` in `myst.yml` war mit
  160 Zeichen die einzige über der selbstgesetzten Grenze von 155 — jetzt 144, ohne
  „und Autoencoder". Dazu zwei Absätze: wie man das Skript liest (Lesereihenfolge,
  Einleitungsabsätze, Aufzeichnungen, Folien, die vier Widgets) und was danach möglich ist
  (die Lernziele des Moduls im Fließtext, mit Link auf „Über dieses Skript" und das
  Glossar). Die Seite hatte 426 Prosawörter und war damit die einzige inhaltliche Seite
  unter dem 500er-Richtwert.

- [x] **Die Kästen fallen nicht mehr aus der Textextraktion**, 2026-11-17, Punkt 7 des
  zweiten Audits und der schwerste Posten darin. Das Theme rendert jeden Kasten als
  `<aside>`; `install_template.py` ersetzt das jetzt in beiden Bündeln durch `<div>`, nur
  im else-Zweig der drei Ternäre, deren if-Zweig `details` rendert. Gemessen mit
  trafilatura, dieselben sieben Seiten vorher (live) und nachher (gebaut): **12.269 auf
  15.257 Wörter, plus 24 %**; `hintergrundwissen-analysis` von 736 auf 1420,
  `hintergrundwissen-lineare-algebra` von 992 auf 1915. „Partielle Ableitung“,
  „Richtungsableitung“, „Kettenregel“, „Jacobi“ und „Hesse“ stehen jetzt im extrahierten
  Text, ebenso die Glossarzeile und „Im Kapitel zitiert“. Null `<aside>` im gebauten HTML.

  `div` und nicht `section`: Ein `section` ohne zugänglichen Namen ist kein Landmark,
  behauptet aber Struktur, die ein Kasten nicht hat. Das Aussehen hängt an den Klassen und
  ändert sich nicht.

- [x] **Am Handy steht der Einleitungsabsatz über der Falz**, 2026-11-17, Punkt 5 des
  zweiten Audits. Die Ursache war die eigene CLS-Reservierung: `outline_reserve.py` hielt
  unterhalb von `lg` so viel Platz frei, wie die Gliederung einnehmen würde — auf
  `/backpropagation/` 628 px, und der erste Absatz begann bei y=1000 statt 480. Jetzt
  deckelt `_site/custom-style.css` die Gliederung auf 8rem mit eigenem Scrollen und
  `outline_reserve.py` reserviert dieselben 128 px. Gemessen auf vier Seiten: Absatz bei
  480 bis 560 statt 872 bis 1056, **CLS 0 bis 0,014**. Das `!important` ist nötig, weil das
  Theme dem `nav` seine Höhe inline setzt.

- [x] **20 Alt-Texte ohne rohes LaTeX**, 2026-11-17, Punkt 4. MyST bildet den Alt-Text aus
  der Bildunterschrift; 27 Unterschriften enthalten Mathematik, 20 Alt-Texte trugen
  deshalb `\cdot` und `\tilde` im Klartext. Jede dieser Abbildungen hat jetzt ein `:alt:`,
  das *das Bild* beschreibt statt die Unterschrift zu wiederholen. Gegenprobe im gebauten
  HTML: **0** Alt-Texte mit LaTeX-Resten.

- [x] **Fünf Einleitungsabsätze nachgezogen**, 2026-11-17, Punkt 3. `27`, `06`, `07`, `08`
  und `24` benannten den Gegenstand nicht — `27` nannte in sechzehn Wörtern keinen der
  beiden Begriffe. Jetzt öffnet jeder mit der Sache selbst; bei `06`, `07` und `08` blieb
  der vorhandene Satz als zweiter stehen.

- [x] **Die Foliensätze waren anderthalb Stunden von der Website verschwunden**, 2026-11-17.
  `build-slides` scheiterte ab Pipeline #185892 (12:26 UTC) an `folienlinks.py --check`:
  Die Zeilen in den Kapiteln 07 und 08 nannten S. 2–14 und S. 15–21, das frisch gebaute
  Deck hat S. 2–20 und S. 21–34. Ursache war die Überblendungs-Änderung an VL 5 vom
  2026-11-10 (`7a6254c`), die die Seitenzahl erhöht hat.

  **Der Schaden war größer als der Fehler, und das ist die Lehre:** Der Job ist
  `allow_failure`, die Pipeline blieb grün — aber `pages` kopiert die Decks aus seinem
  Artefakt. Im Trace stand seitdem „Foliensaetze veroeffentlicht: 0", und jede Folienzeile
  im Buch zeigte auf ein 404. Gemerkt hat das niemand, weil nichts rot wurde; gefunden
  wurde es beim Nachsehen, ob die GitLab-Sperre den Spiegel-Job stört.

  Berichtigt mit den Zahlen aus dem CI-Trace — lokal ist das nicht nachrechenbar, weil das
  HHU-Beamer-Theme auf dieser Maschine fehlt und die hier liegenden PDFs die alte Fassung
  sind. Danach: `build-slides` grün, „Foliensaetze veroeffentlicht: 5", `vl01` bis `vl05`
  antworten mit 200 (2,67 MB bis 1,50 MB). **Die 404 beim ersten Nachsehen war der
  Zwischenspeicher** (`max-age=600`), nicht die Auslieferung.

  Wie die veralteten Zeilen ins Repository kamen: Sie lagen als nicht committete Änderung
  im Arbeitsbaum, und mein `git add part-*/*.md` im Glossar-Commit (`918996e`) hat sie
  mitgenommen. **Ein Jokerzeichen im `git add` committet fremde Arbeit mit.**

- [x] **Die „In Worten“-Sätze stehen im Fließtext**, 2026-11-17, Punkt 2 des zweiten
  SEO-Audits. Sechs der zehn standen im Kasten (`prf:definition` bzw. Admonition) und
  fielen damit aus der Textextraktion — gemessen: vorher kamen **4** Seiten durch, jetzt
  **10**. Verschoben, nicht umgeschrieben: Der Satz steht jetzt unmittelbar hinter dem
  schließenden `:::`, also weiter direkt hinter seiner Formel. Betroffen waren
  Skalarprodukt, Gradient, Sigmoid, ReLU, Approximationstheorem und Faltung. PDF
  unverändert 153 Seiten.

- [x] **Herkunftszeile am Ende jedes Kapitels**, 2026-11-17, Punkt 1 des zweiten
  SEO-Audits. Im extrahierten Haupttext der 29 Kapitel kam „Konrad Völkel" **null** mal
  vor, „CC BY-SA" null mal, ein sichtbares Datum auf keiner der 33 Seiten — alles stand
  auf `/readme/` und in Kästen, und 48 von 52 Verweisen dorthin lagen in einer Box. Jetzt
  schließt jedes Kapitel mit einer kursiven Zeile **außerhalb jeder Box**: Werktitel mit
  Link auf die Startseite, Gattung („Vorlesungsskript … im Bachelor Informatik an der
  Heinrich-Heine-Universität Düsseldorf"), Autor, Lizenz im Klartext und ein Link auf
  „Über dieses Skript, Zitiervorschlag und Quelltext".

  Das schließt zugleich die zweite Lücke aus demselben Befund: Die Startseite hatte
  **null** eingehende Fließtextlinks, jetzt 29.

  Gegengeprüft mit trafilatura: Die Zeile überlebt die Extraktion auf **27 der 29**
  Kapitelseiten. Die zwei Ausnahmen sind `hintergrundwissen-analysis` und
  `hintergrundwissen-lineare-algebra` — genau die beiden Seiten, deren Text zu über 50 %
  in Kästen steht und die der Extraktor ohnehin halbiert (§2 des Audits).

  **Kein Datum in der Zeile**, und das ist Absicht: Ein Datum im Quelltext veraltet beim
  ersten Commit, der es nicht mitzieht. Maschinenlesbar steht es richtig in
  `article:modified_time` (aus `git log`, `tools/freshness.py`). Für den Menschen sichtbar
  bleibt es offen. Kosten im PDF: **drei** Seiten, 150 auf 153.

- [x] **Der Hover der Vor/Zurück-Karten trägt die Marke**, 2026-11-17, der letzte Punkt
  aus der Blau-Liste des Audits (§4). Eine Regel genügt für Text, Rahmen und Pfeil: Das
  Symbol zeichnet mit `stroke="currentColor"` und hat keine eigene Farbklasse, anders als
  das Symbol der Kästen. Gemessen 5,74:1 hell und 7,57:1 dunkel.

  Dabei der letzte blaue Rechenwert der Seite: Die Kopfzeile der Kästen berechnete weiter
  `text-blue-600`, obwohl sie damit nichts färbt — Titel und Symbol setzen ihre Farbe
  selbst. Sie trägt jetzt die Farbe ihrer Familie; ein geerbter Wert, der falsch ist,
  wartet nur auf das Kind, das ihn erbt. Gegenprobe über beide Modi und beide Seiten:
  **kein Element trägt mehr eine Theme-Farbe.**

- [x] **Jedes Kapitel verlinkt das Glossar, und die 69 Begriffe sind strukturierte Daten**,
  2026-11-17, Audit §6.4. `glossar.md` trug 75 Links in die Kapitel, zurück zeigte keiner;
  jetzt steht in jeder „Weiterlesen"-Box eine Zeile auf das Glossar, und die vier Kapitel
  ohne Box (10, 12, 23, 24) haben eine bekommen. Kostet eine PDF-Seite, 149 auf **150**.

  Die 69 Begriffe erzeugt `tools/inject_jsonld.py` aus `glossar.md` als `DefinedTermSet`
  im JSON-LD der Glossarseite (34 KiB); `--check` vergleicht die Zahl im Artefakt mit der
  in der Quelle. **Ohne Anker je Begriff** — explizite Anker benutzt dieses Repo buchweit
  nicht, und 69 Überschriften würden die Seitengliederung sprengen — und **ohne englische
  Zweitnamen**, weil das 69 Einträge inhaltlich ergänzen hieße; als Punkt in `TODO.md`.

- [x] **Die Markdown-Auslieferung zeigt auf Bilder, die es gibt**, 2026-11-17, Audit §6.3.
  Die `.md`-Dateien behielten die rohe Direktive samt Quellpfad (`../images/vl01-neuron.png`),
  aufgelöst ein 404; ausgeliefert wird unter `/build/<name>-<hash>.png`. Jetzt steht dort
  `![Bildunterschrift](…)` mit der echten Adresse, über den SHA-256 des Inhalts zugeordnet
  (der Name taugt nicht: mystmd kürzt auf 20 Zeichen, drei Bildpaare stimmen darin überein).
  Die `anywidget`-Blöcke fallen weg — ein ES-Modul und ein `{url: …}` sind in einer
  Textfassung nur Rauschen —, die Aufzeichnungszeile darüber bleibt. 60 Bilder in
  `llms-full.txt`, alle mit Adresse; findet eines keine, scheitert der Schritt.

- [x] **Die Abbildungen werden als WebP ausgeliefert**, 2026-11-17, Audit §8.
  7,64 MB in 61 verlinkten Dateien werden **2,44 MB**; `/faltung-cnn/` fällt von 2,20 MB
  auf 0,51 MB, das Logo auf jeder Seite von 18 K auf 3 K. `devnotes/make_webp.py` baut je
  Bild verlustfrei **oder** q90 — das Kleinere, gemessen statt geraten —, `tools/webp.py`
  tauscht im `pages`-Job die Dateinamen aus. Das PNG bleibt liegen: Der PDF-Bau braucht
  es, xelatex kennt kein WebP.

  **Kein `<picture>` mit PNG-Rückfall**, und der Grund ist gemessen: Die Hydration rendert
  die Wurzel neu, und was nur im ausgelieferten Markup steht, ist nach dem ersten Frame
  weg — an der ausgelieferten Seite nachgesehen, tragen die Abbildungen vorher alle
  `width`, `height` und `loading="lazy"` und nachher keine. Deshalb der harte Austausch,
  im Markup, im Stylesheet `bildmasse` und in der Nutzlast; zugeordnet über den SHA-256
  des Inhalts, weil mystmd den Dateinamen auf 20 Zeichen kürzt und drei Bildpaare dieses
  Buchs darin übereinstimmen. WebP und nicht AVIF: ohne Rückfall zählt das ältere Format.

  Dazu zwei Wächter in der CI (`make_webp.py --check` im Bau, `webp.py --check` im
  `pages`-Job) und ein WebP-Leser in `image_dims.py`, der die Maße aus dem RIFF-Kopf holt
  — gegen Pillow an allen 60 Dateien gegengeprüft, keine Abweichung.

  **Zwei Berichtigungen am Befund**: `loading="lazy"` fehlte nicht (4 von 5 Abbildungen
  auf der ausgelieferten Seite, die erste bewusst eager); gezählt worden war am lokalen
  Artefakt, wo der Schritt noch nicht gelaufen ist. Und dass die Attribute die Hydration
  nicht überleben, ist ein neuer Befund, der nur notiert ist.

- [x] **Jede größere Abbildung in zwei Fassungen, `srcset` mit `1x`/`2x`**, 2026-11-17,
  Audit §3 (Punkt 14 der Liste). Lighthouse meldete drei Abbildungen, die größer
  ausgeliefert werden als dargestellt — die Dateien sind rund 1300 px breit, das Satzfeld
  ist 644 px. `devnotes/make_webp.py` legt deshalb neben jede Fassung ab 700 px eine halb
  so breite (`…@1x.webp`, LANCZOS, q90): **53 Dateien**. Auf einem Bildschirm ohne
  Retina-Auflösung fallen damit 2,37 MB auf 1,04 MB (**56 % weniger**), `/faltung-cnn/`
  von 526 K auf 167 K, `/gradientenabstieg/` von 471 K auf 165 K. Mit Retina-Auflösung
  bleibt alles, wie es war — `1x`/`2x` statt `w`-Deskriptoren, weil die kleine Datei
  *genau* die halbe Breite ist und der Browser dann kein `sizes` braucht.

  **Und diesmal geht `<picture>` doch**, weil es nicht am Markup hängt: Trägt ein
  Bildknoten der Nutzlast das Feld `urlOptimized`, rendert das Theme selbst
  `<picture><source srcSet=… type="image/webp">`. `tools/webp.py` schreibt deshalb
  **beides** — das `<picture>` ins Markup, damit der erste Anlauf nicht die große Datei
  holt, und `urlOptimized` in Nutzlast und Seiten-JSON, damit React nach der Hydration
  dasselbe baut. Im Browser nachgemessen (`autoencoder`, `faltung-cnn`): nach der
  Hydration stehen 7 von 8 bzw. 5 von 6 Abbildungen in einem `<picture>` mit `<source
  srcset>` — die eine Ausnahme ist jeweils das Logo, das unter 700 px liegt und keine
  halbe Fassung hat —, bei `device_scale_factor` 1 wird die halbe Fassung gewählt, bei 2
  die große, und **keine Datei wird zweimal geholt**. Dass die erste Messung acht
  Doppelabrufe zeigte, war der Messaufbau: ein `page.on("request")` je Schleifendurchlauf
  auf demselben Page-Objekt zählt jede Anfrage noch einmal mit.

  Kopiert wird die halbe Fassung nur für die **verwiesenen** Adressen. mystmd legt jede
  Abbildung mehrfach unter verschiedenen Hashnamen in `build/` ab (526 Dateien für 61
  Abbildungen), verwiesen wird aber nur auf eine davon; blind kopiert wären es 443 Dateien
  und 10 MB Artefakt statt 53 Dateien und 1 MB. `webp.py --check` prüft seitdem jede
  Adresse, die ein `srcset` nennt, gegen das Artefakt — ein `srcset` auf eine fehlende
  Datei fällt im Browser still auf das `<img>` zurück.

- [x] **„In Worten“ nach den definierenden Gleichungen**, 2026-11-17, Audit §6.2.
  25 Stellen durchgegangen, an denen die Formel die Definition ist; **14 hatten ihren Satz
  schon** (Kettenregel, δ-Rekursion, Softmax, Log-Likelihood, Autoencoder-Loss, Attention,
  Minimax, FGSM, Adam, Distillation Loss, Message Passing, Perzeptron, Perzeptronregel,
  Neuron). Die übrigen 11 haben einen bekommen: neun als eigener Absatz `*In Worten:* …`
  hinter der Formel (Skalarprodukt, Gradient, Sigmoid, BCE, ReLU, Approximationstheorem,
  CBOW, RNN-Zustand, Faltung), zwei im vorhandenen Satz (Update-Regel, VAE-Loss), weil ein
  eingeschobener Absatz dort den Satzbau zerrissen hätte. Keine zusätzliche PDF-Seite.

- [x] **Jedes Kapitel öffnet mit einem Einleitungsabsatz**, 2026-11-17, Audit §6.1 und §4.1
  („eine Vorlage, zwei Zwecke"). Nachgezählt **20** von 29 Kapiteln begannen unmittelbar mit
  `##` oder dem Aufzeichnungsblock — der Bericht nannte 18 und übersah 04 und 23. Jetzt
  stehen dort zwei bis vier Sätze, die erst die Sache definieren und dann sagen, was im
  Kapitel damit geschieht; zehn Kapitel tragen darunter `*Setzt voraus: …*` mit Links, die
  sechs Rechenkapitel aus §4 alle. Bei 06, 07 und 08 ist der vorhandene Absatz nur über den
  Medienblock gehoben worden.

  **Die Prosa steht über der Aufzeichnung**, und das zieht zwei Dinge nach sich:
  `folienlinks.py` hängt seine Zeile jetzt ans Ende des Vorspanns statt an die
  `#`-Überschrift (sonst stünde sie künftig über dem Einleitungsabsatz; an Kopien zweier
  Kapitel durchgespielt), und `check_doku.py` prüft die Regel — erste nicht-leere Zeile nach
  der `#`-Zeile ist Fließtext, „Setzt voraus" nicht davor —, mit Negativtest an
  `05-tensoren.md`. Die Form steht in `CLAUDE.md` unter „Der Vorspann eines Kapitels".

  **Ohne Kapitelnummern**, anders als im Bericht vorgeschlagen: Nummern verschieben sich,
  zuletzt am 2026-11-04 für sechs Kapitel. Kosten im PDF: eine Seite, 148 auf **149** lokal.
- [x] **Die Kästen tragen die Hausfarben**, 2026-11-17, zweiter Nachtrag zu §4 des
  SEO-Audits. 57 Kästen in fünf Arten, und §4 des Stylesheets zeigte zur Hälfte ins Leere:
  `aside.` trifft keinen aufklappbaren Kasten (das ist ein `<details>`, und so sind zehn
  Vertiefungen beim Theme-Blau geblieben), `> header` trifft keine Kopfzeile (die ist ein
  `div.myst-admonition-header`, aufklappbar ein `summary`) — und selbst mit richtigem
  Selektor hätte `color` dort **nichts** gefärbt: Titel (`text-neutral-900`) und Symbol
  (`text-blue-600`) setzen ihre Farbe selbst, geerbt wird in dieser Kopfzeile nichts.
  Gefärbt wird jetzt das Symbol; der Titel bleibt schwarz bzw. weiß.

  Damit fällt auch eine Zahl aus dem Bericht vom Vortag: die dort als „unter AA" notierten
  3,15:1 und 3,45:1 sind **keine Textkontraste**, sondern die des Symbols, und für ein
  Symbol gilt 3:1. Falsch war die Farbe, nicht der Kontrast.

  **`seealso` fehlte in den Familien ganz.** Unser `border`-Kurzzeichen hatte die grüne
  Kante des Themes mit `#e5e7eb` überschrieben, ohne eine eigene nachzulegen — die 25
  „Weiterlesen"-Kästen, die größte Gruppe im Buch, hatten eine graue Kante. Sie sind kein
  Signal, sondern ein Verweis, und gehören damit zur Marke.

  Je Art zwei Variablen: `--kasten` (Kante und Tönung) ist die Hausfarbe, `--kasten-schrift`
  die als Symbol lesbare Fassung. Gemessen in zehn Stufen: HHU-Grün hat auf Weiß 2,5:1 und
  reißt damit sogar die 3:1 für Symbole, mit 70 % Schwarz 5,94:1; Orange 2,74:1 auf 6,41:1;
  Rot braucht hell keine Mischung, dunkel 70 % Weiß. Endstand Symbole 4,87–5,68:1 hell und
  5,09–5,80:1 dunkel, Titel 13,4–16,2:1.

  **Die Haarlinie des Rahmens hatte nur einen Wert für beide Modi**, und es war der helle:
  `#e5e7eb` ist dunkel 14,13:1, also ein weißer Umriss um jeden Kasten; jetzt `#2f2f35` mit
  1,31:1 gegen 1,24:1 hell. Die Tönung der Kopfzeile ist hell dieselbe wie bei Chips und
  Navigation (12 %), dunkel 15 % statt 22 % — das Band läuft über die ganze Breite, ein
  Chip nicht.
- [x] **Eine Linkfarbe statt zwei**, 2026-11-17, Nachtrag zu §4 des SEO-Audits.
  Das Theme setzt `.hover-link` und `.link` in einer Regel auf blue-700; unsere Regel traf
  nur `.link`. MyST vergibt die Klassen aber so, dass `link` an **externen** Zielen hängt
  und `hover-link` an Verweisen ins eigene Buch — im Artefakt 333 Außenlinks in der Marke
  gegen 240 eigene Kapitelverweise in Theme-Blau, dazu 99 in der Seitenleisten-Fußzeile,
  wo seit dem Vortag beide Farben nebeneinander standen. Die Regel heißt jetzt
  `a:is(.link, .hover-link):not(.button)`; der gepunktete Unterstrich bleibt dem
  Querverweis, er ist zusammen mit dem Pfeilsymbol der einzige Unterschied, der noch zu
  sehen ist.

  **Zwei Hover-Zustände lagen bei 3,68:1**, einer von uns und einer vom Theme. Unsere
  Regel mischte in beiden Modi 25 % Schwarz dazu — im Dunkelmodus wird das helle
  `--brand` damit zu einem mittleren Violett, und jeder Außenlink fiel beim Darüberfahren
  unter AA (dieselbe Falle wie beim PDF-Knopf tags zuvor). Der Hover geht jetzt vom
  Seitengrund weg: hell ins Dunkle, dunkel ins Helle. Das Blau des Themes für
  `hover-link` ist blue-500 und war auf Weiß ebenfalls 3,68:1; es fällt mit weg.

  **Dabei ein toter Selektor gefunden:** `nav.myst-toc a.active` traf nichts — eine Nav
  mit dieser Klasse gibt es im Theme nicht, die Leisten heißen `myst-primary-sidebar-toc`
  und `-topnav`. Die aktive Navigation, die `BRANDING.md` ausdrücklich zur Marke zählt,
  war deshalb seit einer Theme-Umbenennung blau. Sie hängt jetzt an
  `a.myst-toc-item.active` und gilt damit in der Desktop-Leiste wie im Handy-Menü; der
  Titel des offenen Teils (`text-blue-800` / `text-blue-200`) ist mitgenommen. Die Tönung
  der aktiven Zeile ist gemessen und nicht geraten: die blaue des Themes hebt sich 1,19:1
  (hell) und 2,0:1 (dunkel) von der Seite ab, die Marke auf ihr wäre dunkel 3,79:1
  gewesen. Neun Stufen durchgemessen, gewählt 12 % hell (1,18:1 Fläche, 4,87:1 Schrift)
  und 22 % dunkel (1,51:1 und 5,03:1) — 18 % hell wären 4,47:1 und damit unter AA.

  Nachgemessen am gebauten Stand, beide Modi, Kapitelseite und Landingpage: alle vier
  Linkarten 5,74:1 hell und 7,57:1 dunkel in Ruhe, 9,89:1 bzw. 9,49:1 im Hover; Knöpfe
  unverändert. Build ohne Warnung. **Was danach noch blau ist**, vollständig aufgezählt
  (jedes Element nach Text-, Rahmen- und Grundfarbe befragt): die Kopfzeile der
  Notiz/Info-Kästen samt dem Rahmen der zehn aufklappbaren, und der Hover der
  Vor/Zurück-Karten. Das erste ist ein **zweiter toter Selektor** — unsere
  Admonition-Regeln sprechen `> header` an, die Kopfzeile ist aber ein `div` (im
  aufklappbaren Kasten ein `summary`), und ein `<details>` ist kein `<aside>`. Damit ist
  die Kopffarbe aller fünf Familien nie angekommen, auch die HHU-Farben nicht: der Kopf
  einer „Ausprobieren"-Box trägt das Grün des Themes, der Rahmen darunter das HHU-Grün.
  Drei Kopfzeilen liegen unter AA (3,15:1 hell bei „Ausprobieren" und „Weiterlesen",
  3,45:1 dunkel bei Notiz). Nicht mitgemacht, weil es jeden der 57 Kästen in vier
  Farbfamilien ändert — notiert im Bericht, zu entscheiden.

- [x] **Wegweisung für den kalt Ankommenden**, 2026-11-16, §4.2–4.5 des SEO-Audits.
  Vier Punkte, drei davon neu: (a) Der Kopf über der Seiten-Outline heißt nicht mehr
  „Inhalt", sondern **„Auf dieser Seite"** — mobil stand die Abschnittsliste eines
  Kapitels genau dort, wo das Inhaltsverzeichnis des Buchs wäre (die Seitenleiste ist
  unter `lg` ausgeblendet), und hieß „INHALT". Der Text kommt nicht aus dem CSS, sondern
  aus dem Theme-Bündel; `_site/vendor/install_template.py` übersetzt ihn ohnehin. **Falle
  dabei:** das Skript hält sich an seinem Prüftext für erledigt, das zwischengespeicherte
  Template trug noch „Inhalt" — ohne einmal `_build/templates/site/myst/book-theme` zu
  löschen passiert nichts, und es meldet „Bedientext nicht gefunden". (b)
  `_site/sidebar_footer.md` war seit dem 2026-09-17 leer und trägt jetzt drei Zeilen:
  „Zum Anfang des Skripts", „Über dieses Skript", „Glossar · Übungsblätter"; auf dem
  Handy stehen sie im aufgeklappten Menü, `tools/trailing_slash.py` fasst sie mit an (63
  `href` je Lauf). Kein PDF-Link, das hängt schon im Herunterladen-Menü jeder Seite.
  (c) Auf der Startseite ein zweiter Knopf **„Hier anfangen: Was ist Deep Learning?"**
  vor dem PDF-Knopf. (d) „Übungsblätter" in der Anhang-Liste war schon am 2026-11-15
  erledigt (`9ae65b3`), nachgesehen statt abgehakt.

  **Der neue Knopf hat eine Unstimmigkeit sichtbar gemacht:** MyST schreibt an ein
  `{button}` mit Kapitel als Ziel `class="hover-link button"`, an eines mit externem oder
  absolutem Ziel `class="link button"` — unsere Knopfregel traf nur die zweite Form, der
  neue Knopf kam also blau gefüllt heraus, neben dem bewusst leisen PDF-Knopf. Die Regel
  heißt jetzt `main a.button`. Im selben Zug ein Fehler behoben, der seit dem 2026-11-04
  im PDF-Knopf steckte: der Hover-Zustand füllt mit `--brand`, und das ist im
  Dunkelmodus das helle Violett — weiße Schrift darauf sind 1,9:1. Jetzt dunkle Schrift,
  7,57:1. Gemessen: beide Knöpfe 5,74:1 hell und 7,57:1 dunkel, in Ruhe wie im Hover.
  HTML ohne Warnungen, PDF 148 Seiten, 0 LaTeX-Fehler, 0 fehlende Glyphen. **Nach dem
  Deploy** (#185812, 18 s nach Jobstart) in sechs Kombinationen aus Gerät, Modus und Seite
  nachgemessen: Outline-Kopf überall „AUF DIESER SEITE", Fußzeile auf dem Desktop
  222 × 212 px und im Handy-Menü 257 × 212 px, ihre vier Ziele mit Schrägstrich, beide
  Knöpfe leise und bei 5,74:1 bzw. 7,57:1. Offen notiert, nicht mitgemacht: Querverweise
  im Text sind blau statt violett — die §9-Regel trifft `a.link`, Kapitelverweise tragen
  `a.hover-link`.

- [x] **Drei unbenutzte Stylesheets laden nicht mehr mit**, 2026-11-16, §7.3 des
  SEO-Audits. Das Theme legte in jede der 33 Seiten `thebe-core.css` (87 kB roh,
  12,5 kB brotli), `font-awesome.css` (37/5,9) und `mpl_widget.css` (911 B) — alle drei
  für Jupyter-Ausgaben, und dieses Buch hat keine (kein Ausgabeknoten, keine
  Notebook-Seite, keine `myst-jp`-Klasse, kein `vnd.jupyter.widget-view`; im Browser
  gegengeprüft, null Anfragen für `thebe-core.min.js` auf acht Seiten). Weg sind damit
  19,3 kB über die Leitung und **drei rendernde Anfragen** je Seitenaufruf; das Audit hatte
  „vier Stylesheets, etwa 14 kB, ein bis zwei Requests" geschätzt, beides ist jetzt
  gemessen und berichtigt. `tools/dead_css.py` nimmt die `<link>` aus dem Markup **und**
  die Einträge aus dem `links()`-Array des Wurzel-Chunks (nur Markup hieße: die Hydration
  hängt sie wieder an), läuft **vor** `vendor_assets.py`, und der vendoriert seitdem nur
  noch KaTeX — Font Awesome und jupyter-matplotlib sind samt Schrift aus `_site/vendor/`
  heraus (144 kB). Der Schritt scheitert laut in beide Richtungen: wenn das Theme sein
  Array umbaut, und wenn eine Seite ausführbar wird (Negativtest: Marker eingesetzt,
  Abbruch mit Pfad und Anweisung, die Blätter zurückzuholen).

  **Gemessen wurde per Ablation, nicht per Klassen-Grep** — ein Blatt kann über
  CSS-Variablen wirken, die ein anderes benutzt, und genau das tat thebe-core:
  `tt,code,kbd,samp,pre{…font-size:13px;line-height:1.3077}`, von dem die Zeilenhöhe
  **jedes Codeblocks im Buch** abhing, während unser Blatt dort nur die Schrift setzt.
  Die ersten fünf abgetasteten Seiten hatten zufällig keinen langen Codeblock und meldeten
  „verschiebt nichts"; der Vergleich zweier lokal ausgelieferter Artefakte über alle 33
  Seiten zeigte +219 px auf `/autograd-berechnungsgraph/`, +144 px auf `/autoencoder/`,
  +123 px auf `/faltung-cnn/`, +138 px auf `/llms-benutzen/`, +132 px auf
  `/logistische-regression/` — über alle 33 Seiten 12.339 verschobene Elemente, bei
  Rauschboden 0 (dieselbe Messung A gegen A, also dieselbe Variante zweimal geladen).
  Deshalb stehen die alten Werte jetzt in `_site/custom-style.css`, ohne `.math-display`.
  Danach unterscheiden sich die beiden Artefakte auf jeder Seite in genau **zwei**
  Elementen:
  zwei weggeclippte `span.sr-only`, deren Rahmenfarbe bei Rahmenbreite 0 wechselt (das ist
  Font Awesomes einzige greifende Regel) — 66 Abweichungen auf 33 Seiten hell, 64 auf 32
  Seiten dunkel; die Landingpage im Dunkelmodus ist nicht vergleichbar, weil dort die
  Gliederung je nach Lauf schon gemountet ist oder noch nicht (393 oder 416 Elemente,
  in beiden Varianten). Die Stylesheet-Anfragen je Seitenaufruf gehen von 6 auf 3,
  entpackt von 332.477 B auf 207.073 B. Der Pixelvergleich der Vollbilder war davor
  630 von 3,5 bis 10,6 Millionen Pixeln, ausschließlich im Rechteck
  (974,17)–(1054,47) — das Tastenabzeichen der Suchzeile.

  **Der erste Deploy ist an der eigenen Nachbedingung gescheitert** (#185807): im
  Artefakt liegen 34 HTML-Dateien, weil `pages` die Google-Verifikationsdatei dazukopiert,
  und „in allen Seiten oder in keiner" schlug an. Das Skript zählt jetzt wie die
  Geschwister über `index.html`; die Prüfkopie enthält seitdem auch diesen Schritt.
  Ausgeliefert wurde dabei nichts Halbes — die Seite blieb auf dem vorigen Stand. Der
  zweite Lauf (#185808) ist durch, und die ausgelieferte Seite ist auf drei Ebenen
  nachgemessen: 33 von 33 Seiten binden genau drei Stylesheets ein und keines der toten,
  der Wurzel-Chunk trägt nur noch `app-*.css`, die zwei vendorierten Pfade antworten 404,
  und im Browser stehen Inline-Code (14 px / 18,3078 px) und Tastenabzeichen
  (13 px / 17,0001 px) auf denselben Werten wie vorher.

  Drei Doku-Stellen waren dabei falsch und sind berichtigt: `thebe_gate.py` behauptete,
  `head_meta.py` entferne das Stylesheet in seinem „Abschnitt 5" (es tut es nicht, und den
  Abschnitt gibt es nicht) und `computable` sei auf achtzehn Notebook-Seiten wahr (das kam
  mit dem Port aus dem Schwesterbuch; hier sind es 0 von 33); `vendor_assets.py` und
  `PROVENANCE.txt` behaupteten, die Herkunftsdatei werde mitveröffentlicht (nur die
  Unterbäume mit ihrer `LICENSE` werden es).

- [x] **Dunkelmodus: die Markenfarbe folgt dem Schalter**, 2026-11-16, §9 des SEO-Audits.
  `_site/custom-style.css` schaltete `--brand` nur über `@media (prefers-color-scheme:
  dark)`. Das Theme schaltet aber über die Klasse `dark` an `<html>` (104 solche Regeln
  auf einer Kapitelseite, **keine** Media-Query); unsere Zeile war die einzige
  `prefers-color-scheme`-Regel der ganzen Seite. Folge: bei OS hell und Seite dunkel
  blieb die Marke auf `#6f59a6` — 13 Textstellen unter AA (Inhaltslinks und `em` im
  Literaturverzeichnis 3,04:1, Fußzeile 3,51:1). Dazu hatten die Inline-Code-Chips keine
  Dunkelvariante: Fläche `#efebff` mit 14,99:1 gegen die dunkle Seite, Text darauf
  3,50:1. Jetzt `.dark { --brand: var(--brand-dark) }` und eine Chip-Dunkelvariante mit
  22 % Marke auf durchscheinendem Grund: Chip `#3c3646`, Text `#b39ef2`, 5,03:1 und
  1,51:1 zur Seite. Die Media-Query ist **ganz** entfallen, nicht nur geschützt: ohne
  JavaScript setzt niemand die Klasse und das Theme rendert hell, ein Rückfall auf die
  OS-Vorliebe hätte den dunklen Akzent auf die helle Seite gesetzt. Nachgewiesen mit dem
  echten Schalter — `localStorage["myst:theme"]` vor dem Laden setzen, das blockierende
  Inline-Skript im Kopf hängt die Klasse an — und die Kaskade an einer Testseite über
  sechs Kombinationen aus OS-Vorliebe und Klasse.

- [x] **Stabiler Dateiname für die Vorschaukarte**, 2026-11-16, mit
  `tools/stable_card.py` im `pages`-Job (nach `llms_txt.py`, vor `image_dims.py`). MyST
  benennt kopierte Dateien in `hashAndCopyStaticFile` nach `md5(absoluter Pfad + mtime +
  size)`, nicht nach dem Inhalt — nachgelesen im ausgelieferten `myst.cjs` und mit `node`
  nachgerechnet, bis auf den Hash genau. Der Checkout stempelt die Datei bei den meisten
  Läufen neu, also wechselte die URL (gemessen: bei fünf aufeinanderfolgenden Pipelines
  viermal), und die vorige antwortete 404. Getauscht wird nur der **Dateiname**, nicht die
  URL, deshalb bleibt absolut absolut und der Basispfad unberührt; die Datei liegt unter
  `build/`, weil `hydration.py` nur dort wurzelrelative Kartenangaben absolut macht. Die
  gehashte Datei bleibt liegen (42 kB), damit auch die URL dieses Laufs weiter 200 gibt.
  Nachgemessen: volle Kette über eine Kopie von `_build/html` (188 Verweise in 35 Dateien,
  alle Prüfungen grün) und im Browser 4 von 4 Seiten mit stabilem, absolutem `og:image`
  nach der Hydration. Der erste Deploy damit (#185761) stempelte selbst neu — der gehashte
  Name war `f425a4d6…`, die der zwei Vorläufe antworten jetzt 404 —, der Tausch war also
  kein Leerlauf. Mit #185768 ist es über zwei Läufe gezeigt: der gehashte Name wechselte
  wieder (`f425a4d6…` → `fc0bf35b…`) und seine URL antwortet 404, während
  `/build/social-card.png` vor und nach dem Deploy 200 gab — die Eigenschaft, die `--check`
  grundsätzlich nicht sehen kann.
- [x] **Bing Webmaster Tools**, 2026-11-03, von Konrad in seinem Konto eingerichtet.
  Im Repo liegt dafür keine Bestätigungsdatei und kein `msvalidate`-Tag;
  wer die Bestätigung über eine Datei umstellen will, legt sie unter `_site/` ab und kopiert sie
  im `pages`-Job nach `public/`, **vor** `precompress.py`.
- [x] **Autor-`sameAs` um Wikidata, GND und VIAF ergänzt**, 2026-11-03, in
  `tools/structured-data.json` aller vier Skripten-Repos (ds-skript, ds-en, eipy, eidl) im
  selben Wortlaut, direkt hinter ORCID; 8 auf 11 Einträge. Gegen Wikidata geprüft:
  Q102659059 nennt dieselbe ORCID, GND 1122356269 und VIAF 3141148269690605230001.
  konradvoelkel.com bewusst nicht (Entscheidung Konrad): dort entsteht `sameAs` aus der
  sichtbaren Linkzeile der Startseite.
- [x] **Impressum und Datenschutz in der Fußzeile**, 2026-11-03 (Entscheidung Konrad: das
  der HHU, nicht das von konradvoelkel.com). `_site/footer.md` als `site.parts.footer` in
  `myst.yml`, auf allen 32 Seiten unter dem Artikel; verlinkt `hhu.de/impressum` und
  `hhu.de/datenschutzerklaerung`. Vorher hatte keine Seite einen Impressum-Link.
- [x] **Suchknopf, doppelte Überschriften, `llms.txt`**, 2026-11-03, aus der Nachmessung des
  SEO-Audits. (1) Der Suchknopf trug sein Wort in einem Span, der unter `sm` verborgen ist,
  und hatte mobil keinen zugänglichen Namen; `install_template.py` setzt jetzt
  `aria-label="Suche"` (und übersetzt das unsichtbare „Downloads“). (2) Vier Kapitel
  wiederholten ihren Titel als erstes `##`: in 03 und 13 umbenannt („Die Lernregel“, „Das
  Approximationstheorem“), weil danach weitere `##` folgen; in 18 und 19 gestrichen und die
  Abschnitte eine Ebene angehoben. `README.md` heißt nur noch „Über dieses Skript“, ohne
  `# Einführung in Deep Learning` darüber. Das PDF wird dadurch eine Seite länger (135 auf
  136, gegen den unveränderten Baum gemessen). (3) `tools/llms_txt.py`, Port aus ds-skript:
  Markdown je Seite, `rel="alternate"` im Kopf, `llms.txt` und `llms-full.txt`; anders als
  dort mit Slugs aus `config.json`, Schwesterskripten aus `sibling-works.json` und relativen
  Kapitelverweisen auf die Seitenadresse umgeschrieben. Nebenbei: `check_pdf_build.py --pdf`
  scheiterte an einem relativen Pfad.
- [x] **Nichts mehr breiter als der Bildschirm**, 2026-11-03, `_site/custom-style.css`. Vier Ursachen,
  alle im Theme, alle gemessen: der Kopf (linker Block `shrink-0`, Titel `w-fit`; bei 375 px 44 px,
  bei 640 px 84 px zu breit, eipy hat denselben Fehler), die Vor/Zurück-Links (`flex-1`, aber nicht
  schmaler als „Backpropagation“), die unsichtbare MathML-Kopie von KaTeX in Tabellen (absolut
  positioniert, von der Scroll-Hülle nicht gehalten) und das unsichtbare Ankerzeichen „¶“ hinter
  Überschriften, die am Rand enden. Alle 32 Seiten in acht Breiten von 320 bis 1024 px nachgemessen,
  im Browser mit Overlay-Scrollleiste (in einem iframe verfälscht die 15-px-Leiste das Ergebnis).
  Übrig waren zwei Inline-Formeln in Kapitel 13 (57 px bei 320); am selben Tag als abgesetzte
  Formeln ohne Nummer gesetzt (`{math}` mit `:enumerated: false`, damit die (1) und (2) des Kapitels
  bleiben). PDF unverändert 135 Seiten, 0 Fehler, 5 überlange Zeilen.
- [x] **Startseite als Einstieg**, 2026-11-03. `index.md` war ein Satz, ein PDF-Link und ein
  Hinweis-Kasten mit englischem Titel; keine H1, und als einziger interner Link `/readme` (die
  Seitenleiste steht nicht im ausgelieferten HTML, ein Crawler ohne JavaScript fand die Kapitel nur
  über die Vor/Zurück-Kette). Jetzt: Titel gleich dem Projekttitel (gemessen: `<title>` und
  `og:site_name` bleiben „Einführung in Deep Learning“), zwei Absätze zu Inhalt und Voraussetzungen,
  Kontakt über die Issues des GitHub-Spiegels, und eine Kapitelliste nach Teilen mit relativen
  Links, 31 interne Links statt 2. Die Beschreibung der Seite bleibt die des Buchs.
- [x] **Eine eigene Beschreibung je Seite**, 2026-11-03. Alle 32 Seiten trugen die Beschreibung des
  Projekts (Meta-Description, og:description, `description` im JSON-LD je Kapitel); jetzt hat jede
  Seite außer der Landingpage ein `description:` im Frontmatter, 141 bis 155 Zeichen, mit den
  Suchbegriffen des Kapitels (jeder genannte Begriff gegen den Kapiteltext geprüft).
  `check_doku.py` meldet eine fehlende, doppelte, zu lange oder zu kurze.
- [x] **Auslieferung auf den Stand der Geschwister**, 2026-11-03, nach einem SEO-Audit (Score 75)
  und dem Vergleich mit ds-skript, ds-en und eipy. Sieben Ports, je ein Commit, jeder lokal am
  nachgebauten `pages`-Job und im Browser gegen das Artefakt geprüft: Vorkompression
  (`precompress.py`, gzip 77 %, brotli 83 %), `loading="lazy"` vor den schließenden Schrägstrich
  (derselbe Fehler war in ds-skript am 2026-10-29 behoben), Schriften und Theme-Stylesheets von
  hier (`vendor_assets.py`, `check_css_assets.py`, `_site/fonts/`; vorher Google Fonts, jsdelivr,
  cdnjs), Bildmaße und Gliederungsplatz (`image_dims.py`, `outline_reserve.py`; CLS mobil auf
  `/gradientenabstieg/` live 0,2546, lokal 0), `<lastmod>` und `article:modified_time`
  (`freshness.py`), Kapitellinks mit Schrägstrich (`trailing_slash.py`, 442 hrefs), thebe-core nur
  wo rechenbar (`thebe_gate.py` aus ds-en; die Audit-Empfehlung „`jupyter: true` entfernen“
  hätte es nicht abgestellt). Zwei Abweichungen von ds-skript, beide gemessen: Die Hydration
  gelingt hier, also kein `hydration.py`; und ein Kapitelklick lädt das ganze Dokument neu.
  **Berichtigung vom 2026-11-15: der erste Teil war falsch.** Die Hydration scheitert hier
  ebenfalls (React #418 *und* #423) und ersetzt `documentElement` mitsamt `<head>`; die
  Messung vom 2026-11-03 hat das übersehen, weil sie das Artefakt ansah und nicht den
  gerenderten DOM. `tools/hydration.py` gibt es seitdem auch hier, mit einem Observer auf
  `document` statt auf `document.head`. Messwerte: `seo-audit-2026-11-15.md` §1. Die
  CLS-Zahl zwei Zeilen höher (live 0,2546 gegen lokal 0) ist dieselbe Ursache: Das
  `<style id="gliederungsplatz">` fiel bei der Hydration weg.
  Ersetzt die drei offenen Punkte `freshness.py`, `vendor_assets.py` und „Bildmaße und
  Gliederungsreservierung“ aus `TODO.md`.
- [x] **Abbildungen hingen am System-Python** (2026-10-14). `make_figures.py` lief laut eigenem
  Skriptkopf gegen das System-Python; dessen matplotlib (3.10.9) war eine andere Fassung als die
  in `uv.lock` angeheftete (3.11.2), und ein *unveränderter* Komplettlauf schrieb Abbildungen neu,
  an denen niemand etwas getan hatte — die echte Änderung war vom Fassungsrauschen nicht mehr zu
  trennen. Behoben mit einer Abhängigkeitsgruppe `figures` in `pyproject.toml` (ohne torch, 18
  Pakete) und `matplotlib>=3.11.2,<3.12` auch in den Hauptabhängigkeiten. Aufruf jetzt
  `uv run --only-group figures devnotes/make_figures.py`. Einmalige Neubasierung aller PNGs
  unter der angehefteten Fassung; Gegenprobe: zwei Läufe hintereinander sind byte-gleich.
  (Es waren 29 von 36 — der Lauf brach damals an einem veralteten Pfad ab und erreichte die
  letzten fünf nicht, siehe den Eintrag vom 2026-10-16.)
  Gefunden beim Beschriftungsfehler der GMM-Abbildung (Achse „Pixelwert“, die von −0,5 bis 1,5 lief).
- [x] **Die Seitenzahl-Abweichung ist erklärt, nicht verschwunden** (2026-10-16). Am 2026-10-14
  stand hier, sie sei „von selbst“ weg (lokal wie live 113, Debian habe bei texlive nachgezogen).
  Das war falsch, und `check_doku.py` hat es am Tag darauf gemeldet: Lokal sind es wieder 112.
  Nachgemessen in einem `git worktree` mit eigener `.venv` — derselbe Baum baut mit mystmd 1.10.1
  wie mit 1.11.0 112 Seiten, und auch der Baum vom 2026-10-02, der am 14.10. mit 113 gemessen
  wurde, baut heute 112. Die Ursache ist nicht der Debian-Stand: Diese Maschine benutzt Debians
  texlive überhaupt nicht, sondern eine eigene TeX-Live-2024-Installation unter
  `/usr/local/texlive/2024` (unangetastet seit 2024-06-08, `texlive-latex-extra` steht auf `rc`)
  mit **minted v2.9**, während das Image Debian trixies **minted v3** benutzt. `breaklines` bricht
  dort anders; sichtbar als ein Codeblock der Trainingsschleife auf Seite 28. Die Abweichung
  bleibt also bestehen und ist dokumentiert statt offen: `../CLAUDE.md`, PLAYBOOK §3.8m,
  Messwerte in `build-log-2026-10-15.md`. Was am 14.10. zu der 113 geführt hat, ließ sich nicht
  rekonstruieren — festgehalten ist, was reproduzierbar ist.
- [x] **Abhängigkeiten angehoben** (2026-10-15): mystmd 1.10.1 auf 1.11.0 an **beiden**
  Anheftungen (dev-Gruppe und Dockerfile), dazu numpy, torch, transformers, huggingface-hub 2.x
  und 47 weitere Pakete im Lock. Gleiche Quelle, neue Toolchain, nichts verschoben; die drei
  Patchstellen von `patch_myst_tex.py` gibt es in 1.11.0 noch. Nach dem Push geprüft, dass das
  Image wirklich neu gebaut wurde: `myst.xref.json` der veröffentlichten Seite meldet 1.11.0.
  Protokoll: `build-log-2026-10-15.md`.
- [x] **`make_figures.py` lief nur bis Abbildung 29 von 36** (2026-10-16). `SRC` zeigte auf
  `from_2025/slides` neben dem Buch — ein Ordner aus der Zeit vor den Jahresordnern, der nicht
  mehr existiert. Weil `vl10_asml_convolutions` alphabetisch die dreißigste Abbildung ist, brach
  der Lauf dort mit einem `FileNotFoundError` ab und erreichte die letzten fünf nie; aufgefallen
  ist es erst bei der Gegenprobe zum Upgrade. Jetzt sucht das Skript den Ordner unter beiden
  Namen (`eidl-25/slides` zuerst), liest die Kurstabelle aus dem versionierten
  `notebooks/ASML.csv` statt aus Sciebo (byte-gleich geprüft) und läuft bei fehlendem Material
  **weiter**, nennt am Ende, was fehlte, und endet trotzdem mit Exit 1 — eine Fremddatei
  verschluckt nicht mehr die Abbildungen danach. Gegenprobe: voller Lauf, 36 Abbildungen und
  6 Kopien, `git status images/` leer.
- [x] **`make_figures.py` ist ruff-sauber** (2026-10-16): der ungenutzte `Rectangle`-Import, die
  ungenutzte Rückgabe von `draw_layers` (der andere Aufrufer verwirft sie auch), drei
  `dict()`-Aufrufe als Literale, und das x-Bit gesetzt, weil die Shebang-Zeile es behauptete.
  Gegenprobe: voller Lauf, `git status images/` leer — keine Abbildung ändert sich dadurch.
  **Nicht** `ruff format` laufen lassen: Das ist in diesem Repo keine Konvention (alle zwölf
  Skripte in `devnotes/` würden umgeschrieben, hier allein 474 Zeilen), und eine einzelne
  formatierte Datei macht die Sammlung uneinheitlicher, nicht einheitlicher. Offen bleiben
  dieselben `EXE001` in fünf Geschwisterskripten und ein Dutzend Befunde anderer Klassen,
  siehe `TODO.md`.
- [x] **Der verwaiste Worktree ist weg** (2026-10-16). `.claude/worktrees/silly-archimedes-470c08`
  stand seit dem 2026-10-02 auf `c7db5c4` (detached), 75 MB. Nachgesehen, bevor er gelöscht wurde:
  nichts Geändertes, nichts Unversioniertes, HEAD und Branch `claude/silly-archimedes-470c08`
  vollständig in `main`; an Eigenem lagen dort nur Artefakte — eine `.venv`, `__pycache__` und
  die Beamer-Ausgaben von VL 01 (23 Seiten, Stand 2026-09-30, inzwischen 25) und VL 03, deren
  `.tex` seither um 523 Zeilen weiter ist. Der Branch war merged und ist mit entfernt; zurück
  holen ließe er sich mit `git branch claude/silly-archimedes-470c08 c7db5c4`.
- [x] **`scipy` steht in den Hauptabhängigkeiten** (2026-10-16). Das CNN-Kapitel schreibt
  `from scipy.signal import convolve`; scipy kam nur als Abhängigkeit von gensim und
  scikit-learn mit, in der Gruppe `figures` stand es seit dem 2026-10-14. Jetzt
  `scipy>=1.18,<2` mit Kommentar auf das Kapitel — dieselbe Form wie bei `sacremoses`. An der
  Auflösung ändert sich nichts (1.18.1 war schon installiert).
- [x] GitLab Pages auf „Everyone“ (Konrad, 2026-09-20); aktiv seit dem nächsten Pages-Deploy, geprüft 2026-09-21
  (`curl` → 200, PDF unter `/eidl-skript.pdf` erreichbar).
- [x] PDF-Export in der CI wie bei DS-/EiPy-Skript (2026-09-20): Job `build-pdf` mit `allow_failure`, PDF landet
  unter `public/eidl-skript.pdf` und ist auf `index.md` verlinkt. Dafür TeX Live ins CI-Image und ein eigenes
  Template `templates/tex/eidl-skript/` (plain_latex + amssymb, caption, babel ngerman, A4, HHU-Linkfarbe,
  DejaVu Sans Mono, Kapitel auf neuer Seite). Grund: `plain_latex` ignoriert die `preamble`-Option in `myst.yml`
  stillschweigend, deshalb waren `\mathbb` & Co. bisher undefiniert (248 LaTeX-Fehler, die latexmk durchwinkte).
  Jetzt 0 Fehler, 135 Seiten (A4). Ohne Docker lokal weiterhin `uv run --only-group dev myst build --pdf`.
- [x] **Template-Abgleich mit EiPy — abgeschlossen 2026-09-27.** Beide Bücher haben am selben Tag dasselbe Template
  weiterentwickelt und sind jetzt fast deckungsgleich; der gemeinsame Block steht als Referenz in
  `~/files/work/hhu/PLAYBOOK.md` §3.8i (mit Tabelle, wer was beigesteuert hat). **Von eidl stammen**
  `amssymb`, `caption`, `geometry`/A4 und `\pretocmd{\section}{\clearpage}` — EiPy hat sie übernommen,
  A4 hat dort 447 auf 319 Seiten und 188 auf 67 überlange Zeilen gebracht. Offen sind noch zwei
  Kleinigkeiten in die andere Richtung:
  - ~~`microtype`~~ **erledigt 2026-09-27**, zusammen mit `shorthands=off` an babel. Dabei fiel auf, dass
    der gemeinsame Block bei uns **hinter** `datetime` stand: Auf der Titelseite stand deshalb
    „Saturday 26. September, 2026“. Block nach vorn geschoben, jetzt „27. September 2026“.
  - ~~`Scale=0.872` statt `MatchLowercase`~~ **erledigt 2026-09-27.** Der Faktor ist gerechnet:
    Zeichenvorschub lmmono10 0,5250 em gegen DejaVu 0,60205 em, 0,5250/0,60205 = 0,872. Damit sind die
    Zeichenbreiten identisch, und ein Schriftwechsel ändert keinen einzigen Zeilenumbruch. Nachrechnen
    mit fontTools, wenn die Schrift wechselt.
  - ~~Option `preamble` im eigenen Template deklarieren~~ **erledigt 2026-09-27.** Markenfarbe,
    PDF-Metadaten und `\setminted` stehen jetzt in `options.preamble` in der `myst.yml`, die Option ist
    in `template.yml` deklariert (undeklarierte verwirft jtex kommentarlos). Der Template-Block ist damit
    zwischen den Büchern kopierbar.
- [x] **Emoji im PDF geprüft (2026-09-27).** EiPy hatte 58 Emoji aus `rich`/`textual`- und black-Ausgaben, für
  die keine Schrift im Image eine Glyphe hat; sie fehlten im PDF ersatzlos. Lösung dort: `ucharclasses` +
  `fonts-symbola` (Playbook §3.8b). Ob eidl betroffen ist, sagt der eigene Prüfer — `check_pdf_build.py`
  zählt fehlende Glyphen bereits mit. **Gemessen 2026-09-27: 0 fehlende Glyphen**, lokal und im CI-Image —
  dieses Buch zeigt keine Werkzeugausgaben mit Rahmenzeichen oder Emoji. Hier ist nichts zu tun; der Prüfer
  läuft mit `--max-missing-glyphs 0` weiter und meldet es, falls doch einmal eines dazukommt.
- [x] **Überlange Zeilen: 21 → 9** (2026-09-27). `\usepackage[htt]{hyphenat}` erlaubt Trennung in
  Schreibmaschinenschrift im Fließtext (`torch.backends.mps.is_available()`), dazu 3 em `emergencystretch`
  für die Zeilen, die gar keine Trennstelle haben. Gemessen: ohne beides 17/15 (überlang/zu locker),
  mit 1,5 em 14/15, mit 3 em **9/19** — eine zu lockere Zeile bleibt im Satzspiegel, eine überlange nicht.
- [x] **apt angeheftet** (2026-09-27): `ARG DEBIAN_SNAPSHOT=20260927T000000Z`, die `debian.sources` zeigen
  auf `snapshot.debian.org`, dazu `Acquire::Check-Valid-Until "false"` (ein Snapshot-Release ist
  definitionsgemäß abgelaufen; die Signaturprüfung bleibt). Damit ist der ganze Bau angeheftet — Basis-Image
  per Digest, Debian-Pakete per Zeitstempel, mystmd per Version. Gemessen: vollständiger Bau ohne Cache
  **1 min 29 s**, snapshot.debian.org war nicht der Flaschenhals. Die installierten Versionen stehen als
  Kommentar im Dockerfile; Anheben heißt: Zeitstempel setzen, Image bauen, PDF im Container prüfen, committen.

## Nach Datum

### 2026-10-15/16 (Abhängigkeits-Upgrade)

Auslöser: „Ich denke, wir können mystmd und numpy und ggf. noch mehr updaten.“ Protokoll mit
allen Messwerten: `build-log-2026-10-15.md`. Der Ertrag war nicht das Upgrade — das war
unauffällig —, sondern was beim Prüfen auffiel: eine falsche Erklärung der Seitenzahl-Abweichung
(§3.8m im Playbook), ein Abbildungslauf, der seit der Umbenennung der Jahresordner fünf
Abbildungen nie erreichte, und ein `scipy`, das das Buch benutzt und das Projekt nicht
deklarierte.

### 2026-10-02 (VL-1-Durchsicht vor der ersten Sitzung)

Auslöser: „Sieh die Folien für die erste Sitzung durch.“ Befunde und Umsetzung in
`folien-review-vl01-2026-10-02.md`; die Liste oben unter „Beamer-Folien“ fasst sie zusammen. Zwei
Befunde waren keine Folienfrage: die Umfrage-Ansage gegen das ILIAS-Fenster, und der fehlende
Validation-Split im Kapitel, auf den das Glossar schon verwies. Abends VL 2 nach derselben
Prüfliste (`folien-review-vl02-2026-10-02.md`); der Befund, der über das Deck hinausging, war die
Notation der Neuron-Abbildung (σ statt τ) aus `make_figures.py`.

### 2026-09-27, nachts (Playbook-Durchgang)

Auslöser: Durchsicht von `~/Sciebo/hhu/PLAYBOOK.md` gegen dieses Repo. Protokoll mit Messwerten:
`devnotes/build-log-2026-09-27.md`.

- [x] **Übungsblatt 0 repariert.** Sechs `::: proof` (Pandoc-Stil ohne geschweifte Klammern) waren für MyST
  **Codeblöcke**: Die Beweise standen als roher Markdown-Quelltext im Buch, in HTML wie PDF. Dazu eine
  Schachtelung gleich tiefer `:::`, die eine `##`-Überschrift („Lineare Algebra: Länge“) und eine ganze
  Definition in einen Codeblock verschluckt hat. Jetzt flach, mit deutschen Titeln („Beweis“,
  „Beweisaufgabe“) statt des Konversions-Artefakts „proof“.
- [x] **Übungsblatt 10 repariert.** Fünf Pandoc-Gitter-Tabellen, die die Konversion von 2025 nicht mitgenommen
  hat: drei standen als Fließtext-Wüste im Buch, zwei als Codeblock. Jetzt echte Markdown-Tabellen — auch die
  beiden leeren zum Ausfüllen. Nebenlehre: `a)` ist in CommonMark **kein** Listenmarker, alles vier Leerzeichen
  darunter wird ein Codeblock.
- [x] **Übungsblatt 4**: eingerückter Pseudocode-Block ohne Sprache → Fence mit Sprache `python`.
- [x] **`code_style: minted` wieder an** (am 2026-09-20 entfernt, weil der PDF-Bau brach). Die Ursache war eine
  andere als damals vermutet: drei Codeblöcke **ohne Sprache** ergeben `\begin{minted}[breaklines]{}`, woran
  minted mit „Missing Pygments output“ abbricht. Die drei sind oben repariert, seither 0 Fehler. Dafür braucht
  es im Image den `latexminted`-Helfer von Debian (nicht den aus PyPI!) mit festem Shebang — im Dockerfile
  ausführlich begründet, mit `latexminted --version` als Selbsttest beim Image-Bau.
- [x] **mystmd-Bindestrich-Fehler behoben** (Playbook §3.8g), `devnotes/patch_myst_tex.py`. mystmd escaped
  Codeblöcke als Mathematik und setzte vor jeden Bindestrich ein Leerzeichen: 49 Stellen in 18 Kapiteln, aus
  `nvidia-smi` wurde `nvidia -smi`, aus `--index-url` wurde `- -index -url`. Betrifft `verbatim` genauso wie
  `minted` — die Stelle sitzt im gemeinsamen `code`-Handler. Der PDF-Prüfer hat jetzt zwei `--expect`-Proben
  darauf.
- [x] **`build-pdf` prüft das PDF wirklich** (`devnotes/check_pdf_build.py` aus EiPy): Fehler im
  `-file-line-error`-Format, Abbruch wegen Fehlerflut, fehlende Glyphen, Seitenzahl, Stichproben aus den letzten
  Kapiteln und das MyST-Protokoll auf verschluckte Knoten. Dafür `poppler-utils` ins Image.
- [x] **Site-Template mitgeliefert** (`_site/vendor/`, 13 MB, `@myst-theme/book` 1.3.1 — dieselbe Version, die
  bisher bei jedem Build von GitHub kam, das Aussehen ändert sich also nicht). Playbook §3.4.
- [x] **CI nachgezogen** (Playbook §3.3): Basis-Image per Digest angeheftet, `.dockerignore` als Allowlist,
  `when: never` außerhalb des Default-Branch, Kurz-SHA als zweiter Tag, kaniko-Layer-Cache,
  `devnotes/patch_myst_tex.py` in `changes`, `retry` nur für Runner-Probleme. Dazu
  `devnotes/check_ci_yaml.py` (und `pyyaml` in der dev-Gruppe), weil eine kaputte `.gitlab-ci.yml` sich nicht
  selbst prüfen kann.
- [x] **`downloads:` in `myst.yml`** — das PDF war im `pages`-Job schon dabei, aber im Buch nicht verlinkt.
- [x] **`CLAUDE.md` angelegt**, mit Zeiger aufs Playbook und einem Abschnitt „Markup — die Fallen dieses Repos“,
  in dem die vier Konversions-Artefakte von oben als Regeln stehen.
- [x] **`?“` wurde im PDF zu `?¿`** (von Konrad im PDF gesehen, Seite 54: „Geht das mit neuronalen
  Netzen¿‘). Ursache: MyST schreibt das schließende deutsche Anführungszeichen als zwei Accent-graves,
  und XeLaTeX bildet daraus zusammen mit dem vorangehenden `?` die TeX-Ligatur `¿`. Neun Stellen im Buch.
  `patch_myst_tex.py` klammert die Ersetzung jetzt ein; im PDF 0 Treffer. **Geschwister gegengeprüft
  (nur gelesen, nichts geschrieben):** eipy ist sauber — 0 Treffer im lokalen wie im veröffentlichten PDF,
  die einzige `?“`-Stelle im Repo steht in `devnotes/` und damit nicht im TOC. **ds-skript hat 7 Treffer**
  im veröffentlichten PDF; das ist ein Jupyter Book, also ein anderer Weg zum selben Zeichen. Notiert im
  Playbook, hier nichts zu tun.
- [x] **76 Überschriften standen hinter ihrem eigenen Abschnitt.** `##` wird zu `\paragraph`, und das ist
  in `article` ein run-in-Titel: Folgt eine Merkbox oder ein Codeblock statt eines Absatzes, wandert der
  Titel bis zum nächsten echten Absatz. Am deutlichsten in Blatt 0, wo „Lineare Algebra: Länge“ unter dem
  Länge-Abschnitt stand. `\paragraph` und `\subparagraph` sind im Template jetzt Überschriften auf
  eigener Zeile (vier Zeilen im `\makeatletter`-Block, einzeln rückgängig zu machen). Das ändert das
  Schriftbild aller 979 Zwischenüberschriften — **wenn das nicht gefällt, ist es eine Zeile Arbeit.**
  137 statt 136 Seiten.
- [x] **Template aufgeteilt** (PLAYBOOK §3.8i): Im `template.tex` steht nur noch, was für jedes
  deutschsprachige Skript der Familie gilt; Markenfarbe, PDF-Metadaten und `\setminted` sind in
  `options.preamble` in der `myst.yml` gewandert, die Option ist in `template.yml` deklariert. Dazu
  `\setmonofont{DejaVu Sans Mono}[Scale=0.872]` statt `MatchLowercase` — der Faktor ist aus den
  Zeichenvorschüben gerechnet (lmmono10 0,5250 em zu DejaVu 0,60205 em) und passt die *Breite* an
  statt der x-Höhe. Dazu die Lesezeichen-Einstellungen von hyperref (`bookmarksnumbered`, `breaklinks`).
- [x] Gegenprobe im **echten CI-Image** (lokal mit Docker gebaut, 1,13 GB): `myst build --pdf` plus Prüfer
  laufen durch — 137 Seiten, 0 LaTeX-Fehler, 0 fehlende Glyphen.

### 2026-09-20, zweite Runde (aus der TODO-Liste selbst erledigt)

- [x] `index.md`: Hinweisbox – seit 2026-09-20 abends nur noch die Bitte um Fehlermeldungen (Konrad), kein
  Entwurfs-Disclaimer mehr.
- [x] Alle neun `<!-- TODO Abbildung -->`-Marker aufgelöst: Hugging-Face-Tasks als Tabelle (04); Denoising-AE-Bilder
  aus der Musterlösung 2025 nach `images/vl08-*.png` (14); Faltungsmatrix-Abbildung selbst erzeugt aus
  `notebooks/pallino.jpg` (`images/vl10-faltungsmatrix.png`, 20); CycleGAN, StyleGAN, Transformer Fig. 1, Hubel &
  Wiesel, GRU/LSTM als Links (22, 19, 20, 18). Der Loss-Landscape-Marker war schon beim Split von 08 weg.
- [x] Lehrbuchverweise: „Weiterlesen“-Box (Prince *UDL*, Deisenroth *MML*) am Ende von 17 Kapiteln.
- [x] Glossar zur Klausurvorbereitung (`glossar.md`, TOC-Abschnitt „Anhang“, Link in `README.md`): alle Begriffe aus
  `klausur-abdeckung.md` in ein bis drei Sätzen mit Kapitel-Link.
- [x] „Rezept: ein Anwendungskonzept schreiben“ als Abschnitt am Ende von „Anwendungsbeispiele“ (24), sechs Punkte.
- [x] Blätter 7 bis 10 geprüft: nur Blatt 9 verwies auf „die Vorlesung“, jetzt Kapitel-Link.
- [x] Interpolationsformel $Q(x)$ und $P(x)$ in „Netze von Hand“ (12) nachgerechnet: alle Stützstellen stimmen.
- [x] `notebooks/VL_10_convolutions.ipynb`: `padding=kernel_size // 2` statt `padding=1`, Kommentar korrigiert.
- [x] PDF-Export repariert: `code_style: minted` aus `myst.yml` entfernt (Listings jetzt `verbatim`); fünf
  Mehrbild-`figure`-Direktiven in Einzelfiguren aufgeteilt (06, 12, 14, 15, 23), die in LaTeX „Not in outer par
  mode“ warfen; literale Pfeile „→“ im Fließtext durch `$\to$` ersetzt (sie zwangen LaTeX in den Mathemodus);
  Überschrift „Von Bernoulli zu Multinoulli“. Ergebnis: 0 LaTeX-Fehler, 181 Seiten.

### 2026-09-20, erste Runde (Auswertung der Vorlesungsaufzeichnungen 2025/26)

- [x] 15 Aufzeichnungen transkribiert und je Sitzung `transcripts/<vl>/notiz.md` geschrieben; `transcripts/uebersicht.md`
  und `transcripts/abschlussbericht.md`. `transcripts/` ist in `.gitignore` (Standbilder), liegt nur in Sciebo.
- [x] `devnotes/diskussion-vorlesung-vs-skript.md`: neun Thesen, acht Entscheidungen von Konrad, alle umgesetzt.
- [x] `devnotes/vorschlag-grundlagen.md` (zwölf Snippets) vollständig eingebaut, inklusive Split von „Gradientenabstieg“
  in **Loss-Funktionen und Maximum Likelihood** (07) + **Gradientenabstieg** (08); Kapitel 08–26 → 09–27 umnummeriert
  (`git mv`), alle Links, `myst.yml`, `kurs-2026-27.md` und die Transkript-Notizen angepasst. Wortzahlen danach:
  alle ≤ 2000 außer „Logistische Regression“ (2528) und „Gradientenabstieg“ (2414); beide bewusst so gelassen,
  weil sie je eine ganze Sitzung tragen.
- [x] Vier Kernmomente der Vorlesung 2025 ins Skript: Ein-Sample-Beweis (03), Batch-Bild (05), VAE gegen PCA/EM (15),
  GAN-Regel „früh aufhören“ (22). Plus VAE-Loss in beide Richtungen begründet (15), Sparse-AE-Hinweis auf das
  Addieren des Strafterms (14), Softmax-Vorzeichen-Hinweis (06), CUDA/ROCm-Antworten (01), Zufalls-Absatz zu SGD (08).
- [x] Vertiefungen als aufklappbare Boxen markiert (siehe oben unter „Fachliche Durchsicht (b)“).
- [x] Externe Werkzeuge als „Ausprobieren“-Boxen mit dem, was 2025 daran gezeigt wurde: Playground (09), Loss
  Landscape Explorer (08), GAN Lab (22).
- [x] Tipps zu den Blättern aus den Kapiteln in die Blätter verschoben (Box „Hinweise“ je Blatt), ergänzt um das,
  was 2025 in der Vorlesung dazu gesagt wurde; neue Aufgaben 1/4b, 3/2b, 5/1b mit Lösungsvorschlag.
- [x] Stale VL-Nummern in der Prosa („VL 05/06“, „VL 13“, „VL 15“, „weiter unten“) durch Kapitel-Links ersetzt.
- [x] `README.md`: Satz zu den Rückverweisen auf das DS-Skript.

### 2026-09-17 bis 2026-09-19

- [x] Kursorganisation (Termine, Räume, Prüfung, VL-Tabelle) aus dem Buch in `kurs-2026-27.md` ausgelagert;
  `README.md` ist „Über dieses Skript“ (2026-09-19)
- [x] Notebooks aus dem Buch genommen, Inhalte in die Kapitel übernommen; `notebooks/README.md` erklärt den Stand
  (2026-09-18)
- [x] Kapitelsplits 20 → 26 (Perzeptron, Backprop/Autograd, Aktivierungen/Netze von Hand/Universalität,
  RNN/Transformer, neues Kapitel „Latente Räume geometrisch“) (2026-09-18)
- [x] CI: myst-build nicht mehr von manuellem build-image abhängig (2026-09-18)
- [x] MyST-Projekt aufgesetzt, 15 Kapitel als Prosafassung, Übungsblätter 00–11 per pandoc, GitLab-Remote, CI,
  Pages-Deploy, 35 Abbildungen per matplotlib, Logo/Favicon, Klausur-Abgleich (2026-09-17)
- [x] PDF-Export getestet: 182 Seiten, Mathe und Abbildungen ok (2026-09-17)
- [x] `hidefromsolutions` wird in keinem Blatt verwendet; `latent-classifier.ipynb` in slides/ und exercises/ identisch
  (2026-09-17)
