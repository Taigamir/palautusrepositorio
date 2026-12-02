class Komento:
    def __init__(self, sovelluslogiikka, lue_syote):
        self._sovelluslogiikka = sovelluslogiikka
        self._lue_syote = lue_syote
        self._edellinen_arvo = 0

    def suorita(self):
        self._edellinen_arvo = self._sovelluslogiikka.arvo()
        self._laske()

    def kumoa(self):
        self._sovelluslogiikka.aseta_arvo(self._edellinen_arvo)

    def _laske(self):
        raise NotImplementedError

    def _operandi(self):
        try:
            return int(self._lue_syote())
        except ValueError:
            return 0


class Summa(Komento):
    def _laske(self):
        self._sovelluslogiikka.plus(self._operandi())


class Erotus(Komento):
    def _laske(self):
        self._sovelluslogiikka.miinus(self._operandi())


class Nollaus(Komento):
    def _laske(self):
        self._sovelluslogiikka.nollaa()
