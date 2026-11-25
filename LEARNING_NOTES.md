# Meine Lernnotizen: Equity Backtesting Framework

Diese Datei ist dein Studienleitfaden. Sie erklärt nicht nur, **was** im Code steht, sondern auch **warum** die wichtigsten Entscheidungen getroffen wurden. Die öffentliche Projektdokumentation ist englisch; diese Lernunterlagen sind bewusst auf Deutsch.

## 1. Das Projekt in einfachen Worten

Das Projekt beantwortet die Frage:

> Wie hätte sich eine systematische Handelsregel unter klar definierten Annahmen entwickelt, wenn man historische beziehungsweise simulierte Preise durch eine reproduzierbare Backtesting-Pipeline schickt?

Die Beispielregel ist ein SMA-Crossover:

- Ein kurzer gleitender Durchschnitt misst den jüngeren Preistrend.
- Ein langer gleitender Durchschnitt misst den längerfristigen Preistrend.
- Ist der kurze Durchschnitt höher, wird der Vermögenswert gehalten.
- Andernfalls ist die Position in diesem Vermögenswert null.
- Alle aktiven Vermögenswerte erhalten gleiche Gewichte.
- Wenn nichts aktiv ist, hält das Portfolio Cash.

Das eigentliche Lernziel ist nicht, mit dieser einfachen Regel reich zu werden. Das Lernziel ist eine **saubere, überprüfbare und erweiterbare Backtesting-Architektur**.

## 2. Der komplette Datenfluss

```text
Preise
  → Daten validieren
  → gleitende Durchschnitte berechnen
  → Zielgewichte bestimmen
  → Zielgewichte um eine Periode verzögern
  → Portfolio-Renditen berechnen
  → Gewichte nach Kursbewegungen driften lassen
  → Umschichtungen und Transaktionskosten berechnen
  → Nettorenditen und Benchmark vergleichen
  → In-Sample-/Out-of-Sample-Kennzahlen und Grafiken speichern
```

Wenn du im Interview nur einen Ablauf erklärst, dann diesen.

## 3. Warum die Daten zuerst validiert werden

`data.py` verlangt eine Preistabelle mit:

- einem `DatetimeIndex`,
- einer Spalte pro Vermögenswert,
- positiven und endlichen Preisen,
- keinen fehlenden Werten,
- keinen doppelten Datumsangaben,
- mindestens zwei Zeitpunkten und einem Vermögenswert.

Das ist wichtig, weil ein Backtest sonst scheinbar plausible Resultate aus fehlerhaften Daten erzeugen kann. Ein fehlender Preis wird nicht einfach automatisch aufgefüllt. Stattdessen wird der Fehler sichtbar gemacht.

**Merksatz:** Erst Datenfehler verstecken und danach Renditen zu analysieren ist keine saubere Research-Pipeline.

## 4. Look-ahead Bias und die Verzögerung um eine Periode

### Das Problem

Angenommen, eine Aktie steigt heute von 100 auf 110. Du berechnest mit dem heutigen Schlusskurs ein Kaufsignal und lässt die Position trotzdem schon die heutige Rendite von 10 % verdienen. Dann hast du Informationen aus dem Ende der Periode verwendet, um eine Entscheidung am Anfang der Periode zu treffen. Das ist Look-ahead Bias.

### Die Lösung im Projekt

Ein Zielgewicht, das mit den Informationen bei Schlusskurs \(t\) berechnet wird, verdient erst die Rendite von \(t\) nach \(t+1\).

```text
Schlusskurs Montag:    Signal wird berechnet
Rendite Dienstag:      Position kann verdienen
```

Deshalb testet `test_target_weights_are_applied_one_period_later` genau diese Ausrichtung.

### Die verbleibende Einschränkung

Ein Signal aus dem Schlusskurs und eine Ausführung exakt zum selben Schlusskurs sind in der Praxis idealisiert. Ein realistischeres Modell könnte Eröffnungskurse, Verzögerungen, Spreads und Slippage verwenden. Die Verschiebung verhindert den direkten Datenfehler, macht die Ausführung aber nicht perfekt realistisch.

## 5. Was „drift-aware turnover“ bedeutet

Angenommen, zwei Vermögenswerte haben jeweils ein Zielgewicht von 50 %. Danach steigt A um 10 %, B bleibt unverändert.

Vor der nächsten Umschichtung sind die tatsächlichen Gewichte ungefähr:

- A: 52,38 %,
- B: 47,62 %.

Wenn du wieder 50/50 herstellen möchtest, musst du handeln. Ein Vergleich nur der alten und neuen **Zielgewichte** würde dagegen 50/50 mit 50/50 vergleichen und fälschlich null Umschichtung erkennen.

Die Engine berechnet deshalb zuerst die durch Renditen veränderten Bestände und vergleicht diese mit dem nächsten Ziel. Die Summe der absoluten Änderungen über die Vermögenswerte heißt hier Turnover.

**Merksatz:** Gleiche Zielgewichte bedeuten nicht automatisch, dass nicht gehandelt werden muss.

## 6. Transaktionskosten

Die Konfiguration verwendet 10 Basispunkte:

```text
10 bps = 0,10 % = 0,001 als Dezimalzahl
```

Die Kosten einer Periode sind:

```text
Kosten = 0,001 × Turnover
Nettorendite = Bruttorendite − Kosten
```

Beim ersten Einstieg aus Cash in ein vollständig investiertes Portfolio beträgt der Turnover 1. Die initiale Kostenbelastung ist daher 0,1 % des Modellportfolios.

Dieses Modell ist bewusst einfach. Es enthält keine variablen Spreads, keinen nichtlinearen Market Impact, keine Steuern und keine Mindestordergrößen. Der abschließende Verkauf des Portfolios wird nicht belastet.

## 7. Bruttorendite, Nettorendite und Compounding

Die Bruttorendite entsteht aus den angelegten Gewichten und den Renditen der Vermögenswerte. Die Nettorendite zieht die modellierten Handelskosten ab.

Renditen über mehrere Perioden werden nicht einfach addiert, sondern verzinst:

```text
Endvermögen = (1 + r₁) × (1 + r₂) × ... × (1 + rₙ)
```

Beispiel:

```text
+10 % und danach −5 %:
1,10 × 0,95 = 1,045
Gesamtrendite = +4,5 %, nicht +5 %.
```

Genau das prüft einer der Metriktests.

## 8. Die Benchmark

Die Benchmark investiert am Anfang gleich gewichtet in alle Vermögenswerte und lässt die Positionen danach ohne Umschichtung laufen. Das ist **Buy and Hold**, nicht tägliches Rebalancing.

Die Strategie kann dagegen:

- in Cash gehen,
- aktiv umschichten,
- gleiche Zielgewichte wiederherstellen,
- Transaktionskosten bezahlen.

Der Vergleich ist deshalb nützlich, aber nicht perfekt kontrolliert. Eine zusätzliche täglich gleich gewichtete oder volatilitätsangepasste Benchmark könnte später mehr Erkenntnisse liefern.

## 9. In-Sample und Out-of-Sample

Das Projekt trennt die Renditen zeitlich:

- bis 31. Dezember 2021: In-Sample,
- danach: Out-of-Sample.

Eine zeitliche Trennung ist für Finanzdaten sinnvoll, weil zufälliges Mischen zeitliche Abhängigkeiten und Zukunftsinformationen zerstören kann.

Wichtig: Die Aufteilung allein ist kein vollständiger Beweis gegen Overfitting. Wenn du viele Parameter am Out-of-Sample-Zeitraum ausprobierst und danach den besten Bericht veröffentlichst, wurde dieser Zeitraum indirekt zum Training verwendet.

Im aktuellen Demo wurden keine Parameter optimiert. Die Trennung demonstriert deshalb vor allem die Auswertungslogik.

## 10. Die wichtigsten Kennzahlen

### Total Return

Gesamte prozentuale Vermögensveränderung über den Zeitraum.

### Annualized Return

Übersetzt die geometrische Gesamtrendite in eine jährliche Rate. Bei kurzen oder extremen Zeiträumen kann sie irreführend wirken.

### Annualized Volatility

Standardabweichung der Tagesrenditen multipliziert mit \(\sqrt{252}\). Die Zahl 252 steht für die angenommenen Handelstage pro Jahr.

### Sharpe Ratio

Hier: durchschnittliche Tagesrendite geteilt durch deren Standardabweichung, multipliziert mit \(\sqrt{252}\), ohne Abzug eines risikofreien Zinssatzes.

Eine höhere Sharpe Ratio ist nicht automatisch ein Beweis für eine gute Strategie. Verteilung, Stichprobenlänge, Autokorrelation und Datenqualität sind ebenfalls relevant.

### Maximum Drawdown

Der größte prozentuale Rückgang von einem früheren Vermögenshöchststand. Er beschreibt den Pfad und den zwischenzeitlichen Verlust, nicht nur das Endergebnis.

## 11. Die tatsächlichen Demo-Ergebnisse verstehen

Die synthetischen Beispieldaten erzeugen negative Renditen:

- Strategie über den gesamten Zeitraum: **−30,37 %**,
- Benchmark: **−39,26 %**,
- maximaler Drawdown der Strategie: **−38,87 %**,
- maximaler Drawdown der Benchmark: **−43,69 %**.

Die Strategie verliert hier weniger und hat einen kleineren Maximal-Drawdown. Trotzdem ist ihre annualisierte Volatilität über den gesamten Zeitraum etwas höher. Man darf daher nicht pauschal sagen, sie sei bei jeder Risikokennzahl besser.

Das Ergebnis wurde nicht durch Auswahl eines schöneren Zufalls-Seeds verändert. Das ist ein wichtiger Research-Grundsatz: Auch unattraktive Resultate bleiben sichtbar.

Da die Daten synthetisch sind, sagt das Ergebnis nichts darüber aus, ob SMA-Crossover an echten Märkten funktioniert.

## 12. Warum synthetische Daten verwendet werden

Vorteile:

- vollständig reproduzierbar,
- keine Datenlizenz oder Internetverbindung notwendig,
- keine versteckten Änderungen durch einen Datenanbieter,
- ideal für Softwaretests und Demonstrationen.

Nachteile:

- stark vereinfachtes Marktverhalten,
- keine echten Crashs, Delistings oder Handelsbeschränkungen,
- keine empirische Aussage über reale Alpha-Quellen.

Das Projekt kann über eine CSV auch reale Preise verarbeiten. Dann müssen zusätzlich Adjustierungen, Überlebensbias, Delistings und Point-in-Time-Universen behandelt werden.

## 13. Empfohlene Reihenfolge zum Lesen des Codes

1. `src/backtesting/data.py` – Welches Datenformat wird erwartet?
2. `src/backtesting/strategy.py` – Wie entstehen Zielgewichte?
3. `src/backtesting/engine.py` – Wie entstehen Renditen, Turnover und Kosten?
4. `src/backtesting/metrics.py` – Wie werden Kennzahlen berechnet?
5. `src/backtesting/cli.py` – Wie werden alle Schritte orchestriert?
6. `src/backtesting/reporting.py` – Wie entstehen die Grafiken?
7. `tests/` – Welche Fehler werden gezielt verhindert?

Die wichtigste Datei für technische Nachfragen ist `engine.py`.

## 14. Vier Study Sessions

### Session 1: Konzepte

Lies Abschnitte 1–10 und erkläre ohne Unterlagen:

- Look-ahead Bias,
- Turnover,
- Transaktionskosten,
- Benchmark,
- Drawdown.

### Session 2: Code

Verfolge einen einzelnen Tagesdurchlauf in `engine.py`. Erkläre, woher jedes Gewicht und jede Rendite kommt.

### Session 3: Ergebnisse und Kritik

Lies `docs/experiments.md` und formuliere drei zulässige sowie drei unzulässige Schlussfolgerungen.

### Session 4: Interview

Beantworte die Fragen in `INTERVIEW_PREP.md` zunächst schriftlich und dann laut in maximal zwei Minuten pro Antwort.

## 15. Häufige Missverständnisse

- **„Ein positiver Backtest beweist Alpha.“** Nein, besonders nicht mit synthetischen Daten oder nach Parameteroptimierung.
- **„Ein Shift löst alle Ausführungsprobleme.“** Nein, er verhindert nur den direkten Same-Bar-Fehler.
- **„Keine Signaländerung bedeutet keinen Handel.“** Nicht bei Zielgewichten, weil Bestände driften.
- **„Out-of-Sample ist automatisch unangetastet.“** Nur wenn es nicht für wiederholte Entscheidungen verwendet wird.
- **„Weniger Verlust bedeutet positive Rendite.“** Nein, beide Serien können gleichzeitig negativ sein.
- **„Synthetische Daten sind nutzlos.“** Für Softwaretests sind sie sehr nützlich, nur nicht für empirische Marktbehauptungen.

## 16. Platz für deine eigenen Notizen

Ergänze beim Studium in deinen eigenen Worten:

```text
Die drei wichtigsten Konzepte:

1.
2.
3.

Die wichtigste Designentscheidung:

Die größte Limitation:

Eine sinnvolle Erweiterung:

Fragen, die ich noch nicht sicher beantworten kann:
```
