---
title: "Aktivierungsfunktionen"
description: "Aktivierungsfunktionen im Vergleich: Sigmoid, tanh, ReLU, ELU, GELU, Swish, Softmax. Wozu Nichtlinearität, Polyeder eines ReLU-Netzes, sterbende Neuronen."
short_title: "Aktivierungsfunktionen"
---

# Aktivierungsfunktionen

Ohne Aktivierungsfunktion wäre ein noch so tiefes Netz nur eine einzige lineare
Abbildung. Dieses Kapitel stellt die gebräuchlichen Funktionen nebeneinander – Sigmoid,
$\tanh$, ReLU, ELU, GELU, Swish und Softmax –, zeigt, in welche Polyeder ein ReLU-Netz
den Eingaberaum zerlegt, und erklärt, woran Neuronen sterben.

*Setzt voraus: das [Kapitel „Neuron und Perzeptron“](../part-grundlagen/02-neuron-perzeptron.md),
die [Logistische Regression](06-logistische-regression.md) und die
[Backpropagation](09-backpropagation.md).*

[Vorlesungsaufzeichnung VL 7: Aktivierungsfunktionen](https://media.hhu.de/video/einfuehrung-in-deep-learning-202627-vl-7-aktivierungsfunktionen-neuronale-netze-von-hand/3df20859a7f3189ac467d59f3008d6ec)

:::{anywidget} ../widgets/mediathek.mjs
{url: 'https://media.hhu.de/video/einfuehrung-in-deep-learning-202627-vl-7-aktivierungsfunktionen-neuronale-netze-von-hand/3df20859a7f3189ac467d59f3008d6ec'}
:::

[Folien VL 7, S. 2–35](https://eidl-skript-131e30.pages.cs.uni-duesseldorf.de/folien/vl07.pdf#page=2)

## Aktivierungsfunktionen und weitere Layer

Ein Neuron „forward“ ist $\tau(\langle w, x \rangle)$. Beim Perzeptron ist $\tau = \operatorname{sign}$, bei der logistischen Regression $\tau = \sigma$. Allgemein ist $\tau$ beliebig – aber ableitbar, sonst funktioniert Backpropagation nicht. *Überall* differenzierbar muss es dafür nicht sein: ReLU hat bei $0$ einen Knick und ist trotzdem die meistbenutzte Aktivierungsfunktion überhaupt. Wie das zusammengeht, klärt der übernächste Abschnitt.

### Die gebräuchlichen Funktionen im Überblick

Die Aktivierungsfunktion ist die **Nichtlinearität** des Netzes. Ohne sie fällt eine Kette von Linear Layers zu einer einzigen linearen Abbildung zusammen, und die Tiefe bringt nichts ein. Welche man nimmt, entscheidet sich danach, *wo* im Netz sie steht: in einer versteckten Schicht oder ganz am Ende, wo die Ausgabe eine Bedeutung tragen soll.

| Funktion | Formel | Wertebereich | Wo sie steht |
|---|---|---|---|
| Sigmoid $\sigma$ | $\dfrac{1}{1 + e^{-y}}$ | $(0, 1)$ | Am Ende einer Klassifikation mit zwei Klassen, als Wahrscheinlichkeit lesbar ([Logistische Regression](06-logistische-regression.md#logistische-sigmoidfunktion)). In versteckten Schichten verschwindet der Gradient. |
| $\tanh$ | $2\sigma(2y) - 1$ | $(-1, 1)$ | Ein umskaliertes Sigmoid ([ebenda](06-logistische-regression.md#andere-sigmoidfunktionen-tangens-hyperbolicus)), nur um null zentriert; so in den klassischen [RNN](../part-architekturen-anwendungen/19-rnn.md). Dasselbe Gradientenproblem. |
| ReLU | $\max(0, y)$ | $[0, \infty)$ | Die Vorgabe in versteckten Schichten, und der Gegenstand dieses Kapitels. Neuronen können sterben. |
| Leaky ReLU, ELU | $0{,}01\,y$ bzw. $\alpha(e^y - 1)$ für $y < 0$ | $\mathbb{R}$ bzw. $(-\alpha, \infty)$ | ReLU mit einem Ausweg für die toten Neuronen. |
| GELU, Swish/SiLU | $y\,\Phi(y)$ bzw. $y\,\sigma(y)$ | ab $\approx -0{,}17$ bzw. $-0{,}28$ | Geglättete ReLU, ohne Knick und ohne ebenes Stück; in Transformern die übliche Wahl. |
| Softmax | $\dfrac{e^{z_c}}{\sum_{c'} e^{z_{c'}}}$ | Simplex $\Delta^K$ | Keine punktweise Funktion, sondern eine auf dem ganzen Vektor: ganz am Ende, bei mehr als zwei Klassen ([Logistische Regression](06-logistische-regression.md#weg-von-der-2-klassen-gesellschaft-softmax)). |

Die ersten beiden und die letzte gehören zur Klassifikation und sind dort zu Hause, wo sie gebraucht werden. Dieses Kapitel handelt von den Funktionen der versteckten Schichten, und das heißt: von ReLU und ihrer Verwandtschaft.

### Neues Ziel: Funktionen lernen

Bisher war das Ziel Klassifikation. Neues Ziel: Das neuronale Netz soll eine Funktion lernen (Regression), und unser Modell von der Funktion ist *stückweise linear*. Welches $\tau$ ist dafür geeignet?

:::{prf:definition} ReLU
Die *Rectified Linear Unit* ist

$$
\operatorname{ReLU}(y) := \max(0, y).
$$

Ein Neuron mit $\tau = \operatorname{ReLU}$ heißt ReLU-Neuron.
:::

*In Worten:* Negative Eingaben werden auf null gesetzt, positive bleiben, wie sie sind.

**Ableitung** von $\max(0, y)$ nach $y$: Für $y > 0$ ist $\max(0, y) = y$, also ist die Ableitung $1$. Für $y < 0$ ist $\max(0, y) = 0$, also ist die Ableitung $0$. Für $y = 0$ ist die Ableitung nicht definiert – wir *definieren* sie als $0$, das spart Rechnungen. (Dass das erlaubt ist, steckt im Begriff der *schwachen Ableitung*: Sie darf an einzelnen Punkten beliebig sein.)

**Wieso ist ReLU geeignet?** Lineare Abbildung + ReLU ist die Projektion auf einen Halbraum, denn ReLU ist genau die Projektion von $\mathbb{R}$ auf $[0, \infty)$, und ein Halbraum ist eine Seite einer Hyperebene. Ein ReLU-Neuron $\max(0, \langle w, x \rangle + b)$ ist also null auf der einen Seite der Hyperebene $\langle w, x \rangle + b = 0$ und linear ansteigend auf der anderen. Summiert man mehrere solche „Knickfunktionen“ mit Gewichten, bekommt man stückweise lineare Funktionen, deren Knickstellen auf den Hyperebenen liegen – und mit genug Neuronen kann man damit jede stetige Funktion beliebig gut approximieren. Wie das im Einzelnen geht, rechnet der übernächste Abschnitt nach.

:::{figure} ../images/vl06-relu-sum.png
:width: 90%

Links die ReLU, rechts eine gewichtete Summe von drei verschobenen ReLUs: eine stückweise lineare Funktion mit Knicken an den Verschiebungen.
:::

### Vier Rechnungen mit zwei ReLUs

Bevor wir damit etwas bauen, lohnt sich etwas Algebra. Alle vier Rechnungen gehen gleich: Fallunterscheidung an der Knickstelle.

**Die Identität.** Für $x > 0$ ist $\operatorname{ReLU}(x) - \operatorname{ReLU}(-x) = x - 0 = x$, für $x < 0$ ist es $0 - (-x) = x$, und für $x = 0$ steht da $0 - 0 = 0$. Also

$$
\operatorname{ReLU}(x) - \operatorname{ReLU}(-x) = x .
$$

Zwei ReLU-Neuronen geben die Identität zurück. Ein ReLU-Netz kann seine Eingabe also unverändert durchreichen, und eine zusätzliche Schicht kostet es keine Ausdrucksstärke – das ist der Grund, warum sich Schichten überspringen lassen (Skip Connections, siehe den Abschnitt zu den verschwindenden Gradienten).

**Der Betrag.** Dieselben zwei Bausteine, ein Vorzeichen anders: für $x > 0$ steht da $x + 0 = x$, für $x < 0$ steht da $0 + (-x) = -x$, für $x = 0$ wieder $0$. Also

$$
\operatorname{ReLU}(x) + \operatorname{ReLU}(-x) = |x| .
$$

Einmal kommt etwas Lineares heraus und einmal nicht: Der Knick entsteht in der *Kombination*, nicht im einzelnen Baustein. Die beiden Rechnungen lassen sich auch umdrehen, $\operatorname{ReLU}(x) = \tfrac12\bigl(x + |x|\bigr)$ – das Paar $(x, |x|)$ trägt dieselbe Information wie die beiden Neuronen.

**Skalieren bringt nichts Neues.** ReLU ist positiv homogen, $\operatorname{ReLU}(ax) = a \operatorname{ReLU}(x)$ für $a > 0$; auch das sieht man an den beiden Fällen. Damit ist $\operatorname{ReLU}(2x) - \operatorname{ReLU}(x) = \operatorname{ReLU}(x)$ und ebenso $\operatorname{ReLU}(x) + \operatorname{ReLU}(2x) = 3\operatorname{ReLU}(x)$. Die Eingabe zu strecken verschiebt den Knick nicht und erzeugt auch keinen zweiten.

**Verschieben schon.** Für $x < 0$ ist $\operatorname{ReLU}(x) + \operatorname{ReLU}(x - 2) = 0$, für $0 \le x < 2$ ist es $x$, und für $x \ge 2$ ist es $x + (x - 2) = 2x - 2$. Diese Funktion hat drei Stücke mit den Steigungen $0$, $1$ und $2$ und Knicke bei $0$ und bei $2$; einen Namen hat sie nicht. Mit einem negativen Gewicht wird sie nach dem zweiten Knick wieder flach: $\operatorname{ReLU}(x) - \operatorname{ReLU}(x - 2)$ steigt von $0$ auf $2$ und bleibt dort. Mit Deckel bei $6$ statt bei $2$ heißt sie ReLU6 und steht so in MobileNet.

:::{figure} ../images/vl07-knick-regel.png
:width: 90%
:alt: Zwei Diagramme nebeneinander, in beiden eine Summe aus zwei ReLUs mit den Steigungen der einzelnen Stücke beschriftet. Links steigt die Funktion nach dem zweiten Knick steiler, rechts verläuft sie waagerecht weiter.

Zwei verschobene ReLUs, links addiert und rechts subtrahiert. Die Knicke sitzen in beiden Fällen an denselben Stellen; nur das Vorzeichen des zweiten Gewichts entscheidet, ob die Funktion danach steiler wird oder flach.
:::

Die vier Rechnungen zusammen ergeben eine Regel, mit der sich stückweise lineare Funktionen hinschreiben lassen, ohne jedes Mal neu zu probieren.

:::{prf:proposition} Knickregel
Der Summand $w\,\operatorname{ReLU}(x - k)$ ist links von $k$ gleich null und rechts von $k$ gleich $w\,(x - k)$. Er fügt der Funktion an der Stelle $k$ einen Steigungssprung der Höhe $w$ hinzu und ändert sie sonst nicht.
:::

Eine stückweise lineare Funktion mit Knicken an den Stellen $k_1 < \dots < k_n$ lässt sich damit direkt angeben: Man liest die Steigung jedes Stücks ab, bildet die Differenz aufeinanderfolgender Steigungen – das sind die Gewichte – und addiert den konstanten Wert links vom ersten Knick. Genau so entsteht im [Kapitel „Netze von Hand bauen“](12-netze-von-hand.md) die Parabel $x^2$.

### Stückweise linear in zwei Dimensionen

In zwei Dimensionen sieht man, was „stückweise linear“ heißt. Ein ReLU-Netz $f \colon \mathbb{R}^2 \to \mathbb{R}$ ist auf jedem Bereich, in dem dieselben Neuronen an sind, eine affine Funktion. Sein Graph im $\mathbb{R}^3$ ist also eine Fläche aus ebenen Polygonen, ein *Polyeder*. Bei einer versteckten Schicht liegen die Kanten über den Geraden $\langle w_j, x \rangle + b_j = 0$, und die Stücke sind die Zellen dieser Geradenanordnung: $n$ Geraden zerlegen die Ebene in höchstens $1 + n + \binom{n}{2}$ Zellen. Ab der zweiten Schicht ist jedes Neuron selbst schon stückweise linear in $x$. Seine Knicklinie ist deshalb ein Streckenzug, der genau dort abknickt, wo er eine Gerade der ersten Schicht kreuzt, und so entstehen mit wenigen Neuronen viele Stücke.

:::{figure} ../images/vl06-relu-polyeder.png
:width: 90%
:alt: Zwei Zeilen: links jeweils eine aus ebenen Stücken zusammengesetzte Fläche über einem Quadrat, rechts dieselbe Fläche von oben als buntes Mosaik aus Polygonen, oben 15 Stücke, unten 22.

Zwei kleine ReLU-Netze $\mathbb{R}^2 \to \mathbb{R}$, oben mit einer versteckten Schicht, unten mit zweien. Links der Graph im $\mathbb{R}^3$, rechts die Draufsicht. Jede Farbe ist ein Bereich, in dem dieselben Neuronen an sind; dort ist das Netz linear. Rot die Knickgeraden der ersten Schicht, dunkelblau die geknickten Knicklinien der zweiten. Gezählt sind die Stücke im gezeigten Ausschnitt.
:::

### Layer, nochmal

Mehrere Neuronen, die parallel verarbeitet werden, bilden eine Schicht. Ein **Linear Layer** ist eine Matrix (Zeilen = Gewichtsvektoren) plus Bias. Ein **ReLU Layer** ist eine Schicht, in der jedes Neuron die Aktivierungsfunktion ReLU nutzt, also Linear Layer + komponentenweises ReLU. In PyTorch: `nn.Sequential(nn.Linear(n, m), nn.ReLU())`.

### Problem bei Sigmoid: verschwindende Gradienten

Bei der Backpropagation wird das Fehlersignal in jeder Schicht mit der Ableitung der Aktivierungsfunktion multipliziert (und mit der transponierten Gewichtsmatrix, [Kapitel „Backpropagation“](09-backpropagation.md)). Für $\tau = \sigma$ ist dieser Faktor höchstens $\tfrac14$ ([Kapitel „Logistische Regression“](06-logistische-regression.md)); nach zehn Schichten bleibt, solange keine Gewichtsmatrix einen Vektor verlängert (kleine Einträge allein reichen dafür nicht: in einer breiten Schicht summieren sich viele kleine Beiträge), höchstens $4^{-10} \approx 10^{-6}$ der Länge übrig, und die vorderen Schichten lernen praktisch nichts mehr. Das heißt **verschwindender Gradient** (*vanishing gradient*). ReLU hat für $y > 0$ die Ableitung $1$ und reicht das Signal unverändert weiter; ihr eigenes Problem ist der nächste Abschnitt. Über sehr viele Schichten helfen außerdem Skip Connections ([Kapitel „Recurrent Neural Networks“](../part-architekturen-anwendungen/19-rnn.md)).

### Problem bei ReLU: sterbende Neuronen

Wenn ein Neuron immer $0$ liefert, weil die Eingabe immer negativ ist, „fließt“ keine Information mehr durch das Neuron während der Backpropagation – die Ableitung ist $0$, also ist $\delta$ für dieses Neuron $0$, also ändern sich seine Gewichte nie wieder. Das Neuron ist tot. Zwei Lösungen:

**Lösung 1**: Statt $\tau = \max(0, y)$ verwende $\tau(y) = f(y)[y < 0] + g(y)[y \ge 0]$ mit passenden $f, g$, sodass auch für $y < 0$ die Ableitung nicht null ist. Mit $f(y) := \alpha(e^y - 1)$ und $g(y) := y$ heißt $\tau$ **ELU** (Exponential Linear Unit); mit $f(y) := 0{,}01\,y$ heißt es Leaky ReLU.

**Lösung 2**: Statt $\max(0, y)$ verwende ein glattes $\tau$, sodass für $y \to -\infty$ gilt $\tau(y) \to 0$ und für $y \to +\infty$ gilt $\tau(y) \to +\infty$, aber ohne harten Knick:

$$
\tau(y) := y\,\sigma(y) \quad \text{(Swish, auch SiLU)}, \qquad
\tau(y) := y\,\Phi(y) \quad \text{(GELU, Gaussian Error Linear Unit)},
$$

wobei $\Phi$ die Verteilungsfunktion der Standardnormalverteilung ist. Beide sind im negativen Bereich nicht strikt null, sondern haben eine kleine Delle unter der Achse. Die Ableitung ist deshalb nirgends auf einem ganzen Bereich null wie bei ReLU: Sie hat nur am Tiefpunkt der Delle eine einzelne Nullstelle (Swish bei $y \approx -1{,}28$, GELU bei $y \approx -0{,}75$) und geht für $y \to -\infty$ gegen null, ohne sie dort zu erreichen. GELU steht in den Transformern der BERT- und GPT-2-Generation und in Vision Transformern; die heutigen großen Sprachmodelle (Llama, Mistral, Qwen) nehmen stattdessen Swish/SiLU, eingebaut in einen *gated* Feed-Forward-Block, den man SwiGLU nennt.

Welche Aktivierungsfunktionen in der Praxis genutzt wurden, listete [paperswithcode](https://web.archive.org/web/20250716173325/https://paperswithcode.com/methods/category/activation-functions) – die Seite gibt es nicht mehr, der Link führt auf den Schnappschuss vom Juli 2025 im Internet Archive.

:::{figure} ../images/vl06-activations.png
:width: 90%

Aktivierungsfunktionen im Vergleich. ELU, Swish und GELU sind im negativen Bereich nicht konstant null.
:::

Ein Netz mit SiLU hat keine ebenen Stücke mehr. Es ist aber eine geglättete Fassung des ReLU-Netzes mit denselben Gewichten: Wo alle Vor-Aktivierungen betragsmäßig groß sind, ist $y\,\sigma(y)$ fast $\max(0, y)$ und die Fläche fast eben. Nur entlang der Knickgeraden ist sie über einen Streifen gekrümmt. Wie breit dieser Streifen ist, hängt von der Skala ab. Skaliert man die Gewichte vor einem SiLU-Neuron mit $\beta$ und die dahinter mit $1/\beta$, rechnet das Neuron $y\,\sigma(\beta y)$, und das geht für $\beta \to \infty$ gegen $\max(0, y)$. Mit großen Gewichten sieht ein SiLU-Netz also polyedrisch aus, mit kleinen glatt.

:::{figure} ../images/vl06-silu-vs-relu.png
:width: 80%
:alt: Dieselbe Fläche zweimal: einmal mit weichen Übergängen, einmal mit scharfen Knicken.

Das Netz mit einer versteckten Schicht aus der Polyeder-Abbildung, einmal mit SiLU und einmal mit ReLU. Die Farben sind die linearen Stücke des ReLU-Netzes, gestrichelt seine Knickgeraden. Aufgehellt ist, wo ein SiLU-Neuron im Übergang ist ($4\,\sigma(y)\,(1 - \sigma(y))$ nahe $1$). Bei diesen Gewichten ist das fast überall: Die SiLU-Fläche ist eine glatt gebügelte Fassung des Polyeders.
:::

## Übung

Ein Neuron $x \mapsto \mathrm{ReLU}(w \cdot x + b)$ mit $w = (-1, -1)$ und $b = -3$ sieht
nur Trainingsdaten mit nichtnegativen Einträgen.

1. Zeigen Sie: Die Ausgabe ist für **alle** diese Daten $0$.
2. Welchen Wert hat der Gradient nach $w$ und $b$ dann? Was folgt daraus für das Training?

*Antwortprobe: Bei (2) ist die Antwort für $w$ und $b$ dieselbe.*

:::{admonition} Weiterlesen
:class: seealso
Prince, [*UDL*](https://udlbook.github.io/udlbook/): Die Aktivierungsfunktionen stehen in Kap. 3 (Abbildung 3.13 und der Abschnitt *Notes* am Kapitelende) und in Abschnitt 20.2.5 (Activation functions); zu Initialisierung und sterbenden Neuronen Kap. 7 (Gradients and initialization). Das Buch ist frei verfügbar, siehe [Über dieses Skript](../README.md).

Die Begriffe dieses Kapitels in je ein bis drei Sätzen: [Glossar zur Klausurvorbereitung](../glossar.md).
:::

*Sitzt dieses Kapitel? [Prüfen Sie sich im Assessment-Center](https://assess.konradvoelkel.com/eidl/aktivierungsfunktionen/): Multiple-Choice-Fragen mit Rückmeldung, Ihre Antworten bleiben im Browser.*

*Frage zu diesem Kapitel? Im [Forum zum Skript](https://hai.konradvoelkel.com/eidl/f/kapitel/aktivierungsfunktionen/); fragen kann, wer den Kurscode aus ILIAS hat, mitlesen können alle.*

*Dieses Kapitel gehört zu [Einführung in Deep Learning](../index.md), dem Vorlesungsskript zur gleichnamigen Vorlesung im Bachelor Informatik an der Heinrich-Heine-Universität Düsseldorf, von Konrad Völkel; frei unter CC BY-SA 4.0. [Über dieses Skript, Zitiervorschlag und Quelltext](../README.md)*
