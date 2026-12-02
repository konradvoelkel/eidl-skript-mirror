---
title: "Autoencoder"
description: "Autoencoder: Lernen ohne Label, Encoder und Decoder mit Flaschenhals, ein Autoencoder für MNIST in PyTorch, Varianten wie Denoising und Sparse Autoencoder."
short_title: "Autoencoder"
---

# Autoencoder

Ein Autoencoder lernt ohne Label: Er presst einen Datenpunkt durch einen Flaschenhals
und soll ihn danach wieder herstellen. Was im Flaschenhals ankommt, ist eine gelernte
Repräsentation der Daten. Hier entsteht einer für MNIST in PyTorch, dazu die Varianten,
die man in der Praxis antrifft.

*Setzt voraus: [Loss-Funktionen und Maximum Likelihood](../part-lernen/07-loss-funktionen-maximum-likelihood.md)
und das Bauen eines Netzes in PyTorch aus dem
[Kapitel „Netze von Hand bauen“](../part-lernen/12-netze-von-hand.md).*

[Vorlesungsaufzeichnung VL 8: Autoencoder](https://media.hhu.de/video/einfuehrung-in-deep-learning-202627-vl-8-autoencoder/92b8ab95dc12cac0a65175785adba9bc)

:::{anywidget} ../widgets/mediathek.mjs
{url: 'https://media.hhu.de/video/einfuehrung-in-deep-learning-202627-vl-8-autoencoder/92b8ab95dc12cac0a65175785adba9bc'}
:::

[Folien VL 8, S. 2–37](https://eidl-skript-131e30.pages.cs.uni-duesseldorf.de/folien/vl08.pdf#page=2)

## Lernen ohne Label

### Im Kontrast zu unserem bisherigen Vorgehen

Bisher haben wir ein Neuron oder ein neuronales Netz zur Klassifikation oder Regression verwendet: Eine nicht bekannte Funktion $f$, für die wir manche Werte kennen (Label $y = f(x)$ für Trainingsdaten $(x, y)$), wollen wir mit dem Modell „schätzen“. Was, wenn wir keine Label haben?

### Herleitung zur abstrakten Idee

Ohne Label müssen wir den Output des neuronalen Netzes anders bewerten. Wie Erfolg messen? Welches Ziel ist im Training noch sinnvoll?

Ein mögliches Ziel: **Transformation der Eingabe in ein anderes Koordinatensystem** (Feature Extraction). Das kann man rückgängig machen – und messen, wie gut das klappt. Abstrakt: $f$ ist nicht bekannt, aber $g \circ f$ ist bekannt, nämlich $g(f(x)) = x$. Hier heißt $f$ **Encoder** und $g$ **Decoder**, und $g \circ f$ soll die Identität sein.

Das allein wäre trivial ($f = g = \operatorname{id}$). Interessant wird es mit einer Einschränkung: **Dimensionsreduktion**. Versuche, die Dimensionalität zu reduzieren ohne Informationsverlust – transformiere die Eingabe in ein *kleineres* Koordinatensystem, sodass man es trotzdem rückgängig machen kann. Der Encoder $f \colon \mathbb{R}^D \to \mathbb{R}^L$ mit $L \ll D$ muss dann lernen, was an den Daten wesentlich ist.

### Loss-Funktion

Trainingsziel: Output so ähnlich wie möglich zum Input (**Rekonstruktion**). Vergleiche Input mit Output, z.B. über die mittlere quadratische Abweichung der Pixelwerte:

$$
L(x; f, g) = \frac1N \sum_{i=1}^N \bigl\| x_i - g(f(x_i)) \bigr\|^2 .
$$

Der Autoencoder ist also ein neuronales Netz mit einem „Flaschenhals“ in der Mitte, trainiert mit MSE zwischen Ein- und Ausgabe – und die Label sind die Eingaben selbst. Man nennt das auch *self-supervised*.

:::{figure} ../images/vl06-autoencoder-schema.png
:width: 90%

Autoencoder schematisch: Encoder, Flaschenhals (latenter Vektor), Decoder.
:::

Im Vergleich zur Dimensionsreduktion mit PCA: Ist der Autoencoder linear (keine Aktivierungsfunktionen), so findet er denselben Unterraum wie PCA. Mit Nichtlinearitäten kann er gekrümmte Strukturen in den Daten erfassen, die PCA verfehlt, und rekonstruiert z.B. Bilder bei gleicher Dimension des Flaschenhalses deutlich besser.

:::{figure} ../images/vl06-ae-vs-pca.png
:width: 90%
:alt: Drei Zeilen kleiner Ziffernbilder: oben die Originale, darunter zweimal die Rekonstruktionen, die zweite erkennbar schärfer.

Rekonstruktion von 8×8-Ziffern aus scikit-learn durch PCA mit 4 Komponenten und durch einen kleinen Autoencoder mit $L = 4$ (erzeugt mit `sklearn.neural_network.MLPRegressor`).
:::

## Autoencoder für MNIST

### Das Autoencoder-Layout

Noch einmal genauer: Ein Autoencoder ist eine Regression mit Input $x$, einem Vektor der Länge $D$. Der **Encoder** reduziert in mehreren Schichten von Dimension $D$ auf Dimension $L$, der **Decoder** erhöht in mehreren Schichten von Dimension $L$ zurück auf Dimension $D$. Input und Output liegen im „Datenraum“ (bei Bildern: „Pixelraum“, pixel space); die Flaschenhals-Schicht der Dimension $L$ ist der **latente Raum** (latent space).

### Anwendungsbeispiel: MNIST

MNIST besteht aus $28 \times 28$ Graustufen-Bildern handgeschriebener Ziffern 0–9, mit Label; 60 000 Trainings- und 10 000 Testbilder. Mögliche Tasks:

* Unsupervised: Kompression der Bilder. Autoencoder = Encoder + Decoder, der Encoder ist der Kompressor.
* Unsupervised: neue Bilder generieren. Die Verteilung der Punkte im latenten Raum modellieren, sampeln, dekodieren – dazu mehr im nächsten Kapitel (VAE).
* Supervised: Klassifikation.
* Supervised: neue Bilder mit vorgegebener Ziffer generieren.

Zunächst: Kompression und Klassifikation, mit den Zielen *Accuracy erhöhen* und *Overfitten vermeiden*. Variationsmöglichkeiten dafür gibt es an drei Stellen: die Daten modifizieren (putzen?), die Modellarchitektur (tiefer?), und die Trainings-Hyperparameter (wie genau wird gelernt?).

### Code-Beispiel: Modellarchitektur

Ein Autoencoder in PyTorch ist ein `nn.Module` mit zwei `nn.Sequential`-Blöcken. Schematisch:

```python
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

device = torch.device("cuda") if torch.cuda.is_available() else torch.device("cpu")
IMAGESIZE = 28

class Autoencoder(nn.Module):
    def __init__(self, latent_dim=12):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(IMAGESIZE**2, 256), nn.ReLU(True),
            nn.Linear(256, 64), nn.ReLU(True),
            nn.Linear(64, latent_dim),
        )
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 64), nn.ReLU(True),
            nn.Linear(64, 256), nn.ReLU(True),
            nn.Linear(256, IMAGESIZE**2), nn.Sigmoid(),
        )

    def forward(self, x):
        latent = self.encoder(x)
        return latent, self.decoder(latent)
```

Das Sigmoid am Ende des Decoders sorgt dafür, dass die Ausgabe wie Pixelwerte in $[0, 1]$ liegt. Man kann auch dem Encoder ein Sigmoid ans Ende setzen; nötig ist das erst für den Sparse Autoencoder weiter unten, dessen Strafterm latente Werte in $[0, 1]$ voraussetzt. Die Architektur lässt sich mit [Netron](https://netron.app) visualisieren, nachdem man das Modell mit `torch.save(model, 'model.pth')` gespeichert hat.

### Code-Beispiel: Training

```python
transform_mnist = transforms.Compose([
    transforms.ToTensor(),
    transforms.Lambda(lambda x: x.view(-1)),   # 28x28 -> 784
])
mnist_data = datasets.MNIST(root='./data', train=True, download=True,
                            transform=transform_mnist)
data_loader = DataLoader(dataset=mnist_data, batch_size=512,
                         num_workers=8, shuffle=True)

model = Autoencoder(latent_dim=12).to(device)
reconstruction_criterion = nn.MSELoss()
optimizer = optim.SGD(model.parameters(), lr=1e-2)

for epoch in range(15):
    for img, labels in data_loader:
        img = img.to(device)
        latent, reconstructed = model(img)
        reconstruction_loss = reconstruction_criterion(reconstructed, img)
        loss = reconstruction_loss
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
```

Zum ersten Mal im Code (im [Kapitel „Tensoren“](../part-grundlagen/05-tensoren.md) nur erwähnt) sind `Dataset` und `DataLoader`: Der Datensatz liefert einzelne Samples (hier mit einer `transform`, die das Bild in einen Vektor der Länge 784 verwandelt), der Loader fasst sie zu zufällig gemischten Mini-Batches zusammen. Die Trainingsschleife selbst ist dieselbe wie immer, nur dass das Label das Bild selbst ist.

### Tricks beim Training

* **Mehr Epochen trainieren!** – aber nicht beliebig viele: Wenn der Loss auf dem Testset wieder *steigt*, während er auf den Trainingsdaten weiter sinkt, overfittet das Modell. **Early Stopping** heißt, an diesem Punkt aufzuhören (bzw. die Gewichte von dort zu behalten).
* **Data Augmentation**: die Trainingsdaten durch zufällige Transformationen vervielfachen, die das Label nicht ändern – Bilder leicht drehen, verschieben, spiegeln, verrauschen. Das Modell sieht nie zweimal dasselbe Bild und kann es nicht auswendig lernen; auch das ist Regularisierung.
* **Lernrate anpassen** – statt `lr=1e-3` mal mit `lr=1e-2` probieren.
* Die Gewichte können zu groß werden, dann kann man eine **L2-Regularisierung** nutzen, den *Weight Decay* (als Parameter für den Optimierer, wie die Lernrate): `weight_decay=1e-5`. Steht dort der Wert $\lambda$, so zählt der Optimierer zu jedem Gradienten $\lambda W$ dazu; das ist dasselbe, als stünde $\tfrac{\lambda}{2}\|W\|^2$ im Loss, und zieht die Gewichte bei jedem Schritt ein wenig Richtung null (bei SGD um den Faktor $1 - \rho\lambda$). Betroffen sind alle Parameter, die der Optimierer kennt, auch die Biases.
* SGD kann sehr langsam sein. Es gibt eine ganze Reihe von Tricks wie z.B. eine adaptive Lernrate und cleveres Mitteln über mehrere Batches hinweg, die in **Adam** implementiert sind: `optim.Adam(model.parameters(), lr=1e-3)`. Faustregel für den Rest des Kurses: Adam statt SGD, ohne dass wir Optimierer weiter vertiefen. Was Adam genau tut, steht im [Kapitel „Optimierer“](../part-architekturen-anwendungen/26-optimierer.md).
* Oft ist I/O oder die CPU ein Bottleneck beim Laden der Daten. Im Konstruktor des `DataLoader` mit anderen `batch_size`s experimentieren (im Zweifel mehr, bis Out of Memory), und mehrere CPU-Kerne zum Laden der Daten nutzen: `num_workers=8`.

## Label Autoencoder

### Supervised: Klassifikator

Ein „klassischer“ Klassifikator-Ansatz auf Basis des Autoencoders: Encoder vom Autoencoder, dann ein linearer Layer auf 10 Dimensionen. Dessen Ausgabe sind die **Logits**; erst ein Softmax darauf macht daraus Wahrscheinlichkeiten, und ein $\operatorname{argmax}$ dahinter die „harte“ Klassifikation.

Loss-Funktion: **Negative Log-Likelihood** = Kreuzentropie $\mathrel{\hat=}$ Kullback-Leibler-Divergenz zwischen echten Labels und Vorhersage (siehe [Kapitel „Loss-Funktionen und Maximum Likelihood“](../part-lernen/07-loss-funktionen-maximum-likelihood.md)). Das ist der *classification loss*, im Gegensatz zum *reconstruction loss*. In PyTorch: `nn.CrossEntropyLoss()`, das Softmax und NLL in einem Schritt (numerisch stabiler) berechnet und direkt auf die Logits angewendet wird. **Deshalb gehört das Softmax nicht ins Modell**, wenn man diese Loss-Funktion benutzt – sonst wird zweimal normiert, die Verteilung wird flach und das Training langsam. Erst bei der Inferenz, wenn man Wahrscheinlichkeiten sehen will, wendet man `torch.softmax` von Hand an.

### Beides zugleich: ein Encoder, zwei Köpfe

Warum nicht beides? Encoder vom Autoencoder, darauf der lineare Layer auf 10 Dimensionen (Logits) – und *daneben* der Decoder vom Autoencoder. Input ist ein Bild, Output sind Rekonstruktion und Label-Vorhersage, und die Loss-Funktion ist

$$
L = \text{reconstruction\_loss} + \text{classification\_loss}.
$$

Der Encoder muss jetzt einen latenten Raum finden, der *beides* kann: das Bild rekonstruieren und die Ziffer erkennen. Die Rekonstruktion wirkt dabei wie eine Regularisierung des Klassifikators – der latente Raum darf nichts Wichtiges wegwerfen.

:::{figure} ../images/vl07-label-autoencoder.png
:width: 90%

Label Autoencoder: ein Encoder, zwei Köpfe, zwei Loss-Terme.
:::

### Tricks bei der Modellarchitektur

* **Mehr Layer!**
* Dem Problem sterbender Neuronen entgegenwirken mit anderen Aktivierungsfunktionen als ReLU, z.B. dem **Swish** (in PyTorch `nn.SiLU`).
* **Dropout-Layer**: Zufällig ein paar Einträge des eingehenden Vektors auf $0$ setzen (`nn.Dropout(0.3)` setzt 30 % auf null, nur während des Trainings). Verhindert zu starke Konzentration auf einige wenige Neuronen und wirkt gegen Overfitting.
* **Batch-Normalization-Layer** (`nn.BatchNorm1d`): Die Ausgabe des vorigen Layers wird in jedem Batch pro Merkmal standardisiert, d.h. Mittelwert abziehen und durch die Standardabweichung teilen, beides über den Batch berechnet. Danach hat jedes Merkmal im Batch Mittelwert $0$ und Varianz $1$ – normalverteilt ist es deshalb nicht, die Form der Verteilung bleibt. Anschließend skaliert und verschiebt der Layer mit erlernbaren Gewichten, kann also auch einen anderen Mittelwert und eine andere Varianz einstellen. Bei der Inferenz nimmt er statt der Batch-Werte die im Training mitgeführten gleitenden Mittelwerte. Theoretisch etwas kompliziert (wieso es nützt), praktisch sehr nützlich.

## Autoencoder-Varianten

Zur Erinnerung: Ein Autoencoder besteht aus Encoder $\mathbb{R}^D \to \mathbb{R}^L$ und Decoder $\mathbb{R}^L \to \mathbb{R}^D$, mit dem latenten Raum der Dimension $L$ als Flaschenhals. In diesem Abschnitt variieren wir die Loss-Funktion und die Eingabe, und sehen, was das mit dem latenten Raum macht.

### Sparse Autoencoder

Idee: die Loss-Funktion um **Strafterme** ergänzen. Hier: dafür sorgen, dass ein latenter Vektor *dünn besetzt* (sparse) ist, also die meisten Einträge nahe $0$ sind.

Lösung: Unter der Annahme, dass die latenten Vektoren Einträge in $[0, 1]$ haben (z.B. durch ein Sigmoid am Ende des Encoders), betrachten wir für jede latente Dimension $j$ die mittlere Aktivierung $\hat\varrho_j$ über den Batch und bestrafen die Kullback-Leibler-Divergenz zwischen der Bernoulli-Verteilung mit Wahrscheinlichkeit $\varrho = 0{,}1$ und der Bernoulli-Verteilung mit Wahrscheinlichkeit $\hat\varrho_j$:

$$
L_{\text{sparse}} = \sum_{j=1}^L D_{KL}\bigl(\operatorname{Ber}(\varrho) \,\|\, \operatorname{Ber}(\hat\varrho_j)\bigr)
= \sum_{j=1}^L \left( \varrho \ln\frac{\varrho}{\hat\varrho_j} + (1 - \varrho) \ln\frac{1 - \varrho}{1 - \hat\varrho_j} \right).
$$

Der Term ist $0$ genau dann, wenn jede latente Dimension im Mittel nur zu 10 % „an“ ist. Im Code muss er ausdrücklich zum Rekonstruktions-Loss addiert werden, `loss = reconstruction_loss + beta * sparsity_loss`; eine Funktion, die ihn nur berechnet, ändert am Training nichts. Dense latents nutzen alle Dimensionen für jeden Datenpunkt; sparse latents verteilen die Datenpunkte auf wenige aktive Dimensionen, was die einzelnen Dimensionen interpretierbarer macht.

:::{figure} ../images/vl08-sparse-vs-dense.png
:width: 90%

Latente Vektoren von fünf Datenpunkten (Zeilen), 16 Dimensionen (Spalten): dicht besetzt vs. dünn besetzt.
:::

### Denoising Autoencoder

Idee: Daten nicht putzen, sondern *verschmutzen*. Noise $\varepsilon$ generieren, auf die Daten addieren, $x_{\text{noisy}} = x + \varepsilon$, und das als Input für den Autoencoder verwenden. Die Loss-Funktion vergleicht aber $\operatorname{dec}(\operatorname{enc}(x_{\text{noisy}}))$ mit dem *sauberen* $x$:

$$
L_{\text{denoise}} = \operatorname{MSE}\bigl(x,\ \operatorname{dec}(\operatorname{enc}(x + \varepsilon))\bigr).
$$

Das zwingt das Netzwerk dazu, einzelne Pixel nicht zu stark zu gewichten und eher globale Strukturen zu suchen – ein einzelner verrauschter Pixel darf die Rekonstruktion nicht kippen.

:::{figure} ../images/vl08-denoising-example.png
:width: 90%

Denoising Sparse Label Autoencoder auf MNIST (Musterlösung zu einem Übungsblatt, WiSe 2025/26): verrauschte Eingabe, Rekonstruktion, Original.
:::

:::{figure} ../images/vl08-dlae-loss-curve.png
:width: 90%

Dasselbe Modell: Loss-Kurve über die Epochen.
:::

:::{figure} ../images/vl08-dlae-latent-space.png
:width: 90%

Der latente Raum desselben Modells, per PCA auf zwei Dimensionen projiziert und nach Ziffer eingefärbt.
:::

Die drei Abbildungen oben stammen aus einem *Denoising Sparse Label Autoencoder* – alle Tricks auf einmal, mit SiLU, BatchNorm und Dropout: verrauschte Eingabe hinein, sauberes Bild und Ziffer heraus, dazu ein Sparsity-Strafterm auf dem latenten Vektor.

### Code-Beispiel: alle Varianten zugleich

Sparse, Denoising und der zweite Kopf schließen einander nicht aus – sie lassen sich in einem Modell kombinieren, und genau das ist der Code, aus dem die drei Abbildungen oben stammen. Gegenüber dem Autoencoder vom Anfang des Kapitels kommen dazu: Batch Normalization und Dropout im Encoder, SiLU statt ReLU, ein Sigmoid am Ende des Encoders (für den Sparsity-Term), ein zweiter Kopf für die Ziffer und Weight Decay im Optimierer.

```python
class DenoisingLabelAutoencoder(nn.Module):
    def __init__(self, latent_dim=12):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(IMAGESIZE**2, 256),
            nn.BatchNorm1d(256), nn.SiLU(True),
            nn.Linear(256, 128),
            nn.BatchNorm1d(128), nn.SiLU(True),
            nn.Dropout(0.3),
            nn.Linear(128, 64), nn.SiLU(True),
            nn.Dropout(0.2),
            nn.Linear(64, 32), nn.SiLU(True),
            nn.Dropout(0.1),
            nn.Linear(32, 16), nn.SiLU(True),
            nn.Linear(16, latent_dim),
            nn.Sigmoid(),
        )
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 16), nn.SiLU(True),
            nn.Linear(16, 32), nn.SiLU(True),
            nn.Linear(32, 64), nn.SiLU(True),
            nn.Linear(64, 128), nn.SiLU(True),
            nn.Linear(128, 256),
            nn.BatchNorm1d(256), nn.SiLU(True),
            nn.Linear(256, IMAGESIZE**2), nn.Sigmoid(),
        )
        self.label_predictor = nn.Sequential(
            nn.Linear(latent_dim, 10),
            nn.LogSoftmax(dim=1),
        )

    def forward(self, data):
        latent = self.encoder(data)
        return latent, self.decoder(latent), self.label_predictor(latent)
```

Das Training unterscheidet sich an drei Stellen vom Training oben: Das Modell bekommt das *verrauschte* Bild, verglichen wird mit dem sauberen, und der Loss hat drei Summanden.

```python
model = DenoisingLabelAutoencoder(latent_dim=12).to(device)
reconstruction_criterion = nn.MSELoss()
classification_criterion = nn.NLLLoss()
optimizer = optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-5)

def add_noise(inputs, noise_factor):
    noisy = inputs + noise_factor * torch.randn_like(inputs)
    return torch.clip(noisy, 0., 1.)

def kl_divergence(rho, rho_hat):
    return (rho * torch.log(rho / rho_hat)
            + (1 - rho) * torch.log((1 - rho) / (1 - rho_hat)))

rho, beta = 0.1, 1e-3

model.train()
for epoch in range(num_epochs):
    for img, labels in data_loader:
        img, labels = img.to(device), labels.to(device)
        noisy_img = add_noise(img, 0.3).to(device)
        latent, reconstructed, label_pred = model(noisy_img)
        rho_hat = torch.mean(latent, dim=0)
        sparsity_penalty = kl_divergence(rho, rho_hat).sum()
        loss = (reconstruction_criterion(reconstructed, img)
                + classification_criterion(label_pred, labels)
                + beta * sparsity_penalty)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
```

Zwei Stellen lohnen einen zweiten Blick. Der Klassifikationskopf endet auf `nn.LogSoftmax` und der Loss ist `nn.NLLLoss` – das ist dasselbe wie `nn.CrossEntropyLoss` auf den Logits, nur in zwei Schritten statt in einem. Und der Sparsity-Term steht *im* `loss`, mit dem `backward()` gerechnet wird; eine Funktion, die ihn nur berechnet und in eine Anzeigevariable addiert, ändert am Training nichts.

### Bisher, und was es bringt

Wir haben das Autoencoder-Design eingesetzt, um Bilder zu komprimieren (mit Sparsity Constraint), Bilder zu klassifizieren, Bilder zu entrauschen – und all das zusammen. Ein ML-System, welches diese Bilder verarbeiten soll, kann nun den fertig trainierten Encoder verwenden und direkt auf den Repräsentationen im Latent Space arbeiten. Das ist **Modularisierung im Training**: Der Encoder wird einmal trainiert und dann als Feature-Extraktor wiederverwendet.

Frage: Welche Struktur finden wir im Latent Space bzw. in den Latent Vectors der Daten? Die **Latent-Manifold-Hypothese** besagt, dass die Daten in $\mathbb{R}^D$ nahe einer niedrigdimensionalen gekrümmten Fläche (Mannigfaltigkeit) liegen und der latente Raum diese Fläche „flach“ parametrisiert. Dazu mehr im [Kapitel „Latente Räume geometrisch“](17-latente-raeume-geometrisch.md).

Später werden wir das Autoencoder-Design einsetzen, um Text (Strings) natürlicher Sprache zu kodieren, sodass die latente Repräsentation interessante Struktur aufweist – das ist word2vec ([Kapitel „word2vec“](16-word2vec.md)).

## Übung

Ein Autoencoder für MNIST: $784 \to 128 \to 32 \to 128 \to 784$, alle Layer voll
verbunden mit Bias.

1. Wie viele Parameter hat er? Wie viele davon im Encoder?
   *Tipp: Ein Layer $n \to m$ hat $n\cdot m + m$ Parameter.*
2. Beim Denoising-Autoencoder: Auf welche der beiden Größen – Eingabe oder Zielbild –
   kommt das Rauschen, und was wäre der Effekt, wenn man es auf die andere legte?

*Antwortprobe: Bei (1) liegt das Ergebnis zwischen 200 000 und 250 000.*

:::{admonition} Weiterlesen
:class: seealso
Prince, [*UDL*](https://udlbook.github.io/udlbook/), Kap. 14 (Unsupervised learning) als Einordnung; Deisenroth et al., [*MML*](https://mml-book.github.io/), Kap. 10 (PCA) für den linearen Fall. Beide Bücher sind frei verfügbar, siehe [Über dieses Skript](../README.md).

Die Begriffe dieses Kapitels in je ein bis drei Sätzen: [Glossar zur Klausurvorbereitung](../glossar.md).
:::

*Sitzt dieses Kapitel? [Prüfen Sie sich im Assessment-Center](https://assess.konradvoelkel.com/eidl/autoencoder/): Multiple-Choice-Fragen mit Rückmeldung, Ihre Antworten bleiben im Browser.*

*Frage zu diesem Kapitel? Im [Forum zum Skript](https://hai.konradvoelkel.com/eidl/f/kapitel/autoencoder/); fragen kann, wer den Kurscode aus ILIAS hat, mitlesen können alle.*

*Dieses Kapitel gehört zu [Einführung in Deep Learning](../index.md), dem Vorlesungsskript zur gleichnamigen Vorlesung im Bachelor Informatik an der Heinrich-Heine-Universität Düsseldorf, von Konrad Völkel; frei unter CC BY-SA 4.0. [Über dieses Skript, Zitiervorschlag und Quelltext](../README.md)*
