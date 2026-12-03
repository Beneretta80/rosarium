# Rosarium 📿

App per Linux che guida, grano per grano, nella recita del **Santo Rosario** e di altre coroncine, in **italiano** e in **latino**.

![Un mistero del Rosario](screenshots/mistero.png)

## Preghiere

- **Santo Rosario**: propone i misteri del giorno (Gioia lun/sab, Dolore mar/ven, Gloria mer/dom, Luce gio), ma puoi sceglierne altri. Ogni mistero ha il suo brano di Vangelo e un'immagine sacra. Si chiude con Salve Regina, Litanie lauretane, preghiera a San Michele ed Eterno riposo.
- **Maria che scioglie i nodi**
- **Coroncina alla Divina Misericordia**
- **Corona Angelica di San Michele Arcangelo**, con le immagini dei nove cori angelici

Un contatore di grani e una barra di avanzamento mostrano sempre a che punto sei.

## Comandi da tastiera

| Tasto | Azione |
|---|---|
| Spazio, →, Invio, PagGiù | avanti |
| ←, Backspace, PagSu | indietro |
| Esc | torna alla scelta della preghiera |
| Home | torna all'inizio |
| Ctrl+Q | esci |

Puoi anche cliccare sul testo o sull'immagine per andare avanti.

## Installazione

### Pacchetto .deb (Debian, Ubuntu, Linux Mint…)

Scarica `rosarium_<versione>_all.deb` dalla pagina [Releases](https://github.com/Beneretta80/rosarium/releases) e installalo con un doppio clic, oppure da terminale:

```bash
sudo apt install ./rosarium_1.1.0_all.deb
```

Le dipendenze (GTK 4 e PyGObject) vengono installate in automatico. Per creare il pacchetto dai sorgenti: `./crea_deb.sh` (il file finisce in `dist/`).

### Dai sorgenti

Servono Python 3, GTK 4 e PyGObject. Su Debian/Ubuntu:

```bash
sudo apt install python3-gi gir1.2-gtk-4.0
```

Poi scarica l'app e avviala:

```bash
git clone https://github.com/Beneretta80/rosarium.git
cd rosarium
python3 rosario.py
```

Per aggiungerla al menu delle applicazioni (solo per il tuo utente):

```bash
./installa.sh
```

Per rimuoverla: `./installa.sh --rimuovi`.

### Flatpak

```bash
flatpak-builder --user --install --force-clean build-dir io.github.beneretta80.rosarium.yml
flatpak run io.github.beneretta80.rosarium
```

## Struttura

| File | Contenuto |
|---|---|
| `rosario.py` | interfaccia e sequenza dei grani di ogni preghiera |
| `rosario_data.py` | testi delle preghiere (italiano e latino) e dei misteri |
| `images/` | immagini sacre e icona |

Per correggere o aggiungere una preghiera basta modificare `rosario_data.py`. Le segnalazioni e i contributi sono benvenuti nelle [Issues](https://github.com/Beneretta80/rosarium/issues).

## Licenza

Il codice è software libero, distribuito con licenza **GNU GPL v3 o successiva** (vedi [LICENSE](LICENSE)).

I testi delle preghiere sono quelli tradizionali della Chiesa cattolica. Le immagini sono riproduzioni di dipinti di arte sacra (tra cui la *Madonna del Rosario* di Caravaggio, 1607) in pubblico dominio; se ritieni che una di esse sia coperta da diritti, apri una issue e verrà rimossa.
