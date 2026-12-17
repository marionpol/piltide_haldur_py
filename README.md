# Piltide haldur

Lihtne piltide hulgitöötluse programm, mis kasutab Pythoni Pillow teeki ja
Tkinteri graafilist kasutajaliidest. Hetkel on beeta versioon.

## Mida beetaversioon teeb

- avab akna, kus saab valida sisend- ja väljundkausta;
- töötleb sisendkausta kõik `.png`, `.jpg` ja `.jpeg` failid;
- **muudab pildi mõõtmeid**: kui anda ainult laius või ainult kõrgus,
  säilivad proportsioonid; kui anda mõlemad, kasutatakse täpselt neid
  väärtusi (pilt võib venida);
- **lisab vesimärgi**: soovitud tekst ilmub pildi alumisse paremasse nurka
  (toetab ka täpitähti õ, ä, ö, ü);
- soovi korral teeb pildid mustvalgeks (märkeruut aknas);
- **näitab eelvaadet**: sisendkausta pilte saab sirvida nuppudega
  "Eelmine" ja "Järgmine", eelvaates on näha mõõtmete muutus
  (nt `4000x3000 → 800x600 px`), vesimärk ja mustvalge pilt;
- salvestab töödeldud pildid väljundkausta samade failinimedega,
  originaale ei muudeta;
- ei lase valida sisend- ja väljundkausta samaks, et originaalid üle ei
  kirjutuks;
- jätab vigased failid vahele ja kuvab nende nimed terminalis.

## Failid

| Fail | Ülesanne |
|---|---|
| `vaade.py` | Graafiline kasutajaliides (Tkinter), programmi käivitamine |
| `haldur.py` | Piltide töötlemine (klass `PildiTootleja`) |
| `DejaVuSans.ttf` | Vesimärgi font, mis toetab täpitähti |
| `teegid.txt` | Vajalikud teegid (Pillow) |
| `test_pildid/` | Testimiseks mõeldud pildid |

## Paigaldamine

Klooni see repo:
```bash
git clone https://github.com/marionpol/piltide_haldur_py.git
```

Oma terminalis või PowerShellis liigu kausta `piltide_haldur_py` ning
käivita järgnev.

macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
python3 -m pip install -r teegid.txt
```

Windows (PowerShell):
```powershell
python -m venv venv
venv\Scripts\activate
python -m pip install -r teegid.txt
```

Mis need teevad?

Esimene ja teine käsk loovad projekti oma Pythoni keskkonna, kuhu saab
lisada projekti põhiste teekide versioone.

Kolmas käsk lisab teegid koos versioonidega, mis on `teegid.txt` failis.

Uues terminalis tuleb enne käivitamist keskkond uuesti aktiveerida
(`source venv/bin/activate` või `venv\Scripts\activate`).

### Vesimärgi font

Vesimärgi täpitähtede jaoks peab `haldur.py` kõrval olema fail
`DejaVuSans.ttf` (vaba litsentsiga font, saab alla laadida aadressilt
[dejavu-fonts.github.io](https://dejavu-fonts.github.io/)). Kui seda pole,
kasutatakse Pillow vaikefonti ja täpitähed võivad vesimärgil kastidena
kuvada.

## Kasutamine

Käivita programm projekti kaustast terminalist:

```bash
python vaade.py
```
või kui esimene ei tööta

```bash
python3 vaade.py
```

1. Vali **Sisendkaust** nupuga "Vali..." (näiteks `test_pildid`). Väljundkaustaks
   pakutakse automaatselt selle alamkausta `toodeldud`, soovi korral saab seda
   muuta.
2. Sirvi eelvaates pilte ja kohanda seadeid: laius, kõrgus, vesimärgi tekst,
   halltoonid. Eelvaade uueneb kohe kui tippimine on lõpetatud.
3. Vajuta **Töötle pildid**.
4. Töödeldud pildid ilmuvad väljundkausta (kui pole kausta muudetud siis vaike valikuks on sama kaust, kus algselt pildid olid, aga tekib lihtsalt alam kaust `töödeldud`).

### Ainult halduri testimine

Projekti kausta tuleb panna pilt nimega `test.jpg`:

```bash
python haldur.py
```

Tulemus salvestatakse faili `test_valmis.jpg`.

Versioon peab olema 8.6 või uuem.

## Beeta piirangud

- edenemisriba ei näita tegelikku edenemist, see hüppab töötluse alguses
  ja lõpus;
- suure kausta puhul võib aken töötlemise ajal hanguda;
- eelvaates on vesimärk samas proportsioonis, aga mitte täpselt samas
  pikslisuuruses nagu lõpptulemuses;
- mõõtmete muutmine võib pilti ka suurendada;
- alamkaustu ei töödelda.

## Tuleviku plaanid

1. Kärpimine
2. Alamkaustade töötlemine
3. Uued failiformaadid ja/või zip failide kasutus
4. Veel midagi huvitavat?

## Test_pildid kaust
Kasutusel on pildid www.unsplash.com leheküljelt, kust on võimalik kasutada tasuta pilte, mis ei nõua litsentse.
Pildi nimetused on jäetud originaalidena.

## Autorid

Marion Poljakov ja Loora Maria Pavlov
