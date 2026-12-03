#!/usr/bin/env python3
# Rosarium - App per recitare il Santo Rosario
# Copyright (C) 2025-2026 Beneretta80
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.

import os
import sys
from datetime import datetime

import gi

try:
    gi.require_version("Gtk", "4.0")
    gi.require_version("Gdk", "4.0")
except ValueError:
    print("Errore: GTK 4 non trovato.")
    print("Su Debian/Ubuntu: sudo apt install python3-gi gir1.2-gtk-4.0")
    sys.exit(1)

from gi.repository import Gdk, GLib, Gtk  # noqa: E402

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from rosario_data import (  # noqa: E402
    ANGELICA_IMMAGINI,
    ANGELICA_TEXTS,
    MISERICORDIA_TEXTS,
    MISTERI_DATA,
    NODI_TEXTS,
    TRADUZIONI,
    UI,
)

APP_ID = "io.github.beneretta80.rosarium"
VERSIONE = "1.1.2"
IMG_DIR = os.path.join(BASE_DIR, "images")


def immagine(nome):
    """Percorso completo di un'immagine, o None se il file non esiste."""
    if not nome:
        return None
    percorso = os.path.join(IMG_DIR, nome)
    return percorso if os.path.exists(percorso) else None


IMG_POMPEI = immagine("madonna_pompei.jpg")
IMG_CORONA = immagine("madonna_rosario_caravaggio.jpg") or IMG_POMPEI
IMG_NODI = immagine("madonna_scioglie_nodi.jpg") or IMG_CORONA
IMG_MISERICORDIA = immagine("divina_misericordia.jpg") or IMG_CORONA
IMG_ANGELICA = immagine("corona_angelica.jpg") or IMG_CORONA

# Indice in MISTERI_DATA per ogni giorno (0 = lunedì):
# Gioia lun/sab, Dolore mar/ven, Gloria mer/dom, Luce gio.
MISTERI_DEL_GIORNO = {0: 0, 1: 2, 2: 3, 3: 1, 4: 2, 5: 0, 6: 3}

CSS = """
window.rosarium { background: #faf0e6; }
window.rosarium .prayer, window.rosarium .intro-text, window.rosarium .intro-subtitle,
window.rosarium .dim-text, window.rosarium .progress-label { color: #5D2F00; }
.dot-off { color: #d3c4b0; font-size: 20px; margin: 0 3px; }
.dot-on { color: #e6a800; font-size: 20px; margin: 0 3px; text-shadow: 0 0 5px orange; }
.title { font-size: 24px; font-weight: bold; margin: 10px 0; }
window.rosarium .title, window.rosarium .intro-title { color: #8B4513; }
.intro-title { font-size: 36px; font-weight: bold; margin: 20px; }
.intro-subtitle { font-size: 20px; margin: 10px; }
.intro-text { font-size: 22px; margin: 15px; }
.prayer { font-size: 20px; padding: 15px; }
.rosario-card { margin: 10px; padding: 15px; background: white; border-radius: 10px; }
.rosario-card:hover, .rosario-card:focus { background: #fff8dc; box-shadow: 0 4px 8px rgba(0,0,0,0.2); }
.progress-label { font-size: 13px; opacity: 0.7; }
"""


def passo(testo, immagine=None, titolo=None, perle=0, perle_max=10, markup=False):
    return {
        "testo": testo,
        "immagine": immagine,
        "titolo": titolo,
        "perle": perle,
        "perle_max": perle_max,
        "markup": markup,
    }


def testo_mistero(m, lingua):
    """Titolo in grassetto + brano del Vangelo, come markup Pango."""
    titolo = m["titolo_it" if lingua == "IT" else "titolo_la"]
    vangelo = m.get("vangelo_it" if lingua == "IT" else "vangelo_la", "")
    return f"<b>{GLib.markup_escape_text(titolo)}</b>\n\n<i>{GLib.markup_escape_text(vangelo)}</i>"


def decine_misteri(misteri, lingua, intermezzo):
    """Le 5 decine: mistero + Padre Nostro, 10 Ave, Gloria e le preghiere di 'intermezzo'."""
    T = TRADUZIONI[lingua]
    passi = []
    for m in misteri["misteri"]:
        img = immagine(m["immagine"])
        apertura = testo_mistero(m, lingua) + "\n\n" + GLib.markup_escape_text(T["pater"])
        passi.append(passo(apertura, img, markup=True))
        for i in range(1, 11):
            passi.append(passo(f"{T['ave']}\n\n({i}/10)", img, perle=i))
        passi.append(passo(T["gloria"], img, perle=10))
        for testo in intermezzo:
            passi.append(passo(testo, img))
    return passi


def passi_classico(lingua, idx_misteri):
    T = TRADUZIONI[lingua]
    U = UI[lingua]
    misteri = MISTERI_DATA[idx_misteri]
    passi = [
        passo(T["segno"], IMG_CORONA),
        passo(T["odio"], IMG_CORONA),
        passo(T["gloria"], IMG_CORONA),
        passo(T["credo"], IMG_CORONA),
        passo(T["pater"], IMG_CORONA),
        passo(f"{T['ave']}\n\n{T['ave_fede']}", IMG_CORONA, perle=1, perle_max=3),
        passo(f"{T['ave']}\n\n{T['ave_speranza']}", IMG_CORONA, perle=2, perle_max=3),
        passo(f"{T['ave']}\n\n{T['ave_carita']}", IMG_CORONA, perle=3, perle_max=3),
        passo(T["gloria"], IMG_CORONA),
    ]
    passi += decine_misteri(misteri, lingua, [T["fatima"], T["regina_pace"]])
    passi += [
        passo(T["salve"], IMG_POMPEI),
        passo(T["litanie"], IMG_POMPEI),
        passo(T["sotto_litanie"], IMG_POMPEI),
        passo(T["finale"], IMG_POMPEI),
        passo(T["michele"], IMG_POMPEI),
        passo(f"{T['riposo']}\n\n(1/3)", IMG_POMPEI, perle=1, perle_max=3),
        passo(f"{T['riposo']}\n\n(2/3)", IMG_POMPEI, perle=2, perle_max=3),
        passo(f"{T['riposo']}\n\n(3/3)", IMG_POMPEI, perle=3, perle_max=3),
        passo(T["segno"], IMG_POMPEI),
        passo(U["fine_rosario"], IMG_POMPEI),
    ]
    titolo = misteri["nome_it" if lingua == "IT" else "nome_la"]
    return titolo, passi


def passi_nodi(lingua, idx_misteri):
    T = TRADUZIONI[lingua]
    U = UI[lingua]
    misteri = MISTERI_DATA[idx_misteri]
    passi = [
        passo(T["segno"], IMG_NODI),
        passo(T["odio"], IMG_NODI),
        passo(T["gloria"], IMG_NODI),
        passo(NODI_TEXTS["intro"], IMG_NODI),
        passo(T["credo"], IMG_NODI),
        passo(T["pater"], IMG_NODI),
        passo(f"{T['ave']}\n\n{T['ave_fede']}", IMG_NODI, perle=1, perle_max=3),
        passo(f"{T['ave']}\n\n{T['ave_speranza']}", IMG_NODI, perle=2, perle_max=3),
        passo(f"{T['ave']}\n\n{T['ave_carita']}", IMG_NODI, perle=3, perle_max=3),
        passo(T["gloria"], IMG_NODI),
    ]
    passi += decine_misteri(misteri, lingua, [NODI_TEXTS["giaculatoria"], T["fatima"]])
    passi += [
        passo(T["salve"], IMG_NODI),
        passo(NODI_TEXTS["finale"], IMG_NODI),
        passo(NODI_TEXTS["intenzioni"], IMG_NODI),
        passo(T["segno"], IMG_NODI),
        passo(U["fine_preghiera"], IMG_NODI),
    ]
    nome_misteri = misteri["nome_it" if lingua == "IT" else "nome_la"]
    return f"{U['nodi']} – {nome_misteri}", passi


def passi_misericordia(lingua, _idx=None):
    T = TRADUZIONI[lingua]
    U = UI[lingua]
    M = MISERICORDIA_TEXTS[lingua]
    img = IMG_MISERICORDIA
    passi = [
        passo(T["segno"], img),
        passo(T["pater"], img),
        passo(T["ave"], img),
        passo(T["credo"], img),
    ]
    for decina in range(1, 6):
        passi.append(passo(f"{U['decina']} {decina}\n\n{M['eterno_padre']}", img))
        for i in range(1, 11):
            passi.append(passo(f"{M['passione']}\n\n({i}/10)", img, perle=i))
    for i in range(1, 4):
        passi.append(passo(f"{M['santo_dio']}\n\n({i}/3)", img, perle=i, perle_max=3))
    passi += [
        passo(M["conclusiva"], img),
        passo(T["segno"], img),
        passo(U["fine_coroncina"], img),
    ]
    return U["misericordia"], passi


def passi_angelica(lingua, _idx=None):
    T = TRADUZIONI[lingua]
    U = UI[lingua]
    A = ANGELICA_TEXTS
    passi = [passo(f"{T['odio']}\n\n{T['gloria']}", IMG_ANGELICA)]
    for coro, saluto in enumerate(A["salutazioni"]):
        img = immagine(ANGELICA_IMMAGINI[coro]) or IMG_ANGELICA
        passi.append(passo(f"{saluto}\n\n{T['pater']}", img, perle_max=3))
        for i in range(1, 4):
            passi.append(passo(f"{T['ave']}\n\n({i}/3)", img, perle=i, perle_max=3))
    for testo in A["pater_finali"]:
        passi.append(passo(f"{testo}\n\n{T['pater']}", IMG_ANGELICA, perle_max=3))
    passi += [
        passo(A["preghiera"], IMG_ANGELICA),
        passo(A["orazione"], IMG_ANGELICA),
        passo(T["segno"], IMG_ANGELICA),
        passo(U["fine_angelica"], IMG_ANGELICA),
    ]
    return U["angelica"], passi


GENERATORI = {
    "classico": passi_classico,
    "nodi": passi_nodi,
    "misericordia": passi_misericordia,
    "angelica": passi_angelica,
}


class RosarioApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID)
        GLib.set_application_name("Rosarium")
        self.pagina = "benvenuto"
        self.tipo = None
        self.lingua = "IT"
        self.idx_misteri = MISTERI_DEL_GIORNO[datetime.now().weekday()]
        self.grano = 0
        self.passi = []
        self.titolo = ""
        self.win = None

    # ---------- avvio ----------

    def do_activate(self):
        if self.win:
            self.win.present()
            return

        Gtk.Window.set_default_icon_name(APP_ID)
        # L'app ha una sua palette chiara: chiede a GTK il tema chiaro anche se il sistema è scuro
        impostazioni = Gtk.Settings.get_default()
        if hasattr(Gtk, "InterfaceColorScheme"):  # GTK >= 4.20
            impostazioni.set_property("gtk-interface-color-scheme", Gtk.InterfaceColorScheme.LIGHT)
        else:
            impostazioni.set_property("gtk-application-prefer-dark-theme", False)
        self.win = Gtk.ApplicationWindow(application=self, title="Rosarium")
        self.win.set_default_size(1000, 700)
        self.win.add_css_class("rosarium")

        css = Gtk.CssProvider()
        if hasattr(css, "load_from_string"):  # GTK >= 4.12
            css.load_from_string(CSS)
        else:
            css.load_from_data(CSS.encode())
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        tasti = Gtk.EventControllerKey()
        tasti.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        tasti.connect("key-pressed", self.on_tasto)
        self.win.add_controller(tasti)

        self.mostra_pagina()
        self.win.present()

    @property
    def U(self):
        return UI[self.lingua]

    # ---------- widget riutilizzabili ----------

    def selettore_lingua(self):
        chiavi = list(TRADUZIONI.keys())
        menu = Gtk.DropDown.new_from_strings([TRADUZIONI[k]["nome"] for k in chiavi])
        menu.set_selected(chiavi.index(self.lingua))
        menu.set_halign(Gtk.Align.END)
        menu.set_tooltip_text(self.U["lingua"])
        menu.connect("notify::selected", self.on_lingua, chiavi)
        return menu

    def figura(self, percorso, larghezza, altezza):
        img = Gtk.Picture()
        img.set_content_fit(Gtk.ContentFit.CONTAIN)
        img.set_size_request(larghezza, altezza)
        if percorso:
            img.set_filename(percorso)
        return img

    def barra_superiore(self, indietro=True, home=True):
        barra = Gtk.Box(spacing=6, margin_top=10, margin_start=15, margin_end=15)
        if indietro:
            b = Gtk.Button(label="◀ " + self.U["indietro"])
            b.connect("clicked", lambda *_: self.indietro())
            barra.append(b)
        if home:
            b = Gtk.Button(icon_name="go-home-symbolic", tooltip_text=self.U["home"])
            b.connect("clicked", lambda *_: self.vai_inizio())
            barra.append(b)
        spazio = Gtk.Box(hexpand=True)
        barra.append(spazio)
        info = Gtk.MenuButton(icon_name="help-about-symbolic", tooltip_text=self.U["info"])
        info.set_popover(self.popover_info())
        barra.append(info)
        barra.append(self.selettore_lingua())
        return barra

    def popover_info(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, margin_top=10,
                      margin_bottom=10, margin_start=10, margin_end=10)
        box.append(Gtk.Label(label=f"Rosarium {VERSIONE}", css_classes=["heading"]))
        box.append(Gtk.Label(label=self.U["scorciatoie"], justify=Gtk.Justification.LEFT))
        link = Gtk.LinkButton(uri="https://github.com/Beneretta80/rosarium", label="GitHub")
        box.append(link)
        box.append(Gtk.Label(label="GPL-3.0-or-later", css_classes=["dim-label"]))
        pop = Gtk.Popover()
        pop.set_child(box)
        return pop

    # ---------- pagine ----------

    def pagina_benvenuto(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, vexpand=True)
        box.append(self.barra_superiore(indietro=False, home=False))

        centro = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20, vexpand=True,
                         halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
        centro.append(Gtk.Label(label=self.U["benvenuto"], css_classes=["intro-title"], wrap=True,
                                justify=Gtk.Justification.CENTER))
        if IMG_POMPEI:
            ritratto = self.figura(IMG_POMPEI, 300, 300)
            ritratto.set_vexpand(True)
            centro.append(ritratto)
        btn = Gtk.Button(label=self.U["continua"], halign=Gtk.Align.CENTER,
                         css_classes=["suggested-action", "pill"])
        btn.connect("clicked", lambda *_: self.vai_a("selezione"))
        centro.append(btn)
        centro.append(Gtk.Label(label=self.U["premi_spazio"], css_classes=["intro-subtitle"],
                                opacity=0.7))
        clic = Gtk.GestureClick()
        clic.connect("released", lambda *_: self.vai_a("selezione"))
        centro.add_controller(clic)
        box.append(centro)
        GLib.idle_add(btn.grab_focus)
        return box

    def pagina_selezione(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.append(self.barra_superiore(indietro=False))
        box.append(Gtk.Label(label=self.U["scegli"], css_classes=["intro-title"]))

        griglia = Gtk.Grid(row_spacing=20, column_spacing=20, halign=Gtk.Align.CENTER,
                           valign=Gtk.Align.CENTER, vexpand=True)
        voci = [
            ("classico", IMG_CORONA, self.U["classico"]),
            ("nodi", IMG_NODI, self.U["nodi"]),
            ("misericordia", IMG_MISERICORDIA, self.U["misericordia"]),
            ("angelica", IMG_ANGELICA, self.U["angelica"]),
        ]
        primo = None
        for i, (tipo, img, nome) in enumerate(voci):
            contenuto = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
            contenuto.append(self.figura(img, 300, 200))
            contenuto.append(Gtk.Label(label=nome, wrap=True, justify=Gtk.Justification.CENTER,
                                       css_classes=["intro-text"]))
            card = Gtk.Button(child=contenuto, css_classes=["rosario-card", "flat"])
            card.set_size_request(360, 290)
            card.connect("clicked", lambda _b, t=tipo: self.seleziona(t))
            griglia.attach(card, i % 2, i // 2, 1, 1)
            primo = primo or card

        scorri = Gtk.ScrolledWindow(vexpand=True, child=griglia)
        scorri.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        box.append(scorri)
        GLib.idle_add(primo.grab_focus)
        return box

    def pagina_intro(self):
        """Pagina che mostra i misteri del giorno e permette di sceglierne altri."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.append(self.barra_superiore())

        riga = Gtk.Box(spacing=30, vexpand=True, homogeneous=True,
                       margin_start=15, margin_end=15, margin_bottom=15)
        riga.append(self.figura(IMG_NODI if self.tipo == "nodi" else IMG_CORONA, 200, 250))

        testo = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15, valign=Gtk.Align.CENTER)
        T = TRADUZIONI[self.lingua]
        oggi = datetime.now().weekday()
        oggi_idx = MISTERI_DEL_GIORNO[oggi]
        nome_oggi = MISTERI_DATA[oggi_idx]["nome_it" if self.lingua == "IT" else "nome_la"]
        testo.append(Gtk.Label(
            label=self.U["oggi"].format(giorno=T["giorni"][oggi], misteri=nome_oggi),
            css_classes=["intro-text"], justify=Gtk.Justification.CENTER, wrap=True))

        testo.append(Gtk.Label(label=self.U["oppure"], opacity=0.7, css_classes=["dim-text"]))
        chiave = "nome_it" if self.lingua == "IT" else "nome_la"
        scelta = Gtk.DropDown.new_from_strings([m[chiave] for m in MISTERI_DATA])
        scelta.set_selected(self.idx_misteri)
        scelta.connect("notify::selected", lambda d, _p: setattr(self, "idx_misteri", d.get_selected()))
        testo.append(scelta)

        avvia = Gtk.Button(label=self.U["inizia"] + " →", css_classes=["suggested-action", "pill"])
        avvia.connect("clicked", lambda *_: self.avvia_preghiera())
        testo.append(avvia)
        riga.append(testo)
        box.append(riga)
        GLib.idle_add(avvia.grab_focus)
        return box

    def pagina_preghiera(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        box.append(self.barra_superiore())

        area = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, vexpand=True,
                       margin_start=15, margin_end=15, margin_bottom=10)
        self.lbl_titolo = Gtk.Label(css_classes=["title"], wrap=True)
        area.append(self.lbl_titolo)

        # Immagine e testo dividono lo spazio a metà, così le immagini larghe non schiacciano il testo
        riga = Gtk.Box(spacing=15, vexpand=True, homogeneous=True)
        sinistra = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.img_widget = self.figura(None, 250, 250)
        self.img_corrente = None
        self.img_widget.set_vexpand(True)
        sinistra.append(self.img_widget)

        perle = Gtk.Box(halign=Gtk.Align.CENTER)
        self.dots = []
        for _ in range(10):
            d = Gtk.Label(label="●", css_classes=["dot-off"])
            self.dots.append(d)
            perle.append(d)
        sinistra.append(perle)
        riga.append(sinistra)

        self.scorri = Gtk.ScrolledWindow(vexpand=True, hexpand=True)
        self.scorri.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.label = Gtk.Label(wrap=True, justify=Gtk.Justification.CENTER, valign=Gtk.Align.CENTER,
                               vexpand=True, css_classes=["prayer"], margin_start=10, margin_end=10)
        self.scorri.set_child(self.label)
        riga.append(self.scorri)
        area.append(riga)

        # Un clic sul testo o sull'immagine fa avanzare (non sulla barra di scorrimento)
        for w in (self.label, self.img_widget):
            clic = Gtk.GestureClick()
            clic.connect("released", lambda *_: self.avanza())
            w.add_controller(clic)

        fondo = Gtk.Box(spacing=10)
        self.btn_prec = Gtk.Button(label="◀")
        self.btn_prec.connect("clicked", lambda *_: self.indietro())
        fondo.append(self.btn_prec)
        self.progresso = Gtk.ProgressBar(hexpand=True, valign=Gtk.Align.CENTER)
        fondo.append(self.progresso)
        self.lbl_progresso = Gtk.Label(css_classes=["progress-label"])
        fondo.append(self.lbl_progresso)
        self.btn_succ = Gtk.Button(css_classes=["suggested-action"])
        self.btn_succ.connect("clicked", lambda *_: self.avanza())
        fondo.append(self.btn_succ)
        area.append(fondo)

        box.append(area)
        self.aggiorna_passo()
        GLib.idle_add(self.btn_succ.grab_focus)
        return box

    # ---------- aggiornamento del singolo passo (senza ricostruire la pagina) ----------

    def aggiorna_passo(self):
        p = self.passi[self.grano]
        self.lbl_titolo.set_text(p["titolo"] or self.titolo)
        if p["markup"]:
            self.label.set_markup(p["testo"])
        else:
            self.label.set_text(p["testo"])
        if p["immagine"] and p["immagine"] != self.img_corrente:
            self.img_widget.set_filename(p["immagine"])
            self.img_corrente = p["immagine"]

        for i, d in enumerate(self.dots):
            d.set_visible(i < p["perle_max"])
            d.remove_css_class("dot-on")
            d.remove_css_class("dot-off")
            d.add_css_class("dot-on" if i < p["perle"] else "dot-off")

        totale = len(self.passi)
        self.progresso.set_fraction((self.grano + 1) / totale)
        self.lbl_progresso.set_text(f"{self.grano + 1}/{totale}")
        ultimo = self.grano == totale - 1
        self.btn_succ.set_label(self.U["fine"] if ultimo else self.U["avanti"] + " ▶")
        self.scorri.get_vadjustment().set_value(0)

    # ---------- navigazione ----------

    def mostra_pagina(self):
        costruttori = {
            "benvenuto": self.pagina_benvenuto,
            "selezione": self.pagina_selezione,
            "intro": self.pagina_intro,
            "preghiera": self.pagina_preghiera,
        }
        self.win.set_child(costruttori[self.pagina]())

    def vai_a(self, pagina):
        self.pagina = pagina
        self.mostra_pagina()

    def seleziona(self, tipo):
        self.tipo = tipo
        self.idx_misteri = MISTERI_DEL_GIORNO[datetime.now().weekday()]
        if tipo in ("classico", "nodi"):
            self.vai_a("intro")
        else:
            self.avvia_preghiera()

    def genera_passi(self):
        self.titolo, self.passi = GENERATORI[self.tipo](self.lingua, self.idx_misteri)
        self.grano = min(self.grano, len(self.passi) - 1)

    def avvia_preghiera(self):
        self.grano = 0
        self.genera_passi()
        self.vai_a("preghiera")

    def avanza(self):
        if self.pagina != "preghiera":
            return
        if self.grano < len(self.passi) - 1:
            self.grano += 1
            self.aggiorna_passo()
        else:
            self.vai_a("selezione")

    def indietro(self):
        if self.pagina == "preghiera":
            if self.grano > 0:
                self.grano -= 1
                self.aggiorna_passo()
            elif self.tipo in ("classico", "nodi"):
                self.vai_a("intro")
            else:
                self.vai_a("selezione")
        elif self.pagina == "intro":
            self.vai_a("selezione")
        elif self.pagina == "selezione":
            self.vai_a("benvenuto")

    def vai_inizio(self):
        self.tipo = None
        self.grano = 0
        self.vai_a("benvenuto")

    def on_lingua(self, menu, _param, chiavi):
        nuova = chiavi[menu.get_selected()]
        if nuova == self.lingua:
            return
        self.lingua = nuova
        if self.pagina == "preghiera":
            self.genera_passi()  # stesso grano, testi nella nuova lingua
        # Ricostruisce la pagina dopo che il menu a tendina ha chiuso il suo popup
        GLib.idle_add(self.mostra_pagina)

    def on_tasto(self, _ctrl, keyval, _code, stato):
        focus = self.win.get_focus()
        if focus and focus.get_ancestor(Gtk.Popover):
            return False  # lascia i tasti ai menu a tendina aperti
        if stato & (Gdk.ModifierType.CONTROL_MASK | Gdk.ModifierType.ALT_MASK):
            if keyval in (Gdk.KEY_q, Gdk.KEY_w) and stato & Gdk.ModifierType.CONTROL_MASK:
                self.quit()
                return True
            return False
        if self.pagina == "benvenuto" and keyval in (Gdk.KEY_space, Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            self.vai_a("selezione")
            return True
        if self.pagina == "preghiera":
            if keyval in (Gdk.KEY_space, Gdk.KEY_Right, Gdk.KEY_Page_Down, Gdk.KEY_Return, Gdk.KEY_KP_Enter):
                self.avanza()
                return True
            if keyval in (Gdk.KEY_Left, Gdk.KEY_Page_Up, Gdk.KEY_BackSpace):
                self.indietro()
                return True
        if keyval == Gdk.KEY_Escape and self.pagina != "benvenuto":
            if self.pagina == "preghiera":
                self.vai_a("selezione")
            else:
                self.indietro()
            return True
        if keyval == Gdk.KEY_Home and self.pagina != "benvenuto":
            self.vai_inizio()
            return True
        return False


def main():
    return RosarioApp().run(sys.argv)


if __name__ == "__main__":
    sys.exit(main())
