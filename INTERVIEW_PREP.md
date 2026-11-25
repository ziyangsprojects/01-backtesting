# Interviewvorbereitung: Equity Backtesting Framework

## 1. Kurzvorstellung auf Englisch

### 30-Sekunden-Version

“I built a modular Python backtesting framework for long-only multi-asset portfolios. The main focus is research correctness rather than return optimization. It includes delayed signal execution, drift-aware turnover, transaction costs, benchmark comparisons, temporal evaluation, and sixteen automated tests. The committed demo uses synthetic data, so I present it as a reproducible software and methodology project rather than a real-market performance claim.”

### Zwei-Minuten-Version

“The project starts with validated wide close-price data. The example strategy computes fast and slow moving averages and assigns equal weights to active assets, with cash as the residual allocation. Target weights are delayed by one period so that a signal based on a closing price cannot earn the return that has already occurred.

The engine then calculates portfolio returns and drifts holdings before measuring turnover for the next rebalance. Transaction costs are proportional to this drift-aware turnover. I compare the strategy with an initially equal-weighted buy-and-hold benchmark and report return, volatility, Sharpe ratio, and drawdown for in-sample, out-of-sample, and full periods.

I also added sixteen tests for data validation, timing, cost accounting, weight drift, metrics, and the complete command-line workflow. The demo uses deterministic synthetic prices and intentionally preserves negative results. My next step would be point-in-time real data, more realistic execution, and a proper walk-forward research protocol.”

## 2. Deutsche Struktur für die Projekterklärung

Wenn du frei erzählen sollst, verwende diese Reihenfolge:

1. **Zweck:** reproduzierbarer und überprüfbarer Backtest.
2. **Strategie:** SMA-Crossover mit Long/Cash-Allokation.
3. **Technik:** getrennte Module für Daten, Signale, Accounting, Kennzahlen und Reports.
4. **Research-Qualität:** Signalverzögerung, Drift, Kosten, Benchmark und Tests.
5. **Ergebnis:** negatives synthetisches Beispiel, kleinerer Verlust und Drawdown als Benchmark.
6. **Limitation:** keine reale Marktbehauptung, idealisierte Ausführung.
7. **Erweiterung:** reale Point-in-Time-Daten und realistischere Execution.

## 3. Wahrscheinliche Fragen und Antworten

### Frage 1: Warum hast du das Projekt gebaut?

**Antwort:** Ich wollte nicht nur eine Strategie plotten, sondern die Buchhaltung und Annahmen hinter einem Backtest sauber implementieren. Der Schwerpunkt liegt auf reproduzierbaren Datenflüssen, nachvollziehbaren Kosten und Tests gegen typische Fehler.

### Frage 2: Wie verhinderst du Look-ahead Bias?

**Antwort:** Zielgewichte aus Schlusskurs \(t\) werden erst für die Rendite bis \(t+1\) verwendet. Damit kann ein Signal nicht die Rendite verdienen, die bereits zur Berechnung des Signals geführt hat. Ein Integrationstest prüft diese Ausrichtung mit einem kleinen, manuell berechenbaren Beispiel.

### Frage 3: Ist damit jeder Look-ahead-Fehler ausgeschlossen?

**Antwort:** Nein. Der Shift verhindert den direkten Same-Bar-Fehler. Weitere Probleme können durch revidierte Fundamentaldaten, nachträglich bereinigte Universen, falsche Corporate-Action-Daten oder wiederholte Verwendung des Holdouts entstehen. Auch die Ausführung exakt zum signalgebenden Schlusskurs bleibt idealisiert.

### Frage 4: Warum verwendest du Zielgewichte statt nur Kaufsignalen?

**Antwort:** Zielgewichte trennen die Strategieidee vom Portfolio-Accounting. Dieselbe Engine kann dadurch verschiedene Strategien verarbeiten und prüfen, ob Gewichte negativ oder über 100 % sind. Außerdem lassen sich Cash-Anteile und Cross-Asset-Allokationen explizit darstellen.

### Frage 5: Was ist Portfolio-Drift?

**Antwort:** Unterschiedliche Asset-Renditen verändern die tatsächlichen Portfolioanteile nach einer Umschichtung. Ein 50/50-Portfolio ist nach relativen Kursbewegungen nicht mehr 50/50. Die Engine berechnet diese neuen Anteile, bevor sie den nächsten Turnover bestimmt.

### Frage 6: Wie werden Transaktionskosten berechnet?

**Antwort:** Zehn Basispunkte entsprechen 0,001 als Dezimalrate. Die tägliche Kostenbelastung ist diese Rate multipliziert mit der Summe der absoluten Gewichtsänderungen der risikobehafteten Assets. Diese Belastung wird von der Bruttorendite abgezogen. Es ist ein additives Näherungsmodell, kein vollständiges Cash-Ledger.

### Frage 7: Welche Kosten fehlen noch?

**Antwort:** Variable Bid-Ask-Spreads, Slippage, nichtlinearer Market Impact, Steuern, Mindestordergrößen und mögliche Finanzierungskosten. Außerdem wird die abschließende Liquidation nicht berechnet.

### Frage 8: Warum diese Benchmark?

**Antwort:** Der initially equal-weighted Buy-and-Hold-Ansatz ist einfach und transparent. Er zeigt, ob die aktive Cash- und Timing-Regel gegenüber passiver Marktexposition einen Unterschied macht. Für eine strengere Analyse würde ich weitere Benchmarks ergänzen, insbesondere daily-rebalanced equal weight und gegebenenfalls volatilitätsangepasste Varianten.

### Frage 9: Warum sind Strategie und Benchmark nicht direkt perfekt vergleichbar?

**Antwort:** Die Strategie kann Cash halten und wird auf Zielgewichte zurückgesetzt, während die Benchmark vollständig investiert bleibt und driftet. Unterschiede können daher aus Marktexposition, Rebalancing und Kosten stammen, nicht nur aus der Signalqualität.

### Frage 10: Was bedeutet die zeitliche In-Sample-/Out-of-Sample-Trennung hier?

**Antwort:** Renditen bis Ende 2021 werden als In-Sample und spätere als Out-of-Sample bezeichnet. Es wurde keine Parameteroptimierung durchgeführt. Deshalb demonstriert die Trennung primär die Berichtslogik und ist kein vollständiger Walk-forward-Test.

### Frage 11: Wie würdest du eine belastbarere Research-Studie aufbauen?

**Antwort:** Ich würde zuerst eine Hypothese und einen festen Auswahlprozess definieren, Point-in-Time-Daten verwenden, Parameter ausschließlich auf Training- beziehungsweise Validierungsfenstern auswählen und danach einen finalen unangetasteten Testzeitraum auswerten. Zusätzlich würde ich Kosten- und Parametersensitivität sowie Multiple-Testing-Risiken dokumentieren.

### Frage 12: Warum verwendest du synthetische Daten?

**Antwort:** Sie machen das Projekt ohne externen Datenanbieter vollständig reproduzierbar und eignen sich für Tests. Der Nachteil ist, dass sie reale Marktbedingungen nicht ausreichend abbilden. Deshalb verwende ich die Ergebnisse nicht als Beleg für reale Strategieperformance.

### Frage 13: Was zeigt das Demo-Ergebnis?

**Antwort:** Über den vollständigen Zeitraum verliert die Strategie 30,37 % und die Benchmark 39,26 %. Der maximale Drawdown beträgt 38,87 % beziehungsweise 43,69 %. Die Strategie verliert also weniger, bleibt aber negativ. Ihre annualisierte Volatilität ist etwas höher, weshalb ich nicht behaupten würde, dass jede Risikokennzahl besser ist.

### Frage 14: Warum hast du keinen besseren Seed gewählt?

**Antwort:** Weil das eine Präsentationsoptimierung ohne fachlichen Wert wäre. Der Seed wurde vor dem Lauf festgelegt, und das negative Ergebnis bleibt sichtbar. Das Projekt demonstriert die Methode, nicht einen vermeintlich profitablen Zufallsverlauf.

### Frage 15: Wie wird der Maximum Drawdown berechnet?

**Antwort:** Aus den Nettorenditen entsteht eine Vermögenskurve. Jeder Wert wird durch den bisherigen Höchststand geteilt und davon wird eins abgezogen. Das Minimum ist der maximale Drawdown. Das Startkapital zählt als möglicher Höchststand, damit ein Verlust in der ersten Periode erfasst wird.

### Frage 16: Welche Annahmen stecken in der Sharpe Ratio?

**Antwort:** Hier wird ein risikofreier Zinssatz von null verwendet und die tägliche Sharpe Ratio mit \(\sqrt{252}\) annualisiert. Die Kennzahl kann bei Nichtnormalität, Autokorrelation, wenigen Beobachtungen oder stark wechselnder Volatilität irreführend sein.

### Frage 17: Was testen die 16 Tests?

**Antwort:** Sie prüfen Datenvalidierung, Reproduzierbarkeit synthetischer Daten, Signalverzögerung, initiale Kosten, Drift im Turnover, Cash-Portfolios, Leverage-Validierung, SMA-Gewichte, Compounding, initiale Drawdowns, leere beziehungsweise konstante Renditeserien und die vollständige CLI-Ausgabe.

### Frage 18: Warum verwendest du eine Schleife in der Engine?

**Antwort:** Der nächste Turnover hängt von den nach den Renditen gedrifteten Beständen ab. Diese zeitliche Abhängigkeit ist in einer Schleife sehr klar und leicht zu testen. Für fünf Assets und rund 1.260 Tage ist die Laufzeit unkritisch. Für deutlich größere Universen würde ich Profiling durchführen und gegebenenfalls optimieren.

### Frage 19: Was würdest du bei realem Markt-Research zusätzlich beachten?

**Antwort:** Adjustierte Preise und Corporate Actions, Delistings, Survivorship Bias, Point-in-Time-Universe-Mitgliedschaft, Handelskalender, fehlende Daten, Liquidität, Spreads, Slippage, Market Impact, Kapazität und realistische Orderausführung.

### Frage 20: Was ist die wichtigste nächste technische Erweiterung?

**Antwort:** Ein expliziteres Execution- und Cash-Ledger-Modell mit Open-Preisen, Spread und Slippage. Danach würde ich Walk-forward-Evaluation und robustere Benchmarks ergänzen. Diese Erweiterungen verbessern die Aussagekraft mehr als weitere komplizierte Signale.

## 4. Mögliche Coding- oder Vertiefungsfragen

### Wie würdest du Short Selling erlauben?

Die Gewichtsvalidierung müsste negative Zielgewichte zulassen. Zusätzlich bräuchte man Borrowing Costs, Margin- und Leverage-Constraints sowie gegebenenfalls eine andere Behandlung von Cash und Finanzierung. Nur das Entfernen der Vorzeichenprüfung wäre nicht ausreichend.

### Wie würdest du eine andere Strategie einbauen?

Eine neue Funktion erhält validierte Preise und gibt eine Zielgewichtsmatrix mit identischen Daten und Assets zurück. Die Engine bleibt unverändert. Tests für die neue Signal- und Allokationslogik kommen hinzu.

### Wie würdest du Slippage ergänzen?

Man könnte zunächst eine separate Slippage-Rate pro Turnover addieren. Realistischer wären asset- und zeitabhängige Spreads oder eine Impact-Funktion, die mit Ordergröße und Liquidität wächst. Dafür bräuchte man zusätzliche Marktdaten.

### Wie würdest du die Engine schneller machen?

Zuerst Profiling, nicht blind optimieren. Danach könnten NumPy-Arrays statt wiederholter pandas-Zugriffe innerhalb der Schleife verwendet, größere Teile vektorisiert oder bei Bedarf kompilierte Berechnungen eingesetzt werden. Entscheidend ist, dass dieselben Tests die numerische Gleichwertigkeit absichern.

## 5. Antworten, die du vermeiden solltest

- „Die Strategie ist profitabel.“ – Im Demo ist sie negativ.
- „Das Out-of-Sample-Ergebnis beweist Alpha.“ – Synthetische Daten und ein einzelner Split beweisen kein reales Alpha.
- „Es gibt keinen Look-ahead Bias mehr.“ – Nur der direkte Same-Bar-Fehler wird kontrolliert.
- „Transaktionskosten sind vollständig realistisch.“ – Das Modell ist eine einfache Näherung.
- „Ich habe 16 Strategien getestet.“ – Die 16 Tests sind Softwaretests, nicht 16 Handelsstrategien.

## 6. Abschließender Selbsttest

Beantworte ohne Unterlagen:

1. Welches Problem löst der Shift um eine Periode?
2. Warum reicht ein Vergleich aufeinanderfolgender Zielgewichte für Turnover nicht aus?
3. Was bedeutet 10 bps?
4. Warum ist die Benchmark nicht täglich rebalanced?
5. Was darf man aus synthetischen Ergebnissen schließen?
6. Warum bleibt ein negatives Demo-Ergebnis im Repository?
7. Welche drei Erweiterungen würden die Studie am stärksten verbessern?
