<div align="center">

<img src="web/img/logo.webp" alt="Maddog3010" width="120">

# Tikko

**Das Ticketsystem für die Familie.**
Aufgaben, Einkauf und Familienrat an einem Ort. Die Kinder sammeln Knochen, alle gewinnen Trophäen, und eine Bulldogge passt auf.

[Installieren](#installieren-proxmox-ve) · [Bedienungsanleitung](docs/Bedienungsanleitung.md) · [Updates](#updates) · [Home Assistant](#home-assistant)

![Startseite von Tikko in der Glas-Optik](bilder/start.webp)

</div>

## Was Tikko kann

- **Tickets auf einem Board.** Neu, Angenommen, In Arbeit, Nachschauen, Erledigt. Mit Foto, Schritten, Frist, Raum und einer Wichtigkeit, die bis „Brennt“ geht.
- **Knochen und Belohnungen.** Kinder verdienen Knochen und lösen sie gegen Belohnungen ein, die die Eltern erlauben. Für besonders gute Arbeit legen die Eltern bis zu 5 Bonus-Knochen obendrauf, mit einem Satz, warum. Dazu 13 Trophäen und ein gemeinsames Familienziel.
- **Immer wieder.** Wiederkehrende Tickets wie „Mülltonne rausstellen“ legt Tikko von selbst an, auf Wunsch reihum. Im Urlaub pausieren sie.
- **Einkaufsliste** für alle, im Laden abhaken.
- **Tauschen und Helfen.** Ein Ticket abgeben, tauschen oder jemanden zur Hilfe holen.
- **Familienrat** mit Wochenrückblick, Themenliste und Erinnerung am Ratstag.
- **Wandtablet** in der Küche: die ganze Familie auf einen Blick, ohne Anmeldung, mit Uhr und Ruhebild.
- **Nachrichten aufs Handy** über Home Assistant, ohne Automation.
- **Tickets aus Home Assistant**, zum Beispiel wenn die Waschmaschine fertig ist.
- **Zwei Optiken.** Klassisch (schlicht und schnell) oder Glas (Milchglas und 3D-Symbole), jeweils hell oder dunkel, einstellbar pro Gerät.
- **416 Symbole** zum Aussuchen, mit Suche und Vorschlägen passend zum Titel.
- **Läuft klein und leise.** Ein Container mit 1 Kern und 512 MB, nur Python-Standardbibliothek und SQLite, ohne Cloud, ohne Konto, ohne Werbung.

<table>
<tr>
<td width="50%"><img src="bilder/board.webp" alt="Board mit allen Tickets"><br><sub>Das Board. Jede Karte hat einen Rand in der Farbe der Person.</sub></td>
<td width="50%"><img src="bilder/wandtablet.webp" alt="Wandtablet in der Küche"><br><sub>Das Wandtablet zeigt, wer was zu tun hat, und lässt Kinder „Nehm ich“ tippen.</sub></td>
</tr>
<tr>
<td><img src="bilder/trophaeen.webp" alt="Trophäen und Belohnungen"><br><sub>Trophäen, Belohnungen und das Familienziel.</sub></td>
<td><img src="bilder/symbolwahl.webp" alt="Symbolauswahl mit Suche"><br><sub>Die Symbolauswahl mit Suche und Vorschlägen.</sub></td>
</tr>
</table>

## Installieren (Proxmox VE)

In der Shell des Proxmox-Servers:

```
wget -O tikko-installieren.sh https://raw.githubusercontent.com/Maddog3010/tikko/main/tikko-installieren.sh && bash tikko-installieren.sh
```

Das legt einen kleinen Container an (1 Kern, 512 MB RAM) und nennt am Ende die Adresse. Beim ersten Öffnen legst du die Familie an: Namen, Bilder, Farben, und für die Eltern eine PIN.

Der Installer fragt, wie viel Speicher der Container bekommen soll (in GB, die Eingabetaste nimmt die vorgeschlagenen 8). Wer nicht gefragt werden will, gibt die Größe gleich mit:

```
bash tikko-installieren.sh --platte 16
```

| Option | Bedeutung |
| --- | --- |
| `--id N` | Nummer des Containers (sonst die nächste freie) |
| `--speicher NAME` | Speicher für den Container (sonst automatisch) |
| `--bruecke NAME` | Netzwerkbrücke (Standard `vmbr0`) |
| `--ip ADRESSE/24` und `--gateway ADRESSE` | feste Adresse statt DHCP |
| `--ram MB` | Arbeitsspeicher (Standard 512) |
| `--platte GB` | Größe der Platte (Standard 8) |
| `--ja` | nicht nachfragen |

`--hilfe` zeigt alle Optionen.

## Updates

Tikko sucht jede Nacht hier nach einer neuen Version und spielt sie ein. Vorher sichert es die Datenbank, und wenn die neue Version nicht startet, kehrt es zur alten zurück. Abschalten lässt sich das unter Einstellungen, Updates. Dort steht auch, was in jeder Version neu ist, und „Jetzt suchen“ holt ein Update sofort.

Die Installationszeile von oben, in der Proxmox-Shell ausgeführt, aktualisiert Tikko auch von Hand.

## Home Assistant

Beides ist freiwillig und lässt sich unter Einstellungen einrichten.

- **Nachrichten aufs Handy:** Adresse von Home Assistant eintragen, dort einen langlebigen Zugangstoken (Administrator) erstellen und einfügen, danach jeder Person ihr Handy zuordnen. Eine Automation ist nicht nötig.
- **Tickets aus Home Assistant:** Unter „Tickets aus Home Assistant“ erzeugt Tikko einen Schlüssel, nur einmal sichtbar, zusammen mit fertigem YAML für die `configuration.yaml`. Beispiel für den Aufruf:

  ```yaml
  action: rest_command.tikko_ticket
  data:
    titel: "Wäsche aufhängen"
    quelle: "waschmaschine"
    wer: "Lena"
  ```

  Mit `quelle` entsteht kein zweites offenes Ticket derselben Herkunft. Mit `tun: weg` und derselben Quelle verschwindet ein noch nicht angefangenes Ticket wieder.
- **Wandtablet von Strom & Wärme:** Mit demselben Schlüssel zeigt das Wandtablet der Integration [Strom & Wärme](https://github.com/Maddog3010/ha-fenster-heizung) die Aufgaben der Familie. Kinder erledigen sie ohne PIN, Eltern mit PIN (ab Tikko 3.1, die 3D-Symbole ab 3.3).

## Gut zu wissen

- Tikko ist für das **Heimnetz** gedacht. Bitte nicht über eine Portfreigabe ins Internet stellen.
- Alle Daten liegen im Container unter `/var/lib/tikko`. Tikko sichert die Datenbank jede Nacht und behält 14 Tage. Eine Kopie samt Fotos gibt es unter Einstellungen, Sicherung.
- Updates ergänzen nur Tabellen. Vorhandene Daten bleiben erhalten.
- Tikko lässt sich wie eine App aufs Handy legen (iPhone: in Safari Teilen, „Zum Home-Bildschirm“; Android: Browser-Menü, „Zum Startbildschirm hinzufügen“).

## Weiterentwickeln

Server: `server.py` (nur Python-Standardbibliothek, SQLite). Oberfläche: `web/` (ohne Framework, ohne Build). Nachrichten über Home Assistant: `nachrichten.py`. Update-Dienst: `aktualisieren.py`. Die Tests liegen in `tests/`, `bash packen.sh` baut `tikko-installieren.sh` und `neueste.json`. Wie eine Version veröffentlicht wird, steht in `CLAUDE.md`. **Achtung:** `main` ist sofort scharf, jedes Tikko mit Automatik spielt eine neue Version in der nächsten Nacht ein.

## Unterstützen

Tikko ist und bleibt kostenlos und ohne Werbung. Wer möchte, unterstützt Maddog3010 auf [GitHub Sponsors](https://github.com/sponsors/Maddog3010).

## Lizenzen

Die verwendeten freien Bestandteile (Fluent Emoji, Unicode CLDR und weitere) stehen in [`LIZENZEN.txt`](LIZENZEN.txt).

<div align="center"><sub>Tikko, by Maddog3010</sub></div>
