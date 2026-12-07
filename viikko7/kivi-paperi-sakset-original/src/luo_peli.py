from kps_pelaaja_vs_pelaaja import KPSPelaajaVsPelaaja
from kps_tekoaly import KPSTekoaly
from tekoaly import Tekoaly
from tekoaly_parannettu import TekoalyParannettu

def luo_peli(valinta):
    if valinta.endswith("a"):
        return KPSPelaajaVsPelaaja()
    if valinta.endswith("b"):
        return KPSTekoaly(Tekoaly())
    if valinta.endswith("c"):
        return KPSTekoaly(TekoalyParannettu(10))

    return None