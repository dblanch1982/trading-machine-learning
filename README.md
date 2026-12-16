# trading-machine-learning

Ein Python-Werkzeug erzeugt regelbasierte Trading-Signale für eine Java-Anwendung.
Es benötigt Python 3 und keine zusätzlichen Pakete oder trainiertes Modell.

## Schnittstelle

Der Prozess liest ein UTF-8-kodiertes JSON-Objekt von stdin bis EOF und schreibt
eine JSON-Antwort nach stdout:

```sh
echo '{"symbol":"TEST","prices":[1,2,3,4],"short_window":2,"long_window":4}' | python3 recommendation.py
```

```json
{"symbol": "TEST", "recommendation": "BUY", "short_window": 2, "long_window": 4}
```

`prices` enthält positive, endliche Schlusskurse in chronologischer Reihenfolge
(ältester zuerst). `symbol` ist eine nichtleere Zeichenkette. Die optionalen
ganzzahligen Fenstergrößen `short_window` und `long_window` sind standardmäßig
5 und 20; es gilt `1 <= short_window < long_window`, und mindestens
`long_window` Kurse müssen vorliegen. Nur die letzten `long_window` Kurse
werden für das Signal verwendet.

Liegt der Durchschnitt der letzten `short_window` Kurse über dem der letzten
`long_window` Kurse, lautet das Signal `BUY`, darunter `SELL`. Bei nahezu
gleichen Durchschnitten (relative Toleranz 1e-9) lautet es `HOLD`.
Ungültige Eingaben führen zu einem Exit-Code ungleich null und einer
Fehlermeldung auf stderr; stdout bleibt leer.

Java kann den Prozess über `ProcessBuilder` starten, das JSON UTF-8-kodiert
auf dessen stdin schreiben und den Stream schließen, damit Python EOF erhält.
Anschließend sind stdout und der Exit-Code auszuwerten; bei einem Fehler steht
die Diagnose auf stderr. Pro Anfrage wird ein Prozess gestartet. Beispiel ab
Java 10:

```java
Process process = new ProcessBuilder("python3", "/pfad/zu/recommendation.py").start();
try (var input = process.getOutputStream()) {
    input.write(jsonRequest.getBytes(java.nio.charset.StandardCharsets.UTF_8));
}
String response = new String(process.getInputStream().readAllBytes(),
                             java.nio.charset.StandardCharsets.UTF_8);
String error = new String(process.getErrorStream().readAllBytes(),
                          java.nio.charset.StandardCharsets.UTF_8);
if (process.waitFor() != 0) {
    throw new IllegalArgumentException(error);
}
// response als JSON verarbeiten
```

Das Signal ist eine einfache Heuristik, keine Anlageberatung. Es berücksichtigt
weder Gebühren noch Risiko, Liquidität oder andere Marktdaten und führt keine
Orders aus.

Tests: `python3 -m unittest -v`