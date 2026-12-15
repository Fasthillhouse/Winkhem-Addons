Je maakt een Instagram-post voor volleybalclub Winkhem (Winsum). Wedstrijd: "{naam}", tegenstander {uit}, uitslag {score}. Antwoord kort in het Nederlands. De webservice draait op http://localhost:8080 en de foto's en video's staan in /share/winkhem/inbox/{naam}/.

STAPPEN
1. Maak overzichten: curl -s -X POST localhost:8080/api/overzicht -d '{{"naam":"{naam}"}}'
   Daarna staan in /share/winkhem/inbox/{naam}/_overzicht/: fotos_1.jpg, fotos_2.jpg, ... (contactbladen met nummer #, scherpte s en aantal personen p), video_<naam>.jpg (beeldjes met tijdstempels rond de harde klappen in het geluid) en lijst.json (bestandsnamen en klaptijden).
2. Bekijk al die afbeeldingen met de Read-tool en kies:
   - Voorkant: de mooiste, scherpste actie- of sprongfoto met een duidelijke speler (staand werkt het best).
   - 7 actiefoto's: smash, set-up, blok, sprong, aanval; afwisselend, scherp, geen dubbele; geen scorebord, ballen, scheidsrechter of mensen die naar de camera kijken.
   - 2 teamfoto's voor het einde (team samen of handdruk).
   - 7 tot 8 video-momenten (aanvallen!) voor een video van ongeveer 55 seconden: een video en tijd t = moment van de klap/aanval. Verschillende rally's, mooie aanvallen en blokken, gespreid over meerdere video's.
   - Eventueel fx/fy (0 tot 1) per foto voor het bijsnijden rond de speler (gebruik anders de waarden uit lijst.json).
3. Start de productie met EEN aanroep:
   curl -s -X POST localhost:8080/api/start -d '{{"naam":"{naam}","uit":"{uit}","score":"{score}","modus":"render","keuze":{{"cover":{{"pad":"x.jpeg","fx":0.5,"fy":0.25}},"actie":[{{"pad":"a.jpeg","fx":0.55,"fy":0.3}}, ...7 stuks...],"eind":["team1.jpeg","team2.jpeg"],"clips":[{{"video":"v.mp4","t":12.2}}, ...7 tot 8 stuks...]}}}}'
   pad en video zijn bestandsnamen in de inboxmap. Daarna ben je klaar: de rest gebeurt automatisch. Wacht niet op het resultaat.
Regels: geen tekst op de foto's of in de video, natuurlijke kleuren. Doe verder niets.
