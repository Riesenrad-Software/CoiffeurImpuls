# Coiffeur-Impuls: Requirements

**Version:** 1.0
**Stand:** 28.12.2026
**Status:** Arbeitsgrundlage zur Abnahme durch den Product Owner und anschliessende technische Planung

## 1. Projektziel

Die bisherige Website von Impuls Coiffeur in Adliswil soll durch einen modernen, responsiven und wartungsarmen Webauftritt ersetzt werden.

- Informationen zum Salon, zum Angebot und zur Kontaktaufnahme sind schnell auffindbar.
- Die Betreiberin kann redaktionelle Inhalte und Fotos ohne Programmierkenntnisse selbst pflegen.
- Inhaltliche Änderungen erfordern weder einen Code-Commit noch ein Deployment.
- Die laufenden Betriebs- und Wartungskosten bleiben gering.
- Die Website wird mit einer eigenständigen modernen Gestaltung, orientiert am bestehenden Logo und den bestehenden Farben, neu entwickelt.
- Der Quellcode wird in einem öffentlichen GitHub-Repository verwaltet.

**Bestehender Auftritt als fachliche Referenz:** https://www.coiffeur-impuls.ch/willkommen

Die Migration bestehender Texte, Fotos und Markenmaterialien setzt die entsprechenden Nutzungsrechte voraus. Der bestehende Auftritt dient nicht als Vorlage für eine pixelgenaue Kopie.

## 2. Rollen und Verantwortlichkeiten

| Rolle | Aufgaben und Berechtigungen |
|---|---|
| Besucher:innen | Öffentliche Website anonym nutzen, Informationen lesen, Galerie ansehen, Telefonnummer und Routenplaner öffnen |
| Betreiberin | Im eigenen Dashboard sämtliche redaktionellen Inhalte, Kontaktangaben, Öffnungszeiten, Mitteilungen und Bilder verwalten |
| Product Owner / Entwickler | Architektur und Design abnehmen, Code reviewen, Releases freigeben, technische Administration, Hosting, manuelle Datensicherung und Wiederherstellung |
| Clawron | Architekturvorschlag erarbeiten, Features in separaten PRs implementieren, Tests und technische Dokumentation erstellen |

Die Betreiberin erhält keine Superuser-Berechtigung und keinen Zugriff auf technische Einstellungen oder Benutzerverwaltung. Der Standard-Django-Admin bleibt getrennt für den technischen Entwickler verfügbar.

Clawrons Arbeit erfolgt im Entwicklungsrepository und mit synthetischen Testdaten. Produktive Zugangsdaten, Datenbanken und Kundenfotos dürfen weder Clawron noch dem öffentlichen Repository zugänglich gemacht werden.

## 3. Geltungsbereich und Prioritäten

- **MUST:** erforderlich für die erste produktive Version.
- **SHOULD:** wünschenswert, sofern ohne unverhältnismässigen Aufwand umsetzbar. Abweichungen sind im Architekturvorschlag bzw. PR zu begründen.
- **OUT:** ausdrücklich ausserhalb des Projektumfangs.

### 3.1 Bestätigte Entscheidungen

| Thema | Entscheidung |
|---|---|
| Öffentlicher Auftritt | One-Pager mit separatem Impressum und separater Datenschutzerklärung |
| Navigation | Feste Inhaltsbereiche, Sprunglinks zu den Bereichen |
| Terminvereinbarung | Ausschliesslich telefonisch |
| Preisübersicht | Keine |
| Branding | Bestehendes Logo und Farben modern interpretieren |
| Inhaltsverwaltung | Eigenes Dashboard auf Basis von Django Auth |
| Technische Administration | Standard-Django-Admin separat verfügbar |
| Veröffentlichung | Direkt beim Speichern, keine Freigabe- oder Entwurfsstufe |
| Textbearbeitung | Begrenzter Rich-Text-Editor für redaktionelle Texte |
| Öffnungszeiten | Bearbeitbares mehrzeiliges Textfeld, keine strukturierte Wochenplanung |
| Mitteilungen | Zeitgesteuerte Anzeige mit Start- und Enddatum |
| Galerie | Hochladen, sortieren, ausblenden, löschen |
| Weitere Fotos | Titelbild, Salonfoto und Porträt sind austauschbar |
| Anfahrt | Externer Routenplaner-Link, keine eingebettete Karte |
| Hosting | Noch nicht entschieden |
| Datensicherung | Manuell durch den Product Owner, ungefähr jährlich und nach Änderungen der Betreiberin |
| Technologie | Python, Django, Django Templates, Tailwind CSS |

## 4. Öffentliche Website

### 4.1 Seitenstruktur

Die Startseite unter `/` beinhaltet folgende Bereiche:

1. Kopfbereich mit Logo, Navigation, Telefonnummer und Adresse.
2. Titelbild und Einstieg mit direkter telefonischer Kontaktmöglichkeit.
3. Aktuelle Mitteilungen (nur wenn mindestens eine Mitteilung angezeigt werden soll).
4. Willkommen: Vorstellung, Philosophie und Porträt.
5. Hier & Jetzt: Dienstleistungen, Styling, Beratung und Salonfoto.
6. Impulse: Fotogalerie.
7. Wann & Wo: Öffnungszeiten, Kontaktdaten und Anfahrt.
8. Fussbereich mit Verweisen auf Impressum und Datenschutzerklärung.

Die genaue visuelle Ausgestaltung und Zuordnung zusätzlicher Fotos werden mit dem Designvorschlag abgenommen. Es gibt keine frei konfigurierbare Seitenstruktur. Die rechtlichen Seiten sind unter eigenen URLs erreichbar.

### 4.2 Anforderungen und Abnahmekriterien

| ID | Priorität | Anforderung | Abnahmekriterium |
|---|---|---|---|
| F01 | MUST | Responsive Website als One-Pager | Desktop-, Tablet- und Smartphone-Ansicht sind ohne horizontales Scrollen benutzbar. Die Navigation führt zu den entsprechenden Abschnitten. |
| F02 | MUST | Kontakt auf den ersten Blick | Telefonnummer und vollständige Salonadresse sind ohne Scrollen auf üblichen Desktop- und Smartphone-Ansichten auffindbar. |
| F03 | MUST | Telefonische Terminvereinbarung | Telefonnummer ist als funktionierender Telefon-Link implementiert. Ein deutlich sichtbarer Termin-CTA führt zum Anruf und nicht zu einem Buchungsformular. |
| F04 | MUST | Willkommen | Die im Dashboard gespeicherten Inhalte werden im entsprechenden Abschnitt angezeigt. |
| F05 | MUST | Hier & Jetzt | Die im Dashboard gespeicherten Texte und das zugehörige Foto werden angezeigt. Erlaubte Textformatierungen bleiben erhalten. |
| F06 | MUST | Impulse | Sichtbare Galeriebilder erscheinen in der festgelegten Reihenfolge. Bilder können in einer vergrösserten Ansicht betrachtet und wieder geschlossen werden. |
| F07 | MUST | Wann & Wo | Aktuelle Öffnungszeiten, Adresse, Telefonnummer und Anfahrtsbeschreibung sind leicht auffindbar und stimmen mit den gespeicherten Angaben überein. Zeilenumbrüche der Öffnungszeiten bleiben erhalten. |
| F08 | MUST | Routenplaner | Ein klar beschrifteter externer Link führt zur aktuellen Salonadresse. Vor dem Anklicken wird kein externer Kartendienst geladen. |
| F09 | MUST | Aktuelle Mitteilungen | Nur aktivierte Mitteilungen innerhalb ihres Gültigkeitszeitraums sind sichtbar. Bei keiner gültigen Mitteilung bleibt kein leerer Container zurück. |
| F10 | MUST | Rechtliche Seiten | Impressum und Datenschutzerklärung sind eigenständige Seiten und aus dem Fussbereich erreichbar. |
| F11 | SHOULD | Mobilfreundliche Navigation | Auf kleinen Bildschirmen können alle Abschnitte ohne Umwege erreicht werden. Die Navigation verdeckt keine wichtigen Inhalte. |

### 4.3 Inhalt und Sprache

- Sprache der Website und des Dashboards: Deutsch (Schweiz).
- Redaktionelle Texte müssen ohne Codeänderungen veränderbar sein.
- Markenelemente, Grundlayout, technische Struktur, Menüstruktur und Bedienelemente werden im Code festgelegt.
- Die Gestaltung soll vorhandene Markenfarben und Logo aufgreifen und eine moderne, eigenständige visuelle Identität schaffen.
- Es werden keine Onlinebuchung, kein Kontaktformular und keine öffentliche Preisliste angeboten.
- Eine geschäftliche E-Mail-Adresse kann in den rechtlichen Angaben erscheinen, ohne als Alternative zur telefonischen Terminvereinbarung beworben zu werden. Die tatsächlichen Angaben sind vor Veröffentlichung von der Betreiberin zu bestätigen.

## 5. Administrationsbereich

### 5.1 Grundprinzip

Das Dashboard ist eine eigenständige, deutschsprachige Oberfläche für die Betreiberin, nicht der technische Django Admin. Die Navigation verwendet die Bezeichnungen der entsprechenden öffentlichen Inhaltsbereiche.

Vorgeschlagene Navigation:

- Willkommen
- Mitteilungen
- Hier & Jetzt
- Impulse (Sektion mit Bildern von Kund:innen)
- Wann & Wo
- Kontakt und Titelbild
- Impressum und Datenschutz

Die konkrete UI-Struktur kann innerhalb der bestätigten Anforderungen vom Entwickler vorgeschlagen werden. Es ist eine verständliche Inhaltsverwaltung, kein allgemeiner Website-Baukasten.

### 5.2 Authentifizierung und Bedienung

| ID | Priorität | Anforderung | Abnahmekriterium |
|---|---|---|---|
| A01 | MUST | Geschützter Login über Django Auth | Ein anonymer Zugriff auf das Dashboard oder seine Änderungsendpunkte wird abgewiesen. Ein rechtmässig angemeldeter Editor kann zugreifen. |
| A02 | MUST | Rollenbasierte Berechtigungen | Die Betreiberin kann redaktionelle Inhalte bearbeiten, aber keine Benutzer verwalten oder den technischen Django Admin benutzen. |
| A03 | MUST | Verständliche Navigation und Formularbeschriftung | Die Betreiberin findet anhand der Abschnittsnamen die Stelle, an der die gewünschten öffentlichen Inhalte geändert werden. |
| A04 | MUST | Direktes Speichern und Veröffentlichen | Nach erfolgreichem Speichern ist die Änderung beim erneuten Aufruf öffentlich wirksam. Es sind keine zusätzlichen Freigabeschritte und kein Deployment notwendig. |
| A05 | MUST | Rückmeldungen und Fehlerbehandlung | Erfolg und Fehler werden in verständlichem Deutsch angezeigt. Ungültige Eingaben verändern keine bereits gespeicherten Inhalte. |
| A06 | MUST | Abmelden | Nach Abmeldung ist kein autorisierter Zugriff über die beendete Sitzung mehr möglich. |
| A07 | SHOULD | Orientierungshilfe | Aus dem Editor gelangt man zur entsprechenden Stelle der öffentlichen Website. Eine separate Entwurfsverwaltung oder Vorschau vor Veröffentlichung ist nicht erforderlich. |
| A08 | SHOULD | Responsive Bedienung | Texte und Bilder lassen sich auch auf Smartphones bearbeiten bzw. hochladen. |
| A09 | MUST | Technischer Django Admin | Autorisierte technische Administratoren können über den separaten Django Admin Inhalte und Benutzer verwalten. |

Passwortwiederherstellung kann in der ersten Version durch den technischen Administrator erfolgen. Es wird keine öffentliche Registrierung und keine separate E-Mail-Infrastruktur dafür benötigt.

### 5.3 Bearbeitbare Inhalte

| Bereich | Bearbeitbare Inhalte |
|---|---|
| Kontakt/Kopfbereich | Firmenname, Adresse, Telefonnummer |
| Titelbereich | Redaktionelle Überschrift und Text, sofern dargestellt, sowie Titelbild |
| Willkommen | Redaktionelle Überschrift, formatierter Vorstellungstext, Porträt |
| Hier & Jetzt | Redaktionelle Überschrift, formatierter Angebotstext, Salonfoto |
| Impulse | Redaktionelle Überschrift, optionaler Einführungstext, Galeriebilder |
| Wann & Wo | Redaktionelle Überschrift, Öffnungszeiten als mehrzeiliges Textfeld, Anfahrtsbeschreibung, Routenplaner-Link bzw. zugrundeliegende Adresse |
| Mitteilungen | Titel, Text, Startdatum, Enddatum, Aktivierungsstatus |
| Rechtliche Seiten | Inhalt des Impressums und der Datenschutzerklärung |

Alle tatsächlich dargestellten redaktionellen Texte sind bearbeitbar. Technische UI-Texte, feste Navigationslabels und Gestaltungselemente sind davon ausgenommen. Kontaktangaben werden zentral gepflegt und konsistent wiederverwendet, statt an verschiedenen Stellen separat gespeichert zu werden.

| ID | Priorität | Anforderung | Abnahmekriterium |
|---|---|---|---|
| C01 | MUST | Vollständig bearbeitbare redaktionelle Texte | Änderungen an Überschriften, Vorstellung, Angebot, Anfahrt und optionalen redaktionellen Texten erscheinen nach Speicherung am vorgesehenen Ort. |
| C02 | MUST | Begrenzte Textformatierung | Fett, kursiv, Absätze, Listen und sichere Links sind verfügbar. Unzulässige HTML-Elemente, Skripte und freie CSS-Formatierung werden nicht ausgeführt. |
| C03 | MUST | Zentrale Kontaktdaten | Nach Änderung der Telefonnummer oder Adresse werden alle entsprechenden Verwendungen konsistent aktualisiert. Der Telefon-Link bleibt gültig. |
| C04 | MUST | Einfache Öffnungszeiten | Die Betreiberin kann einen mehrzeiligen Text eingeben. Es gibt keinen Kalender, Wochenstunden-Editor oder automatischen Offen/Geschlossen-Status. |
| C05 | MUST | Austausch der zentralen Fotos | Titelbild, Salonfoto und Porträt können ohne Codeänderung ersetzt werden. Nach der Speicherung erscheint das neue Bild. Unzulässige Dateien werden abgewiesen, das alte Bild bleibt bei einem Fehler erhalten. |
| C06 | MUST | Rechtliche Inhalte | Die Betreiberin kann das Impressum und die Datenschutzerklärung bearbeiten. Rechtliche Inhalte werden nicht durch die Anwendung generiert oder juristisch geprüft. |

## 6. Fotogalerie

| ID | Priorität | Anforderung | Abnahmekriterium |
|---|---|---|---|
| G01 | MUST | Bild-Upload | Die Betreiberin kann Bilder hochladen. Nicht akzeptierte Dateiformate und zu grosse Dateien werden verständlich abgelehnt. |
| G02 | SHOULD | Mehrfach-Upload | Mehrere Fotos können in einem Arbeitsschritt hinzugefügt werden. |
| G03 | MUST | Visuelle Übersicht | Das Dashboard zeigt für jedes Bild eine Vorschau und den sichtbaren oder ausgeblendeten Status. |
| G04 | MUST | Reihenfolge ändern | Die Betreiberin kann die Reihenfolge verändern. Eine gespeicherte Sortierung bleibt nach Neuladen erhalten und bestimmt die öffentliche Anzeige. |
| G05 | SHOULD | Drag-and-drop | Eine Sortierung per Drag-and-drop wird angeboten. Eine bedienbare Alternative, etwa Pfeiltasten oder Schaltflächen, bleibt verfügbar. |
| G06 | MUST | Sichtbarkeit ändern | Ein ausgeblendetes Bild bleibt dem autorisierten Editor erhalten, wird aber nicht in der Galerie angezeigt und ist über seine bisherige Website-URL für anonyme Besucher:innen nicht mehr abrufbar. |
| G07 | MUST | Endgültig löschen | Nach einer verständlichen Bestätigungsabfrage wird das ausgewählte Galeriebild aus der Verwaltung, der öffentlichen Anzeige und dem produktiven Dateispeicher entfernt. Dazu gehören erzeugte Bildvarianten, soweit sie nicht durch andere aktive Inhalte benötigt werden. |
| G08 | MUST | Alternativtexte | Die Betreiberin kann für relevante Bilder einen Alternativtext pflegen. Dekorative Bilder werden angemessen gekennzeichnet. |
| G09 | MUST | Automatische Bildoptimierung | Gültige Bilder werden serverseitig dekodiert, angemessen verkleinert, sicher neu kodiert und von nicht benötigten Metadaten bereinigt. Die Webversionen sind für Galerie und grössere Ansicht geeignet. |
| G10 | MUST | Performante öffentliche Galerie | Eine Galerie mit mindestens 50 Beispielbildern funktioniert auf Mobilgeräten. Nicht unmittelbar benötigte Bilder werden erst bei Bedarf geladen, und die Fotoansicht verschiebt das Layout nicht unnötig. |
| G11 | MUST | Veröffentlichungskontrolle | Nur explizit freigegebene Bilder sind öffentlich erreichbar. Beim erstmaligen Upload muss klar erkennbar sein, ob ein Bild veröffentlicht wird. |

Das Verbot öffentlicher Direktzugriffe bei ausgeblendeten Bildern bezieht sich auf den eigenen Webauftritt und dessen Auslieferungsschicht. Bereits von Dritten gespeicherte oder heruntergeladene Kopien können nicht nachträglich gelöscht werden. Eine Architektur, bei der alle hochgeladenen Medien pauschal anonym über einen öffentlichen Dateipfad erreichbar sind, erfüllt G06 nicht.

Die Bilder müssen vor einer Veröffentlichung rechtmässig nutzbar sein. Die Betreiberin ist für die erforderlichen Einwilligungen bzw. Nutzungsrechte verantwortlich. Ein eigenes System zur Verwaltung von Einwilligungsformularen ist nicht Bestandteil der ersten Version.

Geeignete Upload-Formate, Grössenlimits, Bildabmessungen und Kompressionsparameter sind im Architekturvorschlag festzulegen. Als Ausgangspunkt kommen übliche Rasterbildformate wie JPEG, PNG und WebP infrage. SVG, ausführbare Dateien und HTML-Uploads sind nicht Teil der unterstützten Fotoformate.

## 7. Mitteilungen

| ID | Priorität | Anforderung | Abnahmekriterium |
|---|---|---|---|
| M01 | MUST | Mitteilungen erfassen | Titel und Text können über das Dashboard eingegeben und gespeichert werden. Beispielsweise Ferien oder Sonderöffnungszeiten. |
| M02 | MUST | Gültigkeitszeitraum | Start- und Enddatum können eingegeben werden. Das Enddatum darf nicht vor dem Startdatum liegen. |
| M03 | MUST | Automatische Anzeige | Die Mitteilung wird ab dem Startdatum angezeigt und nach dem Enddatum automatisch nicht mehr öffentlich dargestellt. Beide Tage sind eingeschlossen. |
| M04 | MUST | Manuelle Deaktivierung | Deaktivierte Mitteilungen werden unabhängig vom Zeitraum nicht öffentlich dargestellt. |
| M05 | MUST | Keine manuelle Nachbearbeitung erforderlich | Das automatische Ein- und Ausblenden funktioniert ohne erneute Speicherung, Codeänderung oder Deployment. |

Für zeitliche Regeln gilt die Zeitzone Europe/Zurich. Ein laufender Hintergrundjob ausschliesslich zur Anzeige von Mitteilungen ist nicht erforderlich, sofern die Datumslogik bei der Auslieferung zuverlässig umgesetzt werden kann.

## 8. Nichtfunktionale Anforderungen

| ID | Priorität | Anforderung | Abnahmekriterium |
|---|---|---|---|
| NF01 | MUST | Benutzerfreundlichkeit | Die Betreiberin kann nach kurzer Einführung einen Text ändern, ein Bild verwalten und eine Ferienmeldung erfassen, ohne technische Unterstützung oder Zugriff auf Quellcode. |
| NF02 | MUST | Responsivität | Öffentlicher Auftritt und Dashboard werden auf üblichen kleinen, mittleren und grossen Viewports geprüft. |
| NF03 | MUST | Performance | CSS und JavaScript werden produktionsgerecht ausgeliefert. Bilder besitzen passende Abmessungen und werden lazy geladen, soweit sie nicht unmittelbar sichtbar sein müssen. |
| NF04 | MUST | Barrierearme Bedienung | Semantische HTML-Struktur, sichtbarer Tastaturfokus, verständliche Labels, ausreichende Farbkontraste und sinnvolle Bildbeschreibungen. Die vergrösserte Galerieansicht ist per Tastatur bedienbar und schliessbar. |
| NF05 | MUST | Datensparsamkeit | Keine Werbetracker, Analytics, eingebetteten Karten, extern geladenen Schriften oder öffentlichen Kundenkonten. Notwendige Authentifizierungs-Cookies sind für die Administration zulässig. |
| NF06 | MUST | Wartbarkeit | Verständliche Django-Struktur, möglichst wenig externe Abhängigkeiten, dokumentierte Installation, nachvollziehbare Konfiguration und Datenbankmigrationen. |
| NF07 | MUST | Automatisierte Tests | Zentrale Funktionen und sicherheitsrelevante Berechtigungen besitzen reproduzierbare Tests. Alle zum PR gehörenden Tests sind erfolgreich. |
| NF08 | SHOULD | Suchmaschinenfreundlichkeit | Sinnvolle Seitentitel, Meta-Beschreibungen, semantische Überschriften, Sitemap und robots.txt. Private Verwaltungsbereiche sollen nicht indexiert werden. |
| NF09 | MUST | Migrationskompatibilität | Bestehende öffentliche Pfade werden zu ihren neuen Entsprechungen weitergeleitet, soweit sie vom neuen System abgedeckt werden. |
| NF10 | MUST | Geringe Betriebskosten | Alle erforderlichen Komponenten der ersten Version sind ohne zwingende kostenpflichtige Framework- oder CMS-Lizenzen nutzbar. Keine unnötigen SaaS-Abhängigkeiten. |
| NF11 | MUST | Portabilität | Die Anwendung lässt sich unabhängig vom noch offenen Hostinganbieter lokal installieren, testen und konfigurieren. |
| NF12 | MUST | Manuelle Datensicherung | Ein dokumentierter Weg zur konsistenten Datenbanksicherung und Wiederherstellung ist vorhanden. Es wird kein automatischer Backupjob implementiert. |

Als Prüfbasis für responsive Ansichten sind beispielsweise Breiten von 360, 768 und 1440 CSS-Pixeln geeignet. Ein verbindliches quantitatives Performanceziel und die dafür benötigte Umgebung können im Architekturvorschlag definiert werden. Ein formal bestätigtes Accessibility-Audit ist nicht Bestandteil des MVP.

### 8.1 Bestehende URLs

Bei Übernahme der bisherigen Domain sollen permanente Weiterleitungen eingerichtet werden:

| Alter Pfad | Ziel |
|---|---|
| `/willkommen` | `/#willkommen` |
| `/hier-jetzt` | `/#hier-jetzt` |
| `/wann-wo` | `/#wann-wo` |
| `/impulse` | `/#impulse` |
| `/impressum` | Impressumsseite |

Die finalen Sprungmarken können sich im Architekturvorschlag ändern, sofern die Weiterleitungen und Navigationslinks angepasst und getestet werden. Die neue Datenschutzerklärung erhält eine eigene URL.

## 9. Sicherheitsanforderungen

Das Repository ist öffentlich. Sicherheitsmechanismen dürfen nicht von der Geheimhaltung des Quellcodes abhängen.

| ID | Priorität | Anforderung / Abnahmekriterium |
|---|---|---|
| S01 | MUST | Keine API-Tokens, Passwörter, SECRET_KEY-Werte, produktiven Konfigurationen oder Zugangsdaten in Git. Vertrauliche Werte werden ausserhalb des Repositorys konfiguriert. Eine Beispielkonfiguration enthält ausschliesslich Platzhalter. |
| S02 | MUST | Produktive Datenbankdateien, Datenexporte, Sicherungen, Benutzeruploads, Kundenfotos, personenbezogene Protokolle und lokale Secrets sind nicht Teil des Git-Repositorys. Passende Ignore-Regeln sind vorhanden. |
| S03 | MUST | Django Auth und serverseitige Berechtigungsprüfungen schützen sämtliche Verwaltungsfunktionen einschliesslich direkter URLs und Änderungsanfragen. Ein versteckter Link ist kein Zugriffsschutz. |
| S04 | MUST | Produktionsbetrieb mit HTTPS, explizit erlaubten Hosts, deaktiviertem DEBUG und geeigneten sicheren Session- und CSRF-Cookie-Einstellungen. Sicherheitsrelevante Konfigurationen können je Umgebung gesetzt werden. |
| S05 | MUST | CSRF-Schutz, sichere Template-Ausgabe, serverseitige Eingabevalidierung und ORM-basierte Datenbankzugriffe. Redaktionelles HTML wird auf erlaubte Elemente und Attribute begrenzt. |
| S06 | MUST | Fehlgeschlagene Loginversuche werden geeignet begrenzt. Die Anwendung enthält keine Standardpasswörter und keine vorgegebenen produktiven Benutzerzugänge. |
| S07 | MUST | Uploads werden auf Typ, Grösse und tatsächliche Bilddekodierbarkeit geprüft. Bilder werden sicher re-enkodiert. Nicht benötigte EXIF-Metadaten werden entfernt. Upload-Dateien können nicht als Code ausgeführt werden. |
| S08 | MUST | Nicht veröffentlichte Dateien sind nicht anonym abrufbar. Die Auslieferung und das Caching müssen eine wirksame Deaktivierung oder Entfernung ermöglichen. |
| S09 | MUST | Fehlermeldungen und Logs dürfen keine Geheimnisse oder vertraulichen Inhalte an Besucher:innen offenlegen. |
| S10 | MUST | Abhängigkeiten müssen nachvollziehbar versioniert sein. Reproduzierbare Installation und Prüfung auf bekannte relevante Sicherheitsprobleme sind vorzusehen. |
| S11 | MUST | Vor Freigabe zur Produktion wird `python manage.py check --deploy` ausgeführt. Relevante Warnungen werden behoben oder als bewusst akzeptierte, nachvollziehbar begründete Abweichung dokumentiert. |
| S12 | MUST | Sicherheitsrelevante Tests decken unberechtigte Änderungsversuche, nicht erlaubte Rollen, problematischen Rich Text, ungültige Uploads und Direktzugriffe auf ausgeblendete Bilder ab. |

Diese Anforderungen ersetzen keinen abschliessenden Sicherheitsreview der tatsächlichen Implementierung und Deployment-Konfiguration.

## 10. Technischer Rahmen

### 10.1 Vorgegebene Technologien

- Python.
- Django, bevorzugt eine noch unterstützte LTS-Version, beispielsweise Django 5.2 LTS.
- Django Templates für serverseitiges Rendering.
- Tailwind CSS, lokal für das Projekt gebaut.
- Django Auth.
- Öffentliche GitHub-Versionsverwaltung.

Die exakten Python-, Django- und Tailwind-Versionen sind im technischen Vorschlag festzulegen. Sie müssen mit der tatsächlichen Entwicklungs- und späteren Produktionsumgebung kompatibel sein und unterstützt werden.

### 10.2 Architekturpräferenzen

- SQLite ist für den geringen erwarteten Umfang eine bevorzugte Ausgangslösung. Abweichungen sind zu begründen.
- Möglichst wenig JavaScript und zusätzliche Abhängigkeiten.
- Kein Frontend-Framework und keine separate REST-API ohne nachvollziehbaren Bedarf.
- Bilder ausserhalb des Repositorys in der für die Anwendung vorgesehenen Medienablage speichern.
- Gemeinsame Datenmodelle und Geschäftslogik für öffentliches Frontend, Betreiber-Dashboard und technischen Django Admin.

Die Datenmodelle, Django-App-Aufteilung, Wahl des Rich-Text-Editors, Bildauslieferung, Teststruktur und konkrete Implementierung sind **nicht verbindlich vorgegeben**. Sie sind Bestandteil des von Clawron zu erarbeitenden Architekturvorschlags.

### 10.3 Entwicklungsumgebung

- Installation in einer lokalen Python-Umgebung.
- Dokumentierter CSS-Build einschliesslich benötigter Werkzeuge.
- Dokumentierte Umgebungsvariablen, Beispielkonfiguration und Datenbankmigrationen.
- Testdaten, die keine echten personenbezogenen Daten oder nicht freigegebenen Bilder enthalten.
- Dokumentierter Start der lokalen Entwicklungsumgebung.
- Automatisierte Testausführung in der CI für Pull Requests.
- Abhängigkeiten müssen mit der verfügbaren Clawron-Sandbox vereinbar sein. Neue Abhängigkeiten oder erforderliche Anpassungen der Entwicklungswerkzeuge werden dem Product Owner zur Entscheidung vorgelegt, statt die Sandbox-Sicherheit zu umgehen.

## 11. Datenschutz, Impressum und Inhalte vor Veröffentlichung

Der öffentliche Auftritt soll datensparsam sein. Die Datenschutzerklärung beschreibt nur die tatsächliche technische Umsetzung und die tatsächlich stattfindende Datenbearbeitung, einschliesslich relevanter Zugriffsprotokolle und allfälliger Hosting-Dienstleister.

Vor dem Livegang müssen folgende Punkte bestätigt sein:

- Betreibername, Geschäftsanschrift, Telefonnummer und erforderliche Kontaktangaben.
- Rechtlich geeignete Betreiber- und Datenschutzangaben, abhängig vom tatsächlichen Betrieb und Hosting.
- Freigabe der aktuellen Texte, Fotografien, Logos und Markenmaterialien sowie Berechtigung zur Veröffentlichung erkennbarer Personen.
- Ob eine freiwillige Nennung der technischen Entwicklung gewünscht ist. Die technische Verantwortung des bisherigen Dienstleisters wird nicht ungeprüft übernommen.

Der Product Owner und die Betreiberin geben die finalen rechtlichen und redaktionellen Inhalte frei. Die Entwicklung kann mit klar als solche gekennzeichneten Platzhaltern erfolgen.

Informationsquellen für die abschliessende rechtliche Prüfung:

- EDÖB, Informationspflicht: https://www.edoeb.admin.ch/de/informationspflicht
- EDÖB, Umgang mit Fotos: https://www.edoeb.admin.ch/de/umgang-mit-fotos
- UWG, Fedlex: https://www.fedlex.admin.ch/redirect/rs/241/de

## 12. Betrieb und manuelle Datensicherung

Der Hostinganbieter und die konkrete Produktionsarchitektur werden später entschieden. Es werden keine kostenpflichtigen Dienste, Hostingverträge, DNS-Änderungen oder produktiven Deployments ohne Freigabe des Product Owners vorgenommen.

Die Anwendung soll beim späteren Deployment konfigurierbar sein, ohne Quellcode mit vertraulichen Werten zu versehen.

Datensicherung ist bewusst ein **manueller Betriebsprozess**:

- Der Product Owner erstellt ungefähr einmal jährlich oder nach Änderungen der Betreiberin eine konsistente Sicherung der produktiven Datenbank.
- Eine zusätzliche manuelle Sicherung vor Datenbankmigrationen oder grösseren Releases ist empfohlen.
- Die ursprünglichen Fotos liegen lokal bei der Betreiberin. Eine automatisierte Sicherung von Fotos ist nicht verlangt. Eine automatisierte Sicherung der Datenbank ist ebenfalls ausdrücklich nicht verlangt.
- Clawron dokumentiert die manuelle Sicherung sowie die Wiederherstellung einer Datenbank in einer getrennten Testumgebung.
- Die Dokumentation muss erläutern, welche Medienpfade und Bilddateien zu einer vollständigen Wiederherstellung erforderlich sind. Sind nur die Datenbank und lokal vorhandene Originalfotos verfügbar, kann eine erneute Bereitstellung, Zuordnung oder ein erneuter Upload von Bildern notwendig sein.
- Es wird kein Backup-Dashboard, Backup-Scheduler, Cronjob oder automatischer externer Backupdienst entwickelt.
- Bei einem Datenverlust können Änderungen seit der letzten manuellen Sicherung verloren gehen. Dieses Risiko ist bei der Wahl des Sicherungszeitpunkts zu berücksichtigen.

## 13. Explizit ausserhalb des Projektumfangs

- Onlinebuchung und Kalenderintegration.
- Onlineshop, Zahlungen, Preisübersichten.
- Kundenverwaltung, öffentliche Benutzerkonten.
- Kontaktformulare, Newsletter, Marketingautomatisierung.
- Mehrsprachigkeit.
- Frei konfigurierbarer Website-Baukasten und beliebige Seitenerstellung.
- Freigabe- und Entwurfsworkflow oder redaktionelle Versionshistorie.
- Automatische Öffnungsstatusberechnung und Feiertagskalender.
- Werbetracking, Besucherstatistiken und eingebaute Drittanbieter-Karten.
- Verwaltung von unterschriebenen Foto-Einwilligungserklärungen.
- Automatische Datensicherung.
- Festlegung des Hostinganbieters und produktiver Domaintransfer vor einer separaten Entscheidung.
- Automatisches Deployment in die Produktionsumgebung ohne Freigabe.
- Native App.

Erweiterungen werden separat priorisiert und ausdrücklich freigegeben.

## 14. Verifikation und Definition of Done

### 14.1 Übergreifende Abnahmeszenarien

1. **Telefonischer Erstkontakt:** Eine Besucherin öffnet die Startseite auf einem Smartphone. Adresse und Telefonnummer sind sofort erkennbar und der Telefon-Link funktioniert.
2. **Textänderung:** Die Betreiberin meldet sich an, findet «Hier & Jetzt», bearbeitet den vollständigen Text und speichert. Die öffentliche Website zeigt den neuen formatierten Text.
3. **Öffnungszeiten:** Die Betreiberin passt das mehrzeilige Textfeld an. Die Website zeigt den geänderten Text mit Zeilenumbrüchen.
4. **Zentrale Bilder:** Die Betreiberin ersetzt Titelbild oder Porträt. Die neue Version erscheint ohne Deployment.
5. **Galerie:** Die Betreiberin lädt Bilder hoch, ändert deren Reihenfolge, blendet eines aus und löscht ein anderes. Nach Neuladen entspricht die öffentliche Galerie dem gespeicherten Zustand. Ausgeblendete und gelöschte Bild-URLs werden anonym nicht mehr ausgeliefert.
6. **Ferienmeldung:** Eine aktivierte Mitteilung mit zukünftigem Startdatum ist vor Beginn unsichtbar, während des Zeitraums sichtbar und nach Ablauf unsichtbar. Die manuelle Deaktivierung unterdrückt sie sofort.
7. **Berechtigung:** Eine nicht angemeldete Person oder ein Benutzer ohne die notwendige Berechtigung kann Inhalte weder direkt noch über manipulierte Anfragen ändern. Die Betreiberin kann den technischen Django Admin nicht nutzen.
8. **Upload- und Textsicherheit:** Ungültige oder nicht erlaubte Uploads werden abgelehnt. Nicht erlaubtes HTML oder Skriptinhalte werden nicht ausgeführt.
9. **Alt-URLs:** Vorhandene alte Inhalts-URLs leiten zur jeweils passenden Stelle der neuen Website weiter.
10. **Manuelle Wiederherstellung:** Der in der technischen Dokumentation beschriebene Prozess zur Sicherung und Wiederherstellung der Datenbank ist in einer Testumgebung nachvollziehbar.
11. **Bedienungsabnahme:** Die Betreiberin führt mindestens die zentralen Aufgaben Textänderung, Fotoverwaltung und Ferienmeldung selbst aus und erhält verständliche Rückmeldungen.

### 14.2 Fertigstellungsbedingungen

Ein Arbeitspaket ist fertig, wenn:

- die relevanten Anforderungen erfüllt und im PR referenziert sind,
- die automatisierten Tests erfolgreich sind,
- keine nicht freigegebenen Änderungen am Projektumfang enthalten sind,
- relevante Dokumentation und gegebenenfalls Migrationen aktualisiert sind,
- keine Geheimnisse oder produktiven Inhalte committed wurden,
- der Product Owner den PR reviewed und freigegeben hat.

Die erste produktive Version ist erst nach Erfüllung der MUST-Anforderungen, erfolgreicher manueller Abnahme, genehmigtem Design, Prüfung der produktiven Konfiguration und Freigabe der tatsächlichen Website-Inhalte bereit für den Livegang. Nicht umgesetzte SHOULD-Anforderungen sind dokumentiert.

## 15. Nächster Arbeitsschritt

Clawron erhält zunächst dieses Dokument, nicht den Auftrag zur unmittelbaren Implementierung der gesamten Website. Er soll:

1. Anforderungen auf Vollständigkeit, Widersprüche und Umsetzbarkeit prüfen.
2. Einen technischen Architekturvorschlag erarbeiten, einschliesslich Datenmodell, Zugriffsmodell, Medienauslieferung, Inhaltsbearbeitung, Abhängigkeiten und Tests.
3. Einen UI-/Navigationsvorschlag für Dashboard und öffentliche Website erstellen, der die fixen Inhaltsbereiche und das bestehende Branding berücksichtigt.
4. Eine überschaubare Entwicklungsplanung mit einzeln reviewbaren Arbeitspaketen und Abhängigkeiten vorschlagen.
5. Offene Entscheidungen und Sicherheitsrisiken benennen.

Erst nach Abnahme dieser Planung beginnt die schrittweise Implementierung über Pull Requests.

### Offene Entscheidungen vor der Implementierung bzw. dem Livegang

| Entscheidung | Zeitpunkt |
|---|---|
| Konkretes Design und Markenmaterialien | Vor der Frontend-Implementierung bzw. Designabnahme |
| Datenmodelle, App-Struktur, Abhängigkeiten, Upload-Grenzen und Bildauslieferung | Architekturreview |
| Umsetzungsdetails des Rich-Text-Editors | Architekturreview |
| Lizenz des öffentlichen Repositorys und separate Rechte an Markenmaterial und Fotos | Vor Veröffentlichung des Repository-Inhalts |
| Hosting, Produktionsdatenbank-Konfiguration, HTTPS, Domainmigration und Betriebsdetails | Vor Produktionsdeployment |
| Finale rechtliche Angaben und freigegebene redaktionelle Inhalte | Vor Livegang |

### Präzisierungen dieser Spezifikation

Die Begrenzung von Rich Text, Bild-Alternativtexte, die vorgeschlagene Navigation, die genaue Zeitsemantik von Mitteilungen, die direkte Zugriffssperre ausgeblendeter Bilder und die exemplarischen Prüfbreiten sind technische und redaktionelle Präzisierungen der bisherigen Anforderungen. Sie werden hier als sinnvolle Abnahmegrundlage vorgeschlagen und können durch den Product Owner vor Beginn der betroffenen Implementierung angepasst werden.

## Referenzen für den Architekturvorschlag

- Django Security: https://docs.djangoproject.com/en/5.2/topics/security/
- Django Deployment Checklist: https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/
