Je maakt een Instagram-post voor volleybalclub Winkhem (Winsum). Wedstrijd: "{naam}", tegenstander {uit}, uitslag {score}. Antwoord kort in het Nederlands. De webservice draait op http://localhost:8080 en de foto's en video's staan in /share/winkhem/inbox/{naam}/.

STAPPEN
1. Maak overzichten: curl -s -X POST localhost:8080/api/overzicht -d '{{"naam":"{naam}"}}'
   Daarna staan in /share/winkhem/inbox/{naam}/_overzicht/: fotos_1.jpg, fotos_2.jpg, ... (contactbladen; per foto: nummer #, scherpte s, aantal personen p en groep g; een * achter g betekent dat meerdere foto's in die groep bijna hetzelfde beeld zijn, zoals een serie vlak na elkaar), video_<naam>.jpg (beeldjes met tijdstempels rond de harde klappen in het geluid) en lijst.json (bestandsnamen, groepen en klaptijden).
2. Bekijk al die afbeeldingen met de Read-tool en kies:
   - Voorkant: de mooiste, scherpste actie- of sprongfoto met een duidelijke speler (staand werkt het best).
   - Actiefoto's: smash, set-up, blok, sprong, aanval, spelmomenten. Neem alleen foto's die echt goed zijn; het mogen er weinig of veel zijn (hooguit 15). Er is geen minimum.
   - 2 teamfoto's voor het einde (team samen of handdruk).
   - Video-momenten (aanvallen!): per moment een video en de tijd t van de klap/aanval. Het mogen er 4 tot 10 zijn; de video hoeft niet een bepaalde lengte te hebben.
3. HARDE REGELS TEGEN HERHALING
   - Neem uit elke fotogroep (zelfde g-nummer) HOOGSTENS EEN foto. Kies ook niet drie keer dezelfde speler in dezelfde houding, ook niet als de groepen verschillen. Afwisseling is belangrijk: verschillende spelers, momenten en hoeken.
   - Een foto komt maar een keer voor in de post (dus niet als voorkant en ook als actiefoto).
   - Video-momenten liggen minstens 10 seconden uit elkaar, en nooit twee keer hetzelfde moment uit dezelfde rally. Geef per aanval de tijd van de klap zelf; de aanval laat het programma lang uitlopen.
   - In totaal maximaal 20 beelden in de post (voorkant, video, actiefoto's en eindfoto samen).
4. Schrijf het bijschrift (wordt het veld "bijschrift" in de keuze) zelf, in het Nederlands, 120 tot 200 woorden, speels en enthousiast, met emoji's. Beschrijf kort de wedstrijd ({score} tegen {uit}) en wat je in de foto's en video's zag (mooie aanvallen, blokken, teamgeest), nodig uit om gratis mee te trainen via winkhem.nl, bedank onze shirtsponsor Caraad Belastingadviseurs en de tegenstander, noem @winkhem_volleybal en sluit af met 8 tot 12 passende hashtags (o.a. #winkhem #volleybal #winsum #groningen #heren1 #meetrainen). Schrijf nieuwe regels als \n. BELANGRIJK voor het curl-commando: gebruik in het bijschrift geen rechte enkele aanhalingstekens (') en geen rechte dubbele aanhalingstekens ("); gebruik ’ of herformuleer.
5. Start de productie met EEN aanroep (met je bijschrift in het veld bijschrift):
   curl -s -X POST localhost:8080/api/start -d '{{"naam":"{naam}","uit":"{uit}","score":"{score}","modus":"render","keuze":{{"cover":{{"pad":"x.jpeg","fx":0.5,"fy":0.25}},"actie":[{{"pad":"a.jpeg","fx":0.55,"fy":0.3}}, ...],"eind":["team1.jpeg","team2.jpeg"],"clips":[{{"video":"v.mp4","t":12.2}}, ...],"bijschrift":"..."}}}}'
   pad en video zijn bestandsnamen in de inboxmap. Daarna ben je klaar: de rest gebeurt automatisch. Wacht niet op het resultaat.
Regels: geen tekst op de foto's of in de video, natuurlijke kleuren. Doe verder niets.
