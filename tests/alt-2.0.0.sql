BEGIN TRANSACTION;
CREATE TABLE belohnung(id INTEGER PRIMARY KEY, titel TEXT NOT NULL, bild TEXT NOT NULL, preis INTEGER NOT NULL);
INSERT INTO "belohnung" VALUES(1,'30 Minuten zocken','1f3ae',12);
INSERT INTO "belohnung" VALUES(2,'Länger aufbleiben','1f319',15);
INSERT INTO "belohnung" VALUES(3,'Filmabend aussuchen','1f37f',20);
INSERT INTO "belohnung" VALUES(4,'Übernachtungsbesuch','26fa',35);
INSERT INTO "belohnung" VALUES(5,'Eis','1f366',3);
CREATE TABLE einloesung(id INTEGER PRIMARY KEY, person INTEGER NOT NULL, titel TEXT NOT NULL, bild TEXT NOT NULL, preis INTEGER NOT NULL,
  status TEXT NOT NULL, zeit INTEGER NOT NULL, durch INTEGER);
CREATE TABLE einst(k TEXT PRIMARY KEY, v TEXT);
INSERT INTO "einst" VALUES('raeume','["Küche", "Bad", "Wohnzimmer", "Schlafzimmer", "Kinderzimmer", "Flur", "Keller", "Garage", "Garten"]');
INSERT INTO "einst" VALUES('ziel','{"titel": "Gemeinsamer Ausflug", "bild": "1f3a1", "anzahl": 50, "ab": 1797453385}');
INSERT INTO "einst" VALUES('rev','6');
CREATE TABLE konto(id INTEGER PRIMARY KEY, person INTEGER NOT NULL, menge INTEGER NOT NULL, grund TEXT NOT NULL, bild TEXT, ticket INTEGER, zeit INTEGER NOT NULL, gesehen INTEGER DEFAULT 0);
CREATE TABLE nachricht(id INTEGER PRIMARY KEY, person INTEGER NOT NULL, titel TEXT NOT NULL, text TEXT NOT NULL, ticket INTEGER, knoepfe TEXT DEFAULT '[]',
  dringend INTEGER DEFAULT 0, art TEXT DEFAULT '', gehalten INTEGER DEFAULT 0, versuche INTEGER DEFAULT 0, naechst INTEGER DEFAULT 0, zeit INTEGER NOT NULL);
CREATE TABLE person(id INTEGER PRIMARY KEY, name TEXT NOT NULL, rolle TEXT NOT NULL, bild TEXT NOT NULL, farbe TEXT NOT NULL,
  pin TEXT, salz TEXT, thema TEXT DEFAULT 'dunkel', aktiv INTEGER DEFAULT 1, dienst TEXT DEFAULT '', ruhe_von TEXT DEFAULT '', ruhe_bis TEXT DEFAULT '');
INSERT INTO "person" VALUES(1,'Papa','eltern','1f468','#112233','eee6a2908d39fe1d6985d9fb36094f193de06a3a761e0a6f6fa4e6a695b7a6b6','5d22aa9f5d06ff6d4261bee188b13eaa','dunkel',1,'','22:00','06:30');
INSERT INTO "person" VALUES(2,'Mama','eltern','1f468','#112233','9bf4d59365af680c97597be10dfad83694a165307afc7cc66e7bd98477f31e85','e35dfce257cc97a012d8cbbced61f96f','dunkel',1,'','22:00','06:30');
INSERT INTO "person" VALUES(3,'Tim','kind','1f468','#112233',NULL,NULL,'dunkel',1,'','20:00','07:00');
INSERT INTO "person" VALUES(4,'Lena','kind','1f468','#112233','0933e3ed8a5f16d9593d81a1eb861943c78118e17a4735ce986db61edb5b3a1b','739f19049b997afe9ce0407978318841','dunkel',1,'','20:00','07:00');
CREATE TABLE schritt(id INTEGER PRIMARY KEY, ticket INTEGER NOT NULL, text TEXT NOT NULL, ok INTEGER DEFAULT 0);
INSERT INTO "schritt" VALUES(1,1,'Dichtung besorgen',0);
INSERT INTO "schritt" VALUES(2,1,'Wasser abstellen',0);
INSERT INTO "schritt" VALUES(3,1,'Dichtung tauschen',0);
INSERT INTO "schritt" VALUES(4,4,'Werkzeug sortieren',0);
INSERT INTO "schritt" VALUES(5,4,'Boden fegen',0);
INSERT INTO "schritt" VALUES(6,4,'Kisten beschriften',0);
INSERT INTO "schritt" VALUES(7,6,'a',0);
INSERT INTO "schritt" VALUES(8,6,'b',0);
INSERT INTO "schritt" VALUES(9,8,'gießen',0);
CREATE TABLE sitzung(hash TEXT PRIMARY KEY, person INTEGER NOT NULL, bis INTEGER NOT NULL);
CREATE TABLE ticket(id INTEGER PRIMARY KEY, titel TEXT NOT NULL, text TEXT DEFAULT '', bild TEXT NOT NULL, kat TEXT NOT NULL, raum TEXT DEFAULT '',
  status TEXT NOT NULL, eilig INTEGER DEFAULT 0, wer INTEGER, von INTEGER, bis TEXT, knochen INTEGER DEFAULT 1, nur_gross INTEGER DEFAULT 0,
  wdh INTEGER, foto TEXT, erstellt INTEGER NOT NULL, geaendert INTEGER NOT NULL, fertig INTEGER);
INSERT INTO "ticket" VALUES(1,'Wasserhahn im Bad tropft','','1f4a7','kaputt','Bad','angenommen',2,1,1,'2026-12-16',3,1,NULL,NULL,1797453385,1797453385,NULL);
INSERT INTO "ticket" VALUES(2,'Lampe im Flur flackert','','1f4a1','kaputt','Flur','neu',0,NULL,1,NULL,2,1,NULL,NULL,1797453385,1797453385,NULL);
INSERT INTO "ticket" VALUES(3,'Blumen gießen','','1fab4','anderes','Wohnzimmer','neu',0,NULL,1,NULL,1,0,NULL,NULL,1797453385,1797453385,NULL);
INSERT INTO "ticket" VALUES(4,'Garage aufräumen','','1f9f9','aufraeumen','Garage','neu',0,NULL,1,NULL,4,0,NULL,NULL,1797453385,1797453385,NULL);
INSERT INTO "ticket" VALUES(5,'Papiertonne rausstellen','','1f5d1-fe0f','anderes','','angenommen',1,3,1,'2026-12-17',2,0,NULL,NULL,1797453385,1797453385,NULL);
INSERT INTO "ticket" VALUES(6,'Altes Ticket','','1f4a7','kaputt','','angenommen',0,3,1,NULL,2,0,NULL,NULL,1797453385,1797453385,NULL);
INSERT INTO "ticket" VALUES(7,'Fertiges','','1f4a7','anderes','','fertig',0,1,1,NULL,1,0,NULL,NULL,1797453385,1797453385,1797453385);
INSERT INTO "ticket" VALUES(8,'Blumen','','1fab4','anderes','','angenommen',0,3,NULL,'2026-12-16',1,0,1,NULL,1797453385,1797453385,NULL);
CREATE TABLE trophaee(person INTEGER, schluessel TEXT, zeit INTEGER NOT NULL, gesehen INTEGER DEFAULT 0, PRIMARY KEY(person, schluessel));
INSERT INTO "trophaee" VALUES(1,'erstes',1797453385,0);
CREATE TABLE verlauf(id INTEGER PRIMARY KEY, ticket INTEGER NOT NULL, person INTEGER, art TEXT NOT NULL, text TEXT DEFAULT '', zeit INTEGER NOT NULL);
INSERT INTO "verlauf" VALUES(1,1,1,'erstellt','',1797453385);
INSERT INTO "verlauf" VALUES(2,2,1,'erstellt','',1797453385);
INSERT INTO "verlauf" VALUES(3,3,1,'erstellt','',1797453385);
INSERT INTO "verlauf" VALUES(4,4,1,'erstellt','',1797453385);
INSERT INTO "verlauf" VALUES(5,5,1,'erstellt','',1797453385);
INSERT INTO "verlauf" VALUES(6,6,1,'erstellt','',1797453385);
INSERT INTO "verlauf" VALUES(7,7,1,'erstellt','',1797453385);
INSERT INTO "verlauf" VALUES(8,7,1,'passt','',1797453385);
INSERT INTO "verlauf" VALUES(9,8,NULL,'wiederholung','',1797453385);
CREATE TABLE wdh(id INTEGER PRIMARY KEY, titel TEXT NOT NULL, bild TEXT NOT NULL, kat TEXT NOT NULL, raum TEXT DEFAULT '', knochen INTEGER DEFAULT 1,
  nur_gross INTEGER DEFAULT 0, alle INTEGER NOT NULL, einheit TEXT NOT NULL, tag INTEGER NOT NULL, naechst TEXT NOT NULL, leute TEXT NOT NULL,
  dran INTEGER DEFAULT 0, schritte TEXT DEFAULT '[]');
INSERT INTO "wdh" VALUES(1,'Blumen','1fab4','anderes','',1,0,1,'woche',16,'2026-12-23','[3, 4]',1,'["gießen"]');
CREATE TABLE wichtig(ticket INTEGER, person INTEGER, herzen INTEGER, PRIMARY KEY(ticket, person));
CREATE UNIQUE INDEX konto_ticket ON konto(ticket) WHERE ticket IS NOT NULL;
CREATE INDEX t_status ON ticket(status);
CREATE INDEX s_ticket ON schritt(ticket);
CREATE INDEX v_ticket ON verlauf(ticket);
COMMIT;
