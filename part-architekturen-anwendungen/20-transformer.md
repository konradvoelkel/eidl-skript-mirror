---
title: "Transformer"
description: "Der Transformer aus „Attention is all you need“: Self-Attention mit Query, Key und Value, Multi-Head Attention, Positionskodierung, BLEU, Modelle."
short_title: "Transformer"
---

# Transformer

Der Transformer kommt ohne Rekurrenz aus: Statt eine Folge Schritt für Schritt zu lesen,
lässt er über Attention jedes Token direkt auf jedes andere schauen. Hier wird
Self-Attention aus Query, Key und Value aufgebaut, dazu Multi-Head Attention und die
Positionskodierung; danach, woher die Architektur kommt und wie man Übersetzungen
überhaupt misst.

[Vorlesungsaufzeichnung VL 10: Transformer (ab 38:01)](https://media.hhu.de/video/einfuehrung-in-deep-learning-202627-vl-10-rnns-und-transformer/a8b46b13dbe8e005f5be5b89b233f309?t=2281)

:::{anywidget} ../widgets/mediathek.mjs
{url: 'https://media.hhu.de/video/einfuehrung-in-deep-learning-202627-vl-10-rnns-und-transformer/a8b46b13dbe8e005f5be5b89b233f309?t=2281'}
:::

[Folien VL 10, S. 19–35](https://eidl-skript-131e30.pages.cs.uni-duesseldorf.de/folien/vl10.pdf#page=19)

## Transformer technisch

Der Aufbau (Fig. 1 in „Attention is all you need“): ein **Encoder**-Stapel und ein **Decoder**-Stapel, beide aus identischen Blöcken mit Multi-Head Self-Attention, einem MLP, Residual Connections und Layer Normalization. Die Layer Normalization ist die Schwester der Batch Normalization aus dem [Kapitel „Autoencoder“](../part-representation-learning/14-autoencoder.md): Sie bringt jeden Token-Vektor für sich auf Mittelwert $0$ und Varianz $1$ – gemittelt über seine $d$ Komponenten statt über den Batch – und skaliert und verschiebt danach mit lernbaren Gewichten. Sie hängt deshalb nicht von der Batch-Größe ab und rechnet im Training und in der Inferenz gleich. Anstelle von Rekurrenz bekommt jedes Token eine **Positionskodierung** addiert. Der Kern ist die **Attention**:

$$
\operatorname{Attention}(Q, K, V) = \operatorname{sm}\!\left( \frac{Q K^T}{\sqrt{d_k}} \right) V ,
$$

wobei Queries $Q$, Keys $K$ und Values $V$ lineare Projektionen der Token-Vektoren sind: Jedes Token „fragt“ mit seiner Query alle anderen Tokens, vergleicht sie mit deren Keys (Skalarprodukt, Softmax $\to$ Gewichte) und sammelt eine gewichtete Summe ihrer Values ein. Das ist eine Schicht, in der jedes Token von jedem anderen abhängt – ohne Reihenfolge, daher die Positionskodierung – und die vollständig parallel berechnet werden kann. Wir implementieren keine Transformer in dieser Vorlesung; im Kapitel [„LLMs benutzen“](23-llms-benutzen.md) benutzen wir sie.

Das Architekturbild ist Figure 1 in Vaswani et al., *Attention Is All You Need* ([arXiv:1706.03762](https://arxiv.org/abs/1706.03762)): links der Encoder-Stapel, rechts der Decoder-Stapel, dazwischen die Cross-Attention. Eine annotierte, ausführbare Fassung ist [The Annotated Transformer](https://nlp.seas.harvard.edu/annotated-transformer/).

## Historie: BLEU (2001)

Vorgestellt wurde diese Architektur 2017 als Übersetzungsmodell, und ihr Vorsprung stand in einer einzigen Zahl: dem BLEU-Score, einem Maß von 2001. Dieser Abschnitt und der nächste handeln davon.

Um Übersetzungsmodelle zu vergleichen, braucht man ein Maß. Papineni et al., [*BLEU: a Method for Automatic Evaluation of Machine Translation*](https://hdl.handle.net/10.3115/1073083.1073135) (2001 als IBM-Bericht, ACL 2002): „Human evaluations of machine translation are extensive but expensive. […] We propose a method of automatic machine translation evaluation that is quick, inexpensive, and language-independent, that correlates highly with human evaluation.“ Die Grundidee: „The closer a machine translation is to a professional human translation, the better it is.“

Der **BLEU-Score** (bilingual evaluation understudy) zwischen 0 und 1 (auch skaliert 0–10 oder 0–100) ist das geometrische Mittel aus den $n$-Gramm-Präzisionsscores der Maschinenübersetzung relativ zu einer menschlichen Referenzübersetzung, multipliziert mit einem Strafterm für zu kurze Übersetzungen (*brevity penalty*): $\mathrm{BP} = 1$, wenn die Maschinenübersetzung mindestens so lang ist wie die Referenz, sonst $e^{1 - r/c}$ mit Referenzlänge $r$ und Länge $c$ der Maschinenübersetzung. Die $n$-Gramm-Präzision ist die Anzahl (mit Mehrfachzählung, aber gedeckelt durch die Referenz) der $n$-Gramme, die in der Maschinenübersetzung vorkommen und in der Referenzübersetzung, normiert mit der Anzahl der $n$-Gramme der Maschinenübersetzung. Für BLEU ist $n = 1, 2, 3, 4$ üblich. Zu lange Übersetzungen braucht man nicht extra zu bestrafen: Überzählige $n$-Gramme stehen im Nenner der Präzision und drücken sie von selbst.

## Historie: NeurIPS 2017

Vaswani et al., [*Attention Is All You Need*](https://arxiv.org/abs/1706.03762) (NeurIPS 2017): „The dominant sequence transduction models are based on complex recurrent or convolutional neural networks in an encoder-decoder configuration. The best performing models also connect the encoder and decoder through an attention mechanism. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely. […] Our model achieves 28.4 BLEU on the WMT 2014 English-to-German translation task, improving over the existing best results, including ensembles by over 2 BLEU. […] a new single-model state-of-the-art BLEU score of 41.8 after training for 3.5 days on eight GPUs.“

Zur Einordnung: WMT = Workshop on Statistical Machine Translation, Task und Datensatz; die Challenge läuft bis heute jährlich weiter; sacreBLEU als Standard-Implementierung; 41.8 „BLEU“ = 0,418 BLEU. Und das WMT19-Modell aus dem [Kapitel „Vortrainierte Modelle“](../part-grundlagen/04-vortrainierte-modelle.md) ist genau ein Nachfolger davon.

## Konkrete Modelle mit Transformern

**GPT** (Generative Pretrained Transformer): Trainiert unsupervised auf gigantischen Textmassen (präziser: self-supervised); BPE (Byte Pair Encoding) als Tokenization-Schema; sehr große Modelle (= sehr viele Layer, sehr viele Parameter); gelernte Positionskodierung, begrenzter Kontext; **Decoder-only**: das nächste Token vorhersagen. Varianten: GPT-2, GPT-J, GPT-NeoX, Llama 1/2/3, und nichtöffentlich GPT-3, 3.5, 4, etc.

**Byte Pair Encoding (BPE)**: ein Tokenization-Schema ([Gage 1994](https://jacobfilipp.com/DrDobbs/articles/CUJ/1994/9402/gage/gage.htm), ursprünglich zur Datenkompression; für Wortteile in der Übersetzung [Sennrich et al. 2016](https://arxiv.org/abs/1508.07909)). BPE baut auf einem Tokenizer auf, meist Token = Byte oder Character. Algorithmus:

1. Zähle, wie oft jedes benachbarte Tokenpaar im Korpus vorkommt.
2. Nimm das **häufigste Paar** und ersetze jedes Vorkommen durch ein einzelnes neues
   Token; das Vokabular wächst um eins.
3. Zurück zu Schritt 1 – bis es genug verschiedene Token gibt.

Die Vokabulargröße bei GPT-4s BPE „tiktoken“ ist z.B. 100 256; durchschnittlich entspricht ein Token etwa 4 Bytes. Häufige Wörter werden zu einem Token, seltene in Silben oder Buchstaben zerlegt – das ist die „flexible $n$“-Antwort auf die Tokenisierungsfrage aus dem letzten Kapitel.

**NanoGPT**: Visualisierung und Erklärung, Layer für Layer, von Brendan Bycroft: [bbycroft.net/llm](https://bbycroft.net/llm).

**BERT** (Bidirectional Encoder Representations from Transformers): **Encoder-only** (nicht zwangsläufig generativ); Tokenization auf Subwort-Level (WordPiece); Training mit 2 Tasks: Masked Language Modeling (ähnlich wie bei word2vec, aber mit Kontext in beide Richtungen) und „nächsten Satz vorhersagen“. Bei gleicher Modellgröße besser als GPT für manche Tasks (Klassifikation, Embeddings). Varianten: RoBERTa, ALBERT, DistilBERT.

**ViT** (Vision Transformer, Dosovitskiy et al., [„An Image is Worth 16x16 Words“](https://arxiv.org/abs/2010.11929), ICLR 2021): Das Bild wird grob gerastert in „Patches“ aufgeteilt; jeder Patch (= Token) wird in einen Vektor umgewandelt; Positionskodierung für 2D-Position statt 1D wie bei Text; ansonsten „klassischer“ Transformer. Für Klassifikationsaufgaben manchmal besser als CNNs, die Faltungsnetze aus dem [nächsten Kapitel](21-faltung-cnn.md).

## Implementierung des Transformers

Alexander Rush et al.: [*The Annotated Transformer*](https://nlp.seas.harvard.edu/annotated-transformer/) (updated 2022 edition) – der Artikel „Attention is all you need“ zusammen mit Codeschnipseln und einigen Kommentaren. Für Verrückte oder sehr Interessierte: [„I made a transformer by hand (no training!)“](https://vgel.me/posts/handmade-transformer/) von Theia Vogel (2023), mit sorgfältig von Hand bestimmten Gewichten – die Fortsetzung unseres „Parameter von Hand wählen“ aus dem [Kapitel „Netze von Hand bauen“](../part-lernen/12-netze-von-hand.md). Wer Attention selbst programmieren will, Schritt für Schritt in PyTorch: Sebastian Raschka, [*Understanding and Coding Self-Attention, Multi-Head Attention, Causal-Attention, and Cross-Attention in LLMs*](https://magazine.sebastianraschka.com/p/understanding-and-coding-self-attention) (2024), und ausführlicher sein Buch [*Build a Large Language Model (From Scratch)*](https://www.manning.com/books/build-a-large-language-model-from-scratch) (Manning 2024), dessen Code [frei auf GitHub](https://github.com/rasbt/LLMs-from-scratch) liegt.

## Übung

Drei Token mit Query-Key-Skalarprodukten $q \cdot k_1 = 2$, $q \cdot k_2 = 2$,
$q \cdot k_3 = 0$ und Values $v_1 = 1$, $v_2 = 3$, $v_3 = 10$.

1. Berechnen Sie die Attention-Gewichte mit Softmax (ohne Skalierung) und daraus die
   Ausgabe.
   *Tipp: Zwei der drei Exponenten sind gleich; $e^2 \approx 7{,}39$.*
2. Die Gewichte müssen sich zu 1 summieren – prüfen Sie das nach.
3. Warum braucht ein Transformer Positionsembeddings, ein RNN aber nicht?

*Antwortprobe: Das dritte Gewicht ist kleiner als $\tfrac1{10}$, aber nicht null, und die
Ausgabe bleibt trotz $v_3 = 10$ unter $2{,}6$.*

:::{admonition} Weiterlesen
:class: seealso
Prince, [*UDL*](https://udlbook.github.io/udlbook/), Kap. 12 (Transformers). Das Buch ist frei verfügbar, siehe [Über dieses Skript](../README.md).

**Im Kapitel zitiert:**

* Vaswani et al.: [*Attention Is All You Need*](https://arxiv.org/abs/1706.03762), NeurIPS 2017.
* Papineni, Roukos, Ward, Zhu: [*BLEU: a Method for Automatic Evaluation of Machine Translation*](https://hdl.handle.net/10.3115/1073083.1073135), ACL 2002.
* Gage: [*A New Algorithm for Data Compression*](https://jacobfilipp.com/DrDobbs/articles/CUJ/1994/9402/gage/gage.htm), C Users Journal 12(2), 1994.
* Sennrich, Haddow, Birch: [*Neural Machine Translation of Rare Words with Subword Units*](https://arxiv.org/abs/1508.07909), ACL 2016.
* Dosovitskiy et al.: [*An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale*](https://arxiv.org/abs/2010.11929), ICLR 2021.
* Rush et al.: [*The Annotated Transformer*](https://nlp.seas.harvard.edu/annotated-transformer/), Ausgabe 2022.
* Vogel: [*I made a transformer by hand (no training!)*](https://vgel.me/posts/handmade-transformer/), 2023.
* Raschka: [*Understanding and Coding Self-Attention, Multi-Head Attention, Causal-Attention, and Cross-Attention in LLMs*](https://magazine.sebastianraschka.com/p/understanding-and-coding-self-attention), Ahead of AI, 2024 – Attention Schritt für Schritt in PyTorch, frei lesbar.
* Raschka: [*Build a Large Language Model (From Scratch)*](https://www.manning.com/books/build-a-large-language-model-from-scratch), Manning 2024; der Code ist frei: [github.com/rasbt/LLMs-from-scratch](https://github.com/rasbt/LLMs-from-scratch).

**Zum Ausprobieren:**

* [Transformer Explainer](https://poloclub.github.io/transformer-explainer/) (Polo Club, Georgia Tech) – ein echtes GPT-2 im Browser: Satz eintippen und Query, Key, Value und die Attention-Gewichte Schicht für Schicht ansehen. Läuft im Browser, nichts zu installieren.

Die Begriffe dieses Kapitels in je ein bis drei Sätzen: [Glossar zur Klausurvorbereitung](../glossar.md).
:::

*Sitzt dieses Kapitel? [Prüfen Sie sich im Assessment-Center](https://assess.konradvoelkel.com/eidl/transformer/): Multiple-Choice-Fragen mit Rückmeldung, Ihre Antworten bleiben im Browser.*

*Frage zu diesem Kapitel? Im [Forum zum Skript](https://hai.konradvoelkel.com/eidl/f/kapitel/transformer/); fragen kann, wer den Kurscode aus ILIAS hat, mitlesen können alle.*

*Dieses Kapitel gehört zu [Einführung in Deep Learning](../index.md), dem Vorlesungsskript zur gleichnamigen Vorlesung im Bachelor Informatik an der Heinrich-Heine-Universität Düsseldorf, von Konrad Völkel; frei unter CC BY-SA 4.0. [Über dieses Skript, Zitiervorschlag und Quelltext](../README.md)*
