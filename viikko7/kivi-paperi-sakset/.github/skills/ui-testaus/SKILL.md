---
name: ui-testaus
description: 'Testaa kivi-paperi-sakset-sovelluksen web-käyttöliittymän selaimella Playwright MCP:n avulla. Käytä kun käyttöliittymää on muutettu tai kun pyydetään testaamaan, tarkastamaan tai kokeilemaan käyttöliittymää.'
---
1. Käynnistä sovellus projektin juuressa komennolla `python src/index.py`. Sovellus toimii osoitteessa http://localhost:8000.
2. 2. Testaa käyttöliittymä selaimella Playwright MCP:n työkaluilla. Jos Playwright MCP ei ole käytettävissä, älä korvaa sitä muilla työkaluilla (esim. Robot Framework -testeillä tai Seleniumilla). Pysähdy ja raportoi, että selaintyökalut puuttuvat.
3. Testaa ainakin nämä tilanteet:
   - ihminen vs. ihminen: pelaa kierros, tarkista pistetilanne
   - ihminen vs. yksinkertainen tekoäly: pelaa kierros, tarkista että tietokoneen siirto näkyy
   - ihminen vs. parannettu tekoäly: pelaa kierros, tarkista että tietokoneen siirto näkyy
   - pelin päättyminen: peli päättyy vasta kun jollain on vähintään kolme voittoa ja kahden voiton johto
   - virheellinen syöte: käyttöliittymä ei kaadu eikä näytä virheilmoitusta
4. Sulje sovellus testauksen jälkeen.
5. Raportoi tulokset listana: jokaisesta testatusta tilanteesta tilanne ja lopputulos (OK / virhe + kuvaus). Kerro raportin alussa, millä työkalulla testaus tehtiin.
