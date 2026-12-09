---
title: "Wortvektoren: word2vec"
description: "Wortvektoren mit word2vec: Skip-gram und CBOW, Embeddings aus dem Kontext, word2vec mit gensim, ähnliche Dokumente finden, Token statt Wörter."
short_title: "word2vec"
---

# Wortvektoren: word2vec

word2vec lernt für jedes Wort einen Vektor, und zwar allein daraus, in welchem Kontext
das Wort vorkommt: Wörter mit ähnlichen Nachbarn landen nah beieinander. Dieses Kapitel
erklärt Skip-gram und CBOW, trainiert Vektoren mit gensim und kommt von einzelnen
Wörtern zu ganzen Dokumenten.

[Vorlesungsaufzeichnung VL 9: word2vec (ab 46:25)](https://media.hhu.de/video/einfuehrung-in-deep-learning-202627-vl-9-vae-und-word2vec/2afb33d73856a302a8e00f07dc249a0f?t=2785)

:::{anywidget} ../widgets/mediathek.mjs
{url: 'https://media.hhu.de/video/einfuehrung-in-deep-learning-202627-vl-9-vae-und-word2vec/2afb33d73856a302a8e00f07dc249a0f?t=2785'}
:::

[Folien VL 9, S. 20–36](https://eidl-skript-131e30.pages.cs.uni-duesseldorf.de/folien/vl09.pdf#page=20)

## word2vec

### Von der Anwendung her gedacht

Ein Beispiel-Task, unsupervised mit neuronalen Netzen: Alle Dokumente $D_i$ einlesen als Liste von Wörtern (getrennt an Leerzeichen, Satzzeichen entfernt), dann jedes einzelne Wort mit einem zuvor trainierten neuronalen Netz umrechnen in eine andere Repräsentation, die sich besser vergleichen lässt. Die andere Repräsentation verschaffen wir uns durch latente Vektoren aus einem Autoencoder. Das ist die Idee von **word2vec** ([Mikolov et al., Google, 2013](https://arxiv.org/abs/1301.3781)).

### Vorverarbeitung und Ziel

1. Wir zählen alle Wörter (bzw. Token) im Korpus,
2. entfernen Stopwords und sortieren nach Häufigkeit,
3. behalten die häufigsten $N$ Wörter (z.B. $N = 5000$),
4. kodieren diese mit One-Hot-Encoding als Vektoren in $\mathbb{R}^N$,
5. mit dem Ziel, eine Abbildung $e \colon \mathbb{R}^N \to \mathbb{R}^K$ zu finden, $K \ll N$ (z.B. $K = 200$),
6. mit einer „Decoder“-Abbildung $d \colon \mathbb{R}^K \to \mathbb{R}^N$, sodass $d(e(w)) = w$ für alle $N$ Wörter unserer Liste gilt,
7. und semantisch ähnliche Wörter $w_1, w_2$ nach Kodieren in $\mathbb{R}^K$ einen kleinen Abstand $\operatorname{d}(e(w_1), e(w_2)) \approx 0$ haben.

Punkt 6 allein wäre ein gewöhnlicher Autoencoder auf One-Hot-Vektoren – und der lernt nichts über Bedeutung, denn One-Hot-Vektoren sind alle gleich weit voneinander entfernt. Punkt 7 ist der Clou.

### Kernidee

Die Semantik eines Wortes ergibt sich durch seine Nutzung in Sätzen (*distributional hypothesis*). Beispiel: „Die [MASK] frisst ihr Futter am liebsten aus dem goldenen Napf“ kommt in Texten mit [MASK] = Katze und [MASK] = Hündin vor. Der Machine-Learning-Task, unsupervised: Gegeben Text, ersetze ein Wort durch [MASK] und lasse vorhersagen, was [MASK] ist – wie ein Denoising Autoencoder, bei dem das Rauschen im Löschen eines Wortes besteht.

**CBOW** (Continuous Bag of Words). Hyperparameter ist die Fenstergröße $S$ (window size), z.B. $S = 2$. Eingabe: $2S + 1$ Token, die hintereinander im Text vorkommen, dabei das mittlere durch [MASK] ersetzt – also $2S$ One-Hot-Vektoren. Ausgabe: eine Wahrscheinlichkeitsverteilung auf allen $N$ Wörtern. Loss-Funktion: negative Log-Likelihood (NLL), d.h. Vergleich der ausgegebenen Verteilung mit dem One-Hot-Vektor für das Wort, welches sich hinter [MASK] verbirgt. Architektur: 1 Hidden Layer mit $K$ Neuronen, der „Encoder“ $W_{\text{in}} \in \mathbb{R}^{K \times N}$, angewendet auf alle $2S$ Kontextwörter und dann gemittelt (*averaging*), danach ein Layer „Decoder“ $W_{\text{out}} \in \mathbb{R}^{N \times K}$ gefolgt von Softmax:

$$
P(w_{\text{mitte}} \mid \text{Kontext}) = \operatorname{sm}\Bigl( W_{\text{out}} \cdot \frac{1}{2S} \sum_{j \in \text{Kontext}} W_{\text{in}} w_j \Bigr).
$$

*In Worten:* Die Vektoren der Kontextwörter werden gemittelt, einmal linear abgebildet
und per Softmax in eine Verteilung über das Vokabular verwandelt; trainiert wird darauf,
dass das tatsächliche mittlere Wort dort viel Wahrscheinlichkeit bekommt.

Die Wortvektoren sind die Spalten von $W_{\text{in}}$: $e(w) = W_{\text{in}} w$ ist für einen One-Hot-Vektor $w$ einfach die entsprechende Spalte.

**Skip-gram**, die Alternative zu CBOW: Gegeben ein Token, sage den Kontext vorher. Eingabe: das mittlere Token als One-Hot-Vektor für eine Abfolge von $2S + 1$ Token. Ausgabe: eine Wahrscheinlichkeitsverteilung auf allen $N$ Token. Loss-Funktion: NLL, d.h. Vergleich der ausgegebenen Verteilung mit der Summe der One-Hot-Vektoren für alle $2S$ Kontexttoken. Architektur: 1 Hidden Linear Layer mit $K$ Neuronen (der „Encoder“), danach ein Layer „Decoder“ mit $N$ Neuronen gefolgt von Softmax. Skip-gram ist langsamer als CBOW, lernt dafür seltene Wörter besser – und ist damit die Wahl für *kleinere* Korpora, während CBOW auf sehr großen praktikabel bleibt. Mikolov schreibt es in der Anleitung zu word2vec knapp so: „architecture: skip-gram (slower, better for infrequent words) vs CBOW (fast)“ ([word2vec-Projektseite](https://web.archive.org/web/20161211192011/https://code.google.com/p/word2vec/) – die Seite bei Google Code gibt es nicht mehr, der Link führt auf den Schnappschuss im Internet Archive).

:::{figure} ../images/vl08-cbow-skipgram.png
:width: 90%
:alt: Zwei Netzschemata nebeneinander: links laufen mehrere Eingaben auf eine Ausgabe zu, rechts eine Eingabe auf mehrere Ausgaben.

CBOW und Skip-gram: dieselben zwei Matrizen $W_{\text{in}}$ (Encoder, $N \to K$) und $W_{\text{out}}$ (Decoder, $K \to N$), einmal von mehreren Kontextwörtern auf ein Wort, einmal umgekehrt.
:::

### word2vec benutzen

Verfügbare Gewichte $W_{\text{in}}$ gibt es mit Gensim (z.B. `wiki-english-20171001`) oder von Hugging Face (z.B. [word2vec-google-news-300](https://huggingface.co/fse/word2vec-google-news-300), $N = 3$ Millionen, $K = 300$). Klappt nicht gut? Drop-in-Ersatz für word2vec ist Facebooks **fastText**, welches hauptsächlich einen geeigneteren Tokenizer benutzt (Stichwort Subword-Tokenization) und dadurch auch mit unbekannten Wörtern umgehen kann.

### word2vec selbst trainieren (ein ganz knapper Überblick)

Zutatenliste: Keine GPU oder andere Beschleuniger zur Hand? Google Colab oder CPU reicht. Input: ein Textkorpus zum Training, eine Tokenization-Strategie bzw. ein Tokenizer (darüber sprechen wir noch), die Dimension $K$ des Latent Space, CBOW oder Skip-gram (wie groß ist das Korpus?), von Grund auf trainieren (Pretraining) oder Finetuning, und welche Implementierung?

* **Gensim** ([Tutorial](https://radimrehurek.com/gensim/auto_examples/tutorials/run_word2vec.html#training-your-own-model)). Pro: NLP-Gesamtlösung, gut dokumentiertes Paket. Contra: keine GPU-Beschleunigung (aber für word2vec ist das „egal“), und keine Kombination von word2vec im Training mit anderen Tasks (wie wir es beim Denoising Label Autoencoder getan haben).
* **PyTorch**, „so richtig von Hand“: [Skip-gram implementation step by step](https://www.kaggle.com/code/karthur10/skip-gram-implementation-with-pytorch-step-by-step/notebook); oder mit dem `torch.nn.Embedding`-Layer (das ist die Matrix $W$, allerdings **transponiert** gespeichert: `nn.Embedding(N, K).weight` hat Shape `(N, K)`, eine *Zeile* pro Wort, und die Multiplikation mit dem One-Hot-Vektor ist als Lookup implementiert): [Word Embeddings: Encoding Lexical Semantics](https://docs.pytorch.org/tutorials/beginner/nlp/word_embeddings_tutorial.html), [d2l.ai](https://d2l.ai/chapter_natural-language-processing-pretraining/word2vec-pretraining.html).

Wozu? Durch Pretraining oder Finetuning von word2vec-Modellen mit PyTorch bekommt man Wortvektoren, die auf die eigene Domäne (Fachsprache, andere Sprache) passen, und kann sie als erste Schicht in ein größeres Modell einbauen.

## Von Wörtern zu Dokumenten: NLP

### Beispiel-Task: ähnliche Dokumente finden

Gegeben ist eine Menge von $N$ (kurzen) Dokumenten $\{D_1, \dots, D_N\}$ (z.B. Tweets, Webseiten, Hausarbeiten). Gesucht sind $k$ Paare ähnlicher Dokumente ($k \ll N$), z.B. um Tweets thematisch zu gruppieren oder Plagiate zu finden: $\{(x_1, y_1), \dots, (x_k, y_k)\}$, Paare von Indizes, sodass $D_{x_i}$ und $D_{y_i}$ ähnlich sind.

**Klassischer Ansatz**: Wörter in $D_i$ zählen, Häufigkeitsverteilungen von $D_i$ und $D_j$ vergleichen (*bag of words*). Probleme mit diesem Ansatz:

1. „Katze isst Maus“ und „Maus isst Katze“ sind ununterscheidbar.
2. „Schwimmen“ und „schwamm“ haben nichts miteinander zu tun.
3. „Hund“ und „Tier“ haben nichts miteinander zu tun.
4. Wörter wie „der“, „die“, „das“ sind sehr häufig, aber bedeutungslos.

Klassische Lösungsansätze: (1) $n$-Gramme statt Wörter betrachten, (2) Lemmatisierung, (3) komplexe Ontologien (formalisiertes Wissen), (4) Stopwords entfernen.

### Wörter? Token!

Alternative Lösung zu Problem 2 (statt Lemmatisierung): Buchstaben bzw. Zeichen anstelle von Wörtern als „Atome“ (= Token) nehmen, und $n$-Gramme davon (z.B. Trigramme, $n = 3$). Beispiel: „schwimm!“ und „schwimmen“ ergeben

$$
[\text{sch}, \text{chw}, \text{hwi}, \text{wim}, \text{imm}, \text{mm!}] \quad\text{und}\quad [\text{sch}, \text{chw}, \text{hwi}, \text{wim}, \text{imm}, \text{mme}, \text{men}],
$$

die haben sehr ähnliche Trigrammhäufigkeitsverteilungen. Konkret zu klärende Fragen: Leerzeichen wie jedes andere Zeichen behandeln? Über das Satzende „.“ hinaus? Flexibles $n$, z.B. Silben statt Buchstabentrigramme? Die Antworten darauf bilden die **Tokenisierungsstrategie**, den Tokenizer. Der Einfachheit halber bleiben wir zunächst bei Token = Wörter, d.h. wir löschen Satzzeichen und trennen an Leerzeichen; Byte Pair Encoding, der Tokenizer moderner LLMs, kommt im [Kapitel „Transformer“](../part-architekturen-anwendungen/20-transformer.md).

**Modernerer Ansatz (supervised)**: mit einem neuronalen Netz; Menschen labeln Ähnlichkeit. Eingabe: Paare $(D_i, D_j)$, Ausgabe: Ähnlichkeitsschätzung. **Unsupervised mit neuronalen Netzen**:

1. Alle Dokumente $D_i$ einlesen als Liste von Wörtern.
2. Jedes einzelne Wort mit einem zuvor trainierten neuronalen Netz (word2vec) umrechnen in eine andere Repräsentation, die sich besser vergleichen lässt.
3. Für jedes Paar $(D_i, D_j)$ die Listen von Repräsentationen vergleichen (z.B. Kosinus-Ähnlichkeit der Mittelwerte), daraus ein Ähnlichkeitsmaß für das Paar berechnen.
4. Die Top-$k$ ähnlichsten Paare ausgeben.

Problem 3 („Hund“ und „Tier“) löst word2vec, weil beide in ähnlichen Kontexten vorkommen und daher nahe beieinander liegen. Problem 1 (Wortreihenfolge) löst es nicht – dafür braucht man Modelle, die Sequenzen verarbeiten ([Kapitel „Recurrent Neural Networks“](../part-architekturen-anwendungen/19-rnn.md) und [„Transformer“](../part-architekturen-anwendungen/20-transformer.md)).

### Literatur und Softwarepakete

* Das modernste Lehrbuch ist Dan Jurafsky, James H. Martin: *Speech and Language Processing*. Es gibt einen „Third Edition Draft“ frei verfügbar: [web.stanford.edu/~jurafsky/slp3/](https://web.stanford.edu/~jurafsky/slp3/).
* Das Python Natural Language Toolkit (NLTK), [nltk.org/book](https://www.nltk.org/book/), enthält z.B. den PunktTokenizer, der so arbeitet wie wir jetzt.
* Radim Řehůřeks (& Koautoren) gensim-Bibliothek für Python, [radimrehurek.com/gensim](https://radimrehurek.com/gensim/auto_examples/index.html).

## Übung

Der Satz „der hund bellt laut im garten“ (6 Token), Fenstergröße $S = 2$.

1. Wie viele (Kontext, Zielwort)-Paare erzeugt Skip-gram daraus? Schreiben Sie die Paare
   für das Zielwort „bellt“ auf.
   *Tipp: Am Satzanfang und -ende ist das Fenster kleiner.*
2. Was ist bei CBOW Eingabe und was Ausgabe – und wie herum ist es bei Skip-gram?
3. Der Embedding-Layer für ein Vokabular von 50 000 Wörtern und 300 Dimensionen: Wie viele
   Parameter, und was steht in Zeile $i$?

*Antwortprobe: Bei (1) liefern das erste und das letzte Token je zwei Paare, das dritte
und das vierte je vier; bei (3) sind es 15 Millionen.*

:::{admonition} Weiterlesen
:class: seealso
**Im Kapitel zitiert:**

* Mikolov, Chen, Corrado, Dean: [*Efficient Estimation of Word Representations in Vector Space*](https://arxiv.org/abs/1301.3781), 2013.
* Mikolov u.a.: [*word2vec – Tool for computing continuous distributed representations of words*](https://web.archive.org/web/20161211192011/https://code.google.com/p/word2vec/), Projektseite bei Google Code, 2013 (Schnappschuss von 2016 im Internet Archive) – dort die Faustregeln zur Wahl der Architektur.
* Jurafsky, Martin: [*Speech and Language Processing*](https://web.stanford.edu/~jurafsky/slp3/), 3. Auflage (Entwurf, frei verfügbar).

**Zum Ansehen:**

* StatQuest: [*Word Embedding and Word2Vec, Clearly Explained!!!*](https://www.youtube.com/watch?v=viZrOnJclY0), 16 Minuten, 2023 (englisch) – CBOW und Skip-gram am kleinen Beispiel durchgerechnet.

Die Begriffe dieses Kapitels in je ein bis drei Sätzen: [Glossar zur Klausurvorbereitung](../glossar.md).
:::

*Sitzt dieses Kapitel? [Prüfen Sie sich im Assessment-Center](https://assess.konradvoelkel.com/eidl/word2vec/): Multiple-Choice-Fragen mit Rückmeldung, Ihre Antworten bleiben im Browser.*

*Frage zu diesem Kapitel? Im [Forum zum Skript](https://hai.konradvoelkel.com/eidl/f/kapitel/word2vec/); fragen kann, wer den Kurscode aus ILIAS hat, mitlesen können alle.*

*Dieses Kapitel gehört zu [Einführung in Deep Learning](../index.md), dem Vorlesungsskript zur gleichnamigen Vorlesung im Bachelor Informatik an der Heinrich-Heine-Universität Düsseldorf, von Konrad Völkel; frei unter CC BY-SA 4.0. [Über dieses Skript, Zitiervorschlag und Quelltext](../README.md)*
