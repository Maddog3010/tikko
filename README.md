# Tikko

Das Ticketsystem für die Familie, by Maddog3010. Mit Board, wiederkehrenden Tickets, Knochen für die Kinder, Trophäen für alle und einer Bulldogge, die aufpasst.

![Startseite](bilder/startseite.png)

## Installieren (Proxmox VE)

In der Shell des Proxmox-Servers:

```
wget -O tikko-installieren.sh https://raw.githubusercontent.com/Maddog3010/tikko/main/tikko-installieren.sh && bash tikko-installieren.sh
```

Das legt einen kleinen Container an (1 Kern, 512 MB RAM) und nennt am Ende die Adresse. Vorher fragt es, wie viel Speicher der Container bekommen soll (in GB, Eingabetaste nimmt die vorgeschlagenen 8). Wer nicht gefragt werden will, gibt die Größe gleich mit, hier 16 GB:

```
bash tikko-installieren.sh --platte 16
```

`--hilfe` zeigt alle Optionen.

## Updates

Tikko sucht jede Nacht hier nach einer neuen Version und spielt sie ein. Vorher sichert es die Datenbank, und wenn die neue Version nicht startet, kehrt es zur alten zurück. Abschalten lässt sich das unter Einstellungen, Updates.

## Nachrichten aufs Handy

Unter Einstellungen mit Home Assistant verbinden: Adresse eintragen, in Home Assistant einen langlebigen Zugangstoken (Administrator) erstellen und einfügen, danach jeder Person ihr Handy zuordnen. Eine Automation ist nicht nötig.

## Wandtablet

Tikko am Tablet öffnen, anmelden und unter Einstellungen „Dieses Gerät als Wandtablet nutzen“ wählen.

## Einkauf, Tauschen, Familienrat, Jahreszeiten

- **Einkaufsliste:** Alle tragen ein, was fehlt, und haken im Laden ab. Auch am Wandtablet über den Knopf „Einkauf“.
- **Tauschen und Helfen:** Wer ein Ticket angenommen hat, kann andere um Hilfe bitten, es abgeben oder tauschen. Wer hilft, bekommt die Hälfte der Knochen.
- **Familienrat:** Themen sammeln, Wochenrückblick ansehen, den Rat abschließen. Tag und Uhrzeit stellen die Eltern unter Einstellungen ein; Tikko erinnert alle am Ratstag.
- **Jahreszeiten:** Die Bulldogge trägt Mütze, Schal, Blume, Sonnenbrille oder Blatt, dazu schneit oder blüht es leise. Die Eltern können es abschalten.

## Darstellung

Unter Einstellungen, Darstellung, wählt jedes Gerät für sich:

- **Optik:** Klassisch (schlicht und schnell) oder Glas (Milchglas, farbige 3D-Symbole, runde Knöpfe, Personenfarben als Kartenrand, Ring ums Gesicht für die Wochenleistung).
- **Helligkeit:** Automatisch (folgt dem Gerät), Dunkel oder Hell. Das gilt je Person.
- **Hintergrund** der Glas-Optik: Glut, Aurora, Abend oder Ruhig.
- **Sparmodus:** Ohne Unschärfe, für ältere Tablets. Automatisch schaltet er sich bei schwachen Geräten oder Browsern ohne Unschärfe selbst ein.
- **Weniger Bewegung:** Keine Animationen, kein Schnee und kein Blütenregen.

Ein Wandtablet folgt der Optik, die an diesem Gerät eingestellt ist. Stell sie also ein, bevor du es zum Wandtablet machst.

Der **Symbolkatalog** hat 416 Symbole in 12 Bereichen, mit Suche, „Zuletzt benutzt“ und Vorschlägen passend zum Titel. Die Symbole sind Fluent Emoji von Microsoft (MIT-Lizenz), die deutschen Namen stammen aus Unicode CLDR.

## Tickets aus Home Assistant

Unter Einstellungen, Tickets aus Home Assistant, einen Schlüssel erzeugen. Er wird nur einmal angezeigt, zusammen mit fertigem YAML für die `configuration.yaml`. Beispiel für den Aufruf:

```yaml
action: rest_command.tikko_ticket
data:
  titel: "Wäsche aufhängen"
  quelle: "waschmaschine"
  wer: "Lena"
```

Mit `quelle` entsteht kein zweites offenes Ticket derselben Herkunft. Mit `tun: weg` und derselben Quelle verschwindet ein noch nicht angefangenes Ticket wieder.

## Gut zu wissen

Tikko ist für das Heimnetz gedacht. Bitte nicht über eine Portfreigabe ins Internet stellen.
Alle Daten liegen im Container unter `/var/lib/tikko`. Verwendete freie Bestandteile stehen in `LIZENZEN.txt`.
