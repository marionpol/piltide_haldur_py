"""Hulgipiltide haldur (alfa): pildi töötlemise moodul (OOP-versioon).
 
Tähtaeg: 2026-11-11
Projekti teema: kausta piltide hulgitöötlus (suuruse muutmine ja
mustvalgeks tegemine).
Autorid: Marion Poljakov, Loora Maria Pavlov
Kasutatud allikad:
    - Pillow dokumentatsioon: https://pillow.readthedocs.io/
"""
 
import os
 
from PIL import Image
 
MAKS_LAIUS = 800
PILDI_LOPUD = (".png", ".jpg", ".jpeg")
 
 
class PildiTootleja:
    """Töötleb pilte vastavalt klassi loomisel antud seadetele.
 
    Alfas on toetatud kaks tegevust: laiuse vähendamine ja
    mustvalgeks tegemine.
    """
 
    def __init__(self, laius=None, halltoonid=False):
        """Salvestab töötluse seaded.
 
        laius: suurim lubatud laius pikslites (None = suurust ei muudeta).
        halltoonid: True, kui pildid tuleb teha mustvalgeks.
        """
        self.laius = laius
        self.halltoonid = halltoonid
 
    def muuda_suurust(self, pilt):
        """Vähendab pilti nii, et laius ei ületa seadetes antud laiust.
 
        Proportsioon säilib. Kui pilt on juba piisavalt kitsas,
        tagastatakse see muutmata kujul.
        """
        if pilt.width <= self.laius:
            return pilt
        uus_korgus = int(pilt.height * self.laius / pilt.width)
        return pilt.resize((self.laius, uus_korgus))
 
    @staticmethod
    def mustvalgeks(pilt):
        """Tagastab pildi mustvalgena."""
        return pilt.convert("L")
 
    def tootle_pilt(self, pilt):
        """Töötleb ühe pildi seadete järgi: suurus, seejärel mustvalge."""
        if self.laius:
            pilt = self.muuda_suurust(pilt)
        if self.halltoonid:
            pilt = self.mustvalgeks(pilt)
        return pilt
 
    def tootle_kaust(self, sisend_kaust, valjund_kaust):
        """Töötleb sisendkausta kõik pildid ja salvestab need väljundkausta.
 
        Vigased failid jäetakse vahele ja nende nimi prinditakse terminali.
        Tagastab töödeldud piltide arvu.
        """
        os.makedirs(valjund_kaust, exist_ok=True)
        toodeldud = 0
 
        for failinimi in os.listdir(sisend_kaust):
            if not failinimi.lower().endswith(PILDI_LOPUD):
                continue
            try:
                pilt = Image.open(os.path.join(sisend_kaust, failinimi))
                pilt = self.tootle_pilt(pilt)
                if failinimi.lower().endswith((".jpg", ".jpeg")):
                    # JPEG ei toeta läbipaistvust
                    if pilt.mode not in ("RGB", "L"):
                        pilt = pilt.convert("RGB")
                pilt.save(os.path.join(valjund_kaust, failinimi))
                toodeldud += 1
            except Exception as viga:
                print(f"Jäi vahele: {failinimi} ({viga})")
 
        return toodeldud
 
 
def tootle_kaust(
    sisend_kaust,
    valjund_kaust,
    laius=None,
    korgus=None,
    vesimark=None,
    halltoonid=False,
):
    """Mugav funktsioon kasutajaliidese jaoks.
 
    Alfas kasutatakse ainult laiust ja halltoone, parameetrid korgus ja
    vesimark on olemas ainult selleks, et sobida kasutajaliidesega.
    Tagastab töödeldud piltide arvu.
    """
    tootleja = PildiTootleja(laius, halltoonid)
    return tootleja.tootle_kaust(sisend_kaust, valjund_kaust)
 
 
def main():
    """Testib töötlemist ühe pildiga (pane oma pildi nimi)."""
    tootleja = PildiTootleja(laius=MAKS_LAIUS, halltoonid=True)
    pilt = Image.open("test.jpg")
    tootleja.tootle_pilt(pilt).save("test_valmis.jpg")
 
 
if __name__ == "__main__":
    main()
 