"""Hulgipiltide haldur (beeta): pildi töötlemise moodul (OOP-versioon).
 
Tähtaeg: 2026-11-11
Projekti teema: kausta piltide hulgitöötlus (mõõtmete muutmine,
mustvalgeks tegemine ja vesimärgi lisamine).
Autorid: Marion Poljakov, Loora Maria Pavlov
Kasutatud allikad:
    - Pillow dokumentatsioon: https://pillow.readthedocs.io/
"""
 
import os
 
from PIL import Image, ImageDraw, ImageFont
 
PILDI_LOPUD = (".png", ".jpg", ".jpeg")
FONT_FAIL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DejaVuSans.ttf")
 
class PildiTootleja:
    """Töötleb pilte vastavalt klassi loomisel antud seadetele.
 
    Seaded (mõõtmed, vesimärk, halltoonid) antakse üks kord konstruktoris,
    seejärel saab sama objektiga töödelda nii üksikuid pilte kui ka
    terveid kaustu.
    """
 
    def __init__(self, laius=None, korgus=None, vesimark=None, halltoonid=False):
        """Salvestab töötluse seaded.
 
        Seadistamata (None või False) tegevused jäetakse töötlemisel vahele.
        """
        self.laius = laius
        self.korgus = korgus
        self.vesimark = vesimark
        self.halltoonid = halltoonid
 
    def arvuta_mootmed(self, pildi_laius, pildi_korgus):
        """Tagastab pildi uued mõõtmed (laius, kõrgus) seadete järgi.
 
        Kui antud on ainult üks mõõde, arvutatakse teine nii, et
        proportsioon säilib. Kui antud on mõlemad, kasutatakse täpselt
        neid väärtusi. Kui kumbagi pole, jäävad mõõtmed samaks.
        """
        if self.laius and self.korgus:
            return self.laius, self.korgus
        if self.laius:
            return self.laius, max(1, round(pildi_korgus * self.laius / pildi_laius))
        if self.korgus:
            return max(1, round(pildi_laius * self.korgus / pildi_korgus)), self.korgus
        return pildi_laius, pildi_korgus
 
    def muuda_mootmeid(self, pilt):
        """Muudab pildi mõõtmed seadete järgi (vt arvuta_mootmed)."""
        uued_mootmed = self.arvuta_mootmed(pilt.width, pilt.height)
        if uued_mootmed == pilt.size:
            return pilt
        return pilt.resize(uued_mootmed)
 
    @staticmethod
    def mustvalgeks(pilt):
        """Tagastab pildi mustvalgena."""
        return pilt.convert("L")
 
    @staticmethod
    def _vota_font(suurus):
        """Tagastab vesimärgi fondi antud suuruses.
 
        Kasutab projekti kaustas olevat DejaVuSans.ttf faili, mis toetab
        täpitähti. Kui faili pole, kasutatakse Pillow vaikefonti.
        """
        try:
            return ImageFont.truetype(FONT_FAIL, suurus)
        except OSError:
            return ImageFont.load_default()
 
    def lisa_vesimark(self, pilt):
        """Lisab pildi alumisse paremasse nurka poolläbipaistva vesimärgi.
 
        Fondi suurus sõltub pildi laiusest. Tagastab uue pildi samas
        värvirežiimis (RGB või L), muud režiimid jäävad RGBA-ks.
        """
        algne_rezhiim = pilt.mode
        alus = pilt.convert("RGBA")
        kiht = Image.new("RGBA", alus.size, (255, 255, 255, 0))
        joonis = ImageDraw.Draw(kiht)
 
        suurus = max(14, alus.width // 20)
        font = self._vota_font(suurus)
        kontuur = max(2, suurus // 10)
        kast = joonis.textbbox(
            (0, 0), self.vesimark, font=font, stroke_width=kontuur
        )
        teksti_laius = kast[2] - kast[0]
        teksti_korgus = kast[3] - kast[1]
        veeris = max(8, alus.width // 50)
 
        x = max(0, alus.width - teksti_laius - veeris) - kast[0]
        y = max(0, alus.height - teksti_korgus - veeris) - kast[1]
        joonis.text(
            (x, y),
            self.vesimark,
            font=font,
            fill=(255, 255, 255, 230),
            stroke_width=kontuur,
            stroke_fill=(0, 0, 0, 200),
        )
 
        tulemus = Image.alpha_composite(alus, kiht)
        if algne_rezhiim in ("RGB", "L"):
            return tulemus.convert(algne_rezhiim)
        return tulemus
 
    def tootle_pilt(self, pilt):
        """Töötleb ühe pildi seadete järgi.
 
        Järjekord: mõõtmete muutmine, vesimärk, mustvalgeks tegemine.
        """
        if self.laius or self.korgus:
            pilt = self.muuda_mootmeid(pilt)
        if self.vesimark:
            pilt = self.lisa_vesimark(pilt)
        if self.halltoonid:
            pilt = self.mustvalgeks(pilt)
        return pilt
 
    def tootle_kaust(self, sisend_kaust, valjund_kaust):
        """Töötleb sisendkausta kõik pildid ja salvestab need väljundkausta.
 
        Vigased failid jäetakse vahele ja nende nimi prinditakse terminali.
        Sisend- ja väljundkaust ei tohi olla samad, et originaale mitte
        üle kirjutada. Tagastab töödeldud piltide arvu.
        """
        if os.path.abspath(sisend_kaust) == os.path.abspath(valjund_kaust):
            raise ValueError(
                "Sisend- ja väljundkaust ei tohi olla samad, "
                "muidu kirjutatakse originaalpildid üle."
            )
 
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
 
    Loob PildiTootleja objekti antud seadetega ja töötleb kausta.
    Tagastab töödeldud piltide arvu.
    """
    tootleja = PildiTootleja(laius, korgus, vesimark, halltoonid)
    return tootleja.tootle_kaust(sisend_kaust, valjund_kaust)
 
 
def main():
    """Testib töötlemist ühe pildiga (pane oma pildi nimi)."""
    tootleja = PildiTootleja(laius=800, vesimark="Test", halltoonid=True)
    pilt = Image.open("test.jpg")
    tootleja.tootle_pilt(pilt).save("test_valmis.jpg")
 
 
if __name__ == "__main__":
    main()
 