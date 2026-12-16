# Tikko

Das Ticketsystem für die Familie, by Maddog3010. Mit Board, wiederkehrenden Tickets, Knochen für die Kinder, Trophäen für alle und einer Bulldogge, die aufpasst.

![Startseite](bilder/startseite.png)

## Installieren (Proxmox VE)

In der Shell des Proxmox-Servers:

```
wget -O tikko-installieren.sh https://raw.githubusercontent.com/Maddog3010/tikko/main/tikko-installieren.sh && bash tikko-installieren.sh
```

Das legt einen kleinen Container an (1 Kern, 512 MB RAM, 8 GB) und nennt am Ende die Adresse. `--hilfe` zeigt alle Optionen.

## Updates

Tikko sucht jede Nacht hier nach einer neuen Version und spielt sie ein. Vorher sichert es die Datenbank, und wenn die neue Version nicht startet, kehrt es zur alten zurück. Abschalten lässt sich das unter Einstellungen, Updates.

## Nachrichten aufs Handy

Unter Einstellungen mit Home Assistant verbinden: Adresse eintragen, in Home Assistant einen langlebigen Zugangstoken (Administrator) erstellen und einfügen, danach jeder Person ihr Handy zuordnen. Eine Automation ist nicht nötig.

## Wandtablet

Tikko am Tablet öffnen, anmelden und unter Einstellungen „Dieses Gerät als Wandtablet nutzen“ wählen.

## Gut zu wissen

Tikko ist für das Heimnetz gedacht. Bitte nicht über eine Portfreigabe ins Internet stellen.
Alle Daten liegen im Container unter `/var/lib/tikko`. Verwendete freie Bestandteile stehen in `LIZENZEN.txt`.
