import os
from uuid import uuid4

from flask import Flask, flash, redirect, render_template, request, session, url_for

from luo_peli import luo_peli
from tuomari import Tuomari

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or os.urandom(32)

PELIMUODOT = {
    "ihminen": ("a", "Ihminen vastaan ihminen"),
    "tekoaly": ("b", "Yksinkertainen tekoäly"),
    "parempi_tekoaly": ("c", "Parannettu tekoäly"),
}
SIIRROT = {"k": "Kivi", "p": "Paperi", "s": "Sakset"}
VOITTOJEN_RAJA = 3
PELIT = {}


@app.get("/")
def index():
    peli = PELIT.get(session.get("peli_id"))
    return render_template(
        "index.html",
        peli=peli,
        pelimuodot=PELIMUODOT,
        siirrot=SIIRROT,
    )


def _luo_pelin_tila(pelimuoto):
    return {
        "pelimuoto": pelimuoto,
        "nimi": PELIMUODOT[pelimuoto][1],
        "peli": luo_peli(PELIMUODOT[pelimuoto][0]),
        "tuomari": Tuomari(),
        "kierrokset": [],
        "paattynyt": False,
        "voittaja": None,
    }


@app.post("/uusi-peli")
def uusi_peli():
    pelimuoto = request.form.get("pelimuoto")
    if pelimuoto not in PELIMUODOT:
        flash("Valitse jokin tarjolla olevista pelimuodoista.")
        return redirect(url_for("index"))

    peli_id = str(uuid4())
    PELIT[peli_id] = _luo_pelin_tila(pelimuoto)
    session["peli_id"] = peli_id
    return redirect(url_for("index"))


@app.post("/siirto")
def siirto():
    peli = PELIT.get(session.get("peli_id"))
    if peli is None:
        flash("Aloita ensin uusi peli.")
        return redirect(url_for("index"))

    if peli["paattynyt"]:
        flash("Peli on jo päättynyt. Aloita uusi peli.")
        return redirect(url_for("index"))

    ekan_siirto = request.form.get("ekan_siirto", "")
    if not peli["peli"]._onko_ok_siirto(ekan_siirto):
        flash("Valitse siirroksi kivi, paperi tai sakset.")
        return redirect(url_for("index"))

    if peli["pelimuoto"] == "ihminen":
        tokan_siirto = request.form.get("tokan_siirto", "")
        if not peli["peli"]._onko_ok_siirto(tokan_siirto):
            flash("Valitse myös toisen pelaajan siirto.")
            return redirect(url_for("index"))
    else:
        tokan_siirto = peli["peli"]._toisen_siirto(ekan_siirto)

    tuomari = peli["tuomari"]
    tasapelit = tuomari.tasapelit
    ekan_pisteet = tuomari.ekan_pisteet
    tuomari.kirjaa_siirto(ekan_siirto, tokan_siirto)

    if tuomari.tasapelit > tasapelit:
        tulos = "Tasapeli"
    elif tuomari.ekan_pisteet > ekan_pisteet:
        tulos = "Pelaaja 1 voitti"
    else:
        tulos = "Pelaaja 2 voitti" if peli["pelimuoto"] == "ihminen" else "Tietokone voitti"

    peli["kierrokset"].insert(
        0,
        {
            "pelaaja1": SIIRROT[ekan_siirto],
            "pelaaja2": SIIRROT[tokan_siirto],
            "tulos": tulos,
        },
    )
    if tuomari.ekan_pisteet >= VOITTOJEN_RAJA and tuomari.ekan_pisteet - 2 >= tuomari.tokan_pisteet:
        peli["paattynyt"] = True
        peli["voittaja"] = "Pelaaja 1"
    elif tuomari.tokan_pisteet >= VOITTOJEN_RAJA and tuomari.tokan_pisteet - 2 >= tuomari.ekan_pisteet:
        peli["paattynyt"] = True
        peli["voittaja"] = (
            "Pelaaja 2" if peli["pelimuoto"] == "ihminen" else "Tietokone"
        )

    return redirect(url_for("index"))


@app.post("/nollaa")
def nollaa():
    peli_id = session.get("peli_id")
    peli = PELIT.get(peli_id)
    if peli is None:
        flash("Aloita ensin uusi peli.")
        return redirect(url_for("index"))

    PELIT[peli_id] = _luo_pelin_tila(peli["pelimuoto"])
    return redirect(url_for("index"))


@app.post("/lopeta")
def lopeta():
    peli_id = session.pop("peli_id", None)
    if peli_id is not None:
        PELIT.pop(peli_id, None)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(port=8000)
