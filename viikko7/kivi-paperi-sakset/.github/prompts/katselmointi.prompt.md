---
name: katselmointi
description: Katselmoi koko projektin koodin ja raportoi löydökset
agent: agent
---

Katselmoi tämän projektin koodi ja raportoi löydökset. Älä muuta mitään tiedostoja.

## Työskentelytapa

- Katselmointi kohdistuu koko projektiin. Älä rajaa sitä git diffiin tai viimeisimpiin muutoksiin.
- Muodosta ensin luettelo projektin kaikista lähdekoodi- ja testitiedostoista ja käy jokainen niistä läpi kokonaan.
- Tee katselmointi itse. Älä delegoi sitä aliagentille.
- Älä muuta tiedostoja katselmoinnin aikana.

## Tarkasteltavat näkökulmat

1. **Suunnitteluperiaatteet**: toisteisuus ja turhat riippuvuudet (esim. riippuuko pääohjelma konkreettisista luokista tarpeettomasti).
2. **Testien kattavuus ja laatu**: mitä on testattu ja mitä ei, ovatko testit luotettavia ja ymmärrettäviä.
3. **Tietoturva**: onko sovellus käynnistetty `debug=True`-asetuksella, onko koodissa kovakoodattuja salaisuuksia, validoidaanko käyttäjän syöte.

## Raportin muoto

- Jokainen näkökulma käsitellään omassa osiossaan. Jos jostain näkökulmasta ei löydy huomautettavaa, kerro se perusteluineen.
- Jokaisesta löydöksestä kerrotaan tiedosto ja rivit sekä korjausehdotus.
- Raportin lopussa luetellaan kaikki läpikäydyt tiedostot.
