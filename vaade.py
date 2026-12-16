"""
Projekti teema: Bulk Image Resizer & Editor (Piltide haldur)
Autorid: Loora Maria Pavlov ja Marion Poljakov
Kirjeldus: Graafiline aken (Tkinter), kus kasutaja saab valida oma
           piltide kausta, pilte eelvaates sirvida ning need korraga
           väiksemaks teha, mustvalgeks muuta või vesimärgi lisada.
Kasutatud allikad: Python Tkinter dokumentatsioon, Pillow (PIL) dokumentatsioon.
"""

import ctypes
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk

from haldur import PILDI_LOPUD, PildiTootleja, tootle_kaust
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

EELVAADE_MAX_LAIUS = 290
EELVAADE_MAX_KORGUS = 295
VAHEMALU_MAHT = 30
EELVAATE_VIIVITUS_MS = 200

class PildihaldurGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Piltide haldur")
        self.root.geometry("1020x670")
        self.root.resizable(False, False)
        self.root.configure(bg="#F4F6F4")

        self.sisend_kaust = tk.StringVar()
        self.valjund_kaust = tk.StringVar()
        self.muuda_suurust_var = tk.BooleanVar(value=True)
        self.laius_var = tk.StringVar(value="800")
        self.korgus_var = tk.StringVar(value="")
        self.vesimark_var = tk.StringVar(value="")
        self.halltoonid_var = tk.BooleanVar(value=False)

        self.pildi_failid = []
        self.praegune_indeks = 0
        self.eelvaate_pilt = None
        self.eelvaate_vahemalu = {}
        self.eelvaate_ajastus = None

        self._seadista_stiilid()
        self._loo_kasutajaliides()

        # Eelvaade uueneb alles siis, kui trükkimine on korraks peatunud
        for muutuja in (self.vesimark_var, self.laius_var, self.korgus_var):
            muutuja.trace_add("write", lambda *_: self._ajasta_eelvaade())

    def _seadista_stiilid(self):
        stiil = ttk.Style()
        stiil.theme_use("clam")

        taust = "#F4F6F4"
        kaart = "#FFFFFF"
        salvei = "#6B8477"
        salvei_hover = "#5A7165"
        tekst = "#242E29"
        hele_tekst = "#6E7A74"
        nupp_hele = "#E8EDE9"
        nupp_hele_hover = "#DAE2DC"

        stiil.configure("TFrame", background=taust)
        stiil.configure(
            "Pealkiri.TLabel",
            background=taust,
            foreground=tekst,
            font=("Segoe UI", 17, "bold"),
        )
        stiil.configure(
            "Alapealkiri.TLabel",
            background=taust,
            foreground=hele_tekst,
            font=("Segoe UI", 9),
        )
        stiil.configure(
            "Loendur.TLabel",
            background="#E8EDE9",
            foreground=salvei,
            font=("Segoe UI", 9, "bold"),
            padding=(10, 4),
        )
        stiil.configure(
            "Sektsioon.TLabel",
            background=kaart,
            foreground=salvei,
            font=("Segoe UI", 9, "bold"),
        )
        stiil.configure(
            "Kaart.TLabel",
            background=kaart,
            foreground=tekst,
            font=("Segoe UI", 9),
        )
        stiil.configure(
            "Info.TLabel",
            background=kaart,
            foreground=hele_tekst,
            font=("Segoe UI", 8, "italic"),
        )
        stiil.configure(
            "Olek.TLabel",
            background=taust,
            foreground=hele_tekst,
            font=("Segoe UI", 9, "italic"),
        )
        stiil.configure(
            "Kaart.TCheckbutton",
            background=kaart,
            foreground=tekst,
            font=("Segoe UI", 9),
        )
        stiil.map("Kaart.TCheckbutton", background=[("active", kaart)])
        stiil.configure(
            "Vali.TButton",
            background=nupp_hele,
            foreground=tekst,
            font=("Segoe UI", 9),
            padding=(12, 4),
            borderwidth=0,
        )
        stiil.map("Vali.TButton", background=[("active", nupp_hele_hover)])
        stiil.configure(
            "Nool.TButton",
            background=nupp_hele,
            foreground=tekst,
            font=("Segoe UI", 8, "bold"),
            padding=(8, 3),
            borderwidth=0,
        )
        stiil.map("Nool.TButton", background=[("active", nupp_hele_hover)])
        stiil.configure(
            "Kaivita.TButton",
            background=salvei,
            foreground="#FFFFFF",
            font=("Segoe UI", 10, "bold"),
            padding=(14, 10),
            borderwidth=0,
        )
        stiil.map("Kaivita.TButton", background=[("active", salvei_hover)])
        stiil.configure(
            "Salvei.Horizontal.TProgressbar",
            troughcolor="#E8EDE9",
            background=salvei,
            thickness=5,
            borderwidth=0,
        )

    def _loo_kasutajaliides(self):
        peamine = ttk.Frame(self.root, padding=24)
        peamine.pack(fill="both", expand=True)

        pais = ttk.Frame(peamine)
        pais.pack(fill="x", pady=(0, 18))

        pais_vasak = ttk.Frame(pais)
        pais_vasak.pack(side="left")

        ttk.Label(
            pais_vasak, text="Piltide haldur", style="Pealkiri.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            pais_vasak,
            text="Vali kaust ja kohanda piltide mõõtmeid, vesimärki või värvitoone",
            style="Alapealkiri.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        self.loendur_silt = ttk.Label(
            pais, text="0 pilti valitud", style="Loendur.TLabel"
        )
        self.loendur_silt.pack(side="right", anchor="center")

        sisu = ttk.Frame(peamine)
        sisu.pack(fill="both", expand=True)

        vasak = ttk.Frame(sisu)
        vasak.grid(row=0, column=0, sticky="nw")

        kaustad_kaart = tk.Frame(
            vasak,
            bg="#FFFFFF",
            padx=18,
            pady=15,
            highlightthickness=0,
        )
        kaustad_kaart.pack(fill="x", pady=(0, 14))

        ttk.Label(
            kaustad_kaart, text="Kaustade valik", style="Sektsioon.TLabel"
        ).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 8))

        ttk.Label(
            kaustad_kaart, text="Sisendkaust:", style="Kaart.TLabel"
        ).grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(
            kaustad_kaart, textvariable=self.sisend_kaust, width=32, font=("Segoe UI", 9)
        ).grid(row=1, column=1, padx=10, pady=4)
        ttk.Button(
            kaustad_kaart,
            text="Vali...",
            style="Vali.TButton",
            command=self._vali_sisend,
        ).grid(row=1, column=2, pady=4)

        ttk.Label(
            kaustad_kaart, text="Väljundkaust:", style="Kaart.TLabel"
        ).grid(row=2, column=0, sticky="w", pady=4)
        ttk.Entry(
            kaustad_kaart, textvariable=self.valjund_kaust, width=32, font=("Segoe UI", 9)
        ).grid(row=2, column=1, padx=10, pady=4)
        ttk.Button(
            kaustad_kaart,
            text="Vali...",
            style="Vali.TButton",
            command=self._vali_valjund,
        ).grid(row=2, column=2, pady=4)

        seaded_kaart = tk.Frame(
            vasak,
            bg="#FFFFFF",
            padx=18,
            pady=15,
            highlightthickness=0,
        )
        seaded_kaart.pack(fill="x")

        ttk.Label(
            seaded_kaart, text="Töötluse seaded", style="Sektsioon.TLabel"
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 8))

        ttk.Checkbutton(
            seaded_kaart,
            text="Muuda pildi mõõtmeid (px)",
            style="Kaart.TCheckbutton",
            variable=self.muuda_suurust_var,
            command=self._lulita_mootmed,
        ).grid(row=1, column=0, columnspan=4, sticky="w", pady=(0, 6))

        ttk.Label(
            seaded_kaart, text="Laius (px):", style="Kaart.TLabel"
        ).grid(row=2, column=0, sticky="w", pady=4)
        self.laius_entry = ttk.Entry(
            seaded_kaart, textvariable=self.laius_var, width=10, font=("Segoe UI", 9)
        )
        self.laius_entry.grid(row=2, column=1, sticky="w", padx=(6, 15), pady=4)

        ttk.Label(
            seaded_kaart, text="Kõrgus (px):", style="Kaart.TLabel"
        ).grid(row=2, column=2, sticky="w", pady=4)
        self.korgus_entry = ttk.Entry(
            seaded_kaart, textvariable=self.korgus_var, width=10, font=("Segoe UI", 9)
        )
        self.korgus_entry.grid(row=2, column=3, sticky="w", padx=6, pady=4)

        ttk.Label(
            seaded_kaart,
            text="Jäta kõrgus tühjaks, et säilitada pildi proportsioonid.",
            style="Info.TLabel",
        ).grid(row=3, column=0, columnspan=4, sticky="w", pady=(0, 8))

        ttk.Label(
            seaded_kaart, text="Vesimärgi tekst:", style="Kaart.TLabel"
        ).grid(row=4, column=0, sticky="w", pady=4)
        ttk.Entry(
            seaded_kaart, textvariable=self.vesimark_var, width=32, font=("Segoe UI", 9)
        ).grid(row=4, column=1, columnspan=3, sticky="w", padx=6, pady=4)

        ttk.Checkbutton(
            seaded_kaart,
            text="Teisenda pildid mustvalgeks (halltoonid)",
            style="Kaart.TCheckbutton",
            variable=self.halltoonid_var,
            command=self._kuva_praegune_pilt,
        ).grid(row=5, column=0, columnspan=4, sticky="w", pady=(8, 2))

        ttk.Button(
            vasak,
            text="Töötle pildid",
            style="Kaivita.TButton",
            command=self._kaivita_tootlus,
        ).pack(fill="x", pady=(14, 8))

        self.edenemisriba = ttk.Progressbar(
            vasak,
            style="Salvei.Horizontal.TProgressbar",
            mode="determinate",
            maximum=100,
        )
        self.edenemisriba.pack(fill="x", pady=(0, 6))

        self.olek_label = ttk.Label(
            vasak,
            text="Olek: Valmis töötlemiseks.",
            style="Olek.TLabel",
        )
        self.olek_label.pack(anchor="w")

        eelvaade_kaart = tk.Frame(
            sisu,
            bg="#FFFFFF",
            width=340,
            height=485,
            padx=18,
            pady=15,
            highlightthickness=0,
        )
        eelvaade_kaart.grid(row=0, column=1, sticky="nw", padx=(24, 0))
        eelvaade_kaart.pack_propagate(False)

        ttk.Label(
            eelvaade_kaart, text="Pildi eelvaade", style="Sektsioon.TLabel"
        ).pack(anchor="w", pady=(0, 10))

        pildi_kast = tk.Frame(
            eelvaade_kaart,
            bg="#F4F6F4",
            width=304,
            height=310,
        )
        pildi_kast.pack(pady=(2, 8))
        pildi_kast.pack_propagate(False)

        self.eelvaade_label = tk.Label(
            pildi_kast,
            text="Vali sisendkaust,\net näha pilte",
            bg="#F4F6F4",
            fg="#6E7A74",
            font=("Segoe UI", 9, "italic"),
            justify="center",
        )
        self.eelvaade_label.pack(expand=True)

        self.faili_info_label = ttk.Label(
            eelvaade_kaart, text="", style="Info.TLabel"
        )
        self.faili_info_label.pack(pady=(0, 8))

        nupu_riba = tk.Frame(eelvaade_kaart, bg="#FFFFFF")
        nupu_riba.pack(fill="x", side="bottom")

        ttk.Button(
            nupu_riba,
            text="< Eelmine",
            style="Nool.TButton",
            command=self._eelmine_pilt,
        ).pack(side="left")

        self.indeks_silt = ttk.Label(
            nupu_riba, text="0 / 0", style="Kaart.TLabel"
        )
        self.indeks_silt.pack(side="left", expand=True)

        ttk.Button(
            nupu_riba,
            text="Järgmine >",
            style="Nool.TButton",
            command=self._jargmine_pilt,
        ).pack(side="right")

    def _lulita_mootmed(self):
        olek = "normal" if self.muuda_suurust_var.get() else "disabled"
        self.laius_entry.config(state=olek)
        self.korgus_entry.config(state=olek)
        self._kuva_praegune_pilt()

    @staticmethod
    def _loe_arv(muutuja):
        """Tagastab positiivse täisarvu või None (vigane sisend trükkimise ajal)."""
        try:
            arv = int(muutuja.get())
        except (ValueError, tk.TclError):
            return None
        return arv if arv > 0 else None

    def _loe_eelvaate_mootmed(self):
        """Loeb laiuse ja kõrguse väljad eelvaate jaoks ilma veateateta."""
        if not self.muuda_suurust_var.get():
            return None, None
        return self._loe_arv(self.laius_var), self._loe_arv(self.korgus_var)

    def _ajasta_eelvaade(self):
        """Uuendab eelvaadet alles siis, kui trükkimine on korraks peatunud."""
        if self.eelvaate_ajastus is not None:
            self.root.after_cancel(self.eelvaate_ajastus)
        self.eelvaate_ajastus = self.root.after(
            EELVAATE_VIIVITUS_MS, self._kuva_praegune_pilt
        )

    def _lae_vaikepilt(self, tee):
        """Tagastab (vähendatud pilt, algne laius, algne kõrgus).

        Vähendatud koopia tehakse iga pildi kohta ainult üks kord ja
        hoitakse vahemälus, nii et eelvaate uuendamine ei loe suurt
        originaalfaili uuesti. Vahemällu mahub piiratud arv pilte.
        """
        if tee not in self.eelvaate_vahemalu:
            pilt = Image.open(tee)
            laius, korgus = pilt.size
            pilt.thumbnail((600, 600))
            if len(self.eelvaate_vahemalu) >= VAHEMALU_MAHT:
                vanim = next(iter(self.eelvaate_vahemalu))
                del self.eelvaate_vahemalu[vanim]
            self.eelvaate_vahemalu[tee] = (pilt, laius, korgus)
        return self.eelvaate_vahemalu[tee]

    def _lae_kausta_pildid(self, kaust):
        try:
            self.pildi_failid = [
                os.path.join(kaust, f)
                for f in os.listdir(kaust)
                if f.lower().endswith(PILDI_LOPUD)
            ]
            self.eelvaate_vahemalu = {}
            self.praegune_indeks = 0
            self.loendur_silt.config(text=f"{len(self.pildi_failid)} pilti valitud")
            self._kuva_praegune_pilt()
        except Exception:
            self.pildi_failid = []
            self.eelvaade_label.config(image="", text="Viga kausta lugemisel.")

    def _kuva_praegune_pilt(self):
        self.eelvaate_ajastus = None

        if not self.pildi_failid:
            self.eelvaade_label.config(
                image="", text="Kaustas ei leitud\nsobivaid pilte."
            )
            self.faili_info_label.config(text="")
            self.indeks_silt.config(text="0 / 0")
            return

        tee = self.pildi_failid[self.praegune_indeks]
        nimi = os.path.basename(tee)
        try:
            vaike_pilt, orig_laius, orig_korgus = self._lae_vaikepilt(tee)

            laius, korgus = self._loe_eelvaate_mootmed()
            uus_laius, uus_korgus = PildiTootleja(
                laius=laius, korgus=korgus
            ).arvuta_mootmed(orig_laius, orig_korgus)

            # Sobita uus suurus eelvaate kasti (väiksemaks, mitte suuremaks)
            skaala = min(
                1, EELVAADE_MAX_LAIUS / uus_laius, EELVAADE_MAX_KORGUS / uus_korgus
            )
            pilt = vaike_pilt.resize(
                (
                    max(1, round(uus_laius * skaala)),
                    max(1, round(uus_korgus * skaala)),
                )
            )

            tootleja = PildiTootleja(
                vesimark=self.vesimark_var.get().strip() or None,
                halltoonid=self.halltoonid_var.get(),
            )
            pilt = tootleja.tootle_pilt(pilt)
            self.eelvaate_pilt = ImageTk.PhotoImage(pilt)

            self.eelvaade_label.config(image=self.eelvaate_pilt, text="")
            kuvatav = nimi[:20] + "..." if len(nimi) > 23 else nimi
            if (uus_laius, uus_korgus) != (orig_laius, orig_korgus):
                mootmed = f"{orig_laius}x{orig_korgus} → {uus_laius}x{uus_korgus} px"
            else:
                mootmed = f"{orig_laius}x{orig_korgus} px"
            self.faili_info_label.config(text=f"{kuvatav}\n{mootmed}")
            self.indeks_silt.config(
                text=f"{self.praegune_indeks + 1} / {len(self.pildi_failid)}"
            )
        except Exception:
            self.eelvaade_label.config(image="", text="Vigane pildifail.")

    def _eelmine_pilt(self):
        if self.pildi_failid:
            self.praegune_indeks = (self.praegune_indeks - 1) % len(self.pildi_failid)
            self._kuva_praegune_pilt()

    def _jargmine_pilt(self):
        if self.pildi_failid:
            self.praegune_indeks = (self.praegune_indeks + 1) % len(self.pildi_failid)
            self._kuva_praegune_pilt()

    def _vali_sisend(self):
        kaust = filedialog.askdirectory(title="Vali piltide kaust")
        if kaust:
            self.sisend_kaust.set(kaust)
            if not self.valjund_kaust.get():
                self.valjund_kaust.set(os.path.join(kaust, "toodeldud"))
            self._lae_kausta_pildid(kaust)

    def _vali_valjund(self):
        kaust = filedialog.askdirectory(title="Vali väljundkaust")
        if kaust:
            self.valjund_kaust.set(kaust)

    def _kaivita_tootlus(self):
        s_kaust = self.sisend_kaust.get()
        v_kaust = self.valjund_kaust.get()

        if not s_kaust or not os.path.exists(s_kaust):
            messagebox.showerror("Viga", "Palun vali kehtiv sisendkaust!")
            return

        if not v_kaust:
            messagebox.showerror("Viga", "Palun määratle väljundkaust!")
            return

        laius = None
        korgus = None
        if self.muuda_suurust_var.get():
            if self.laius_var.get().strip():
                try:
                    laius = int(self.laius_var.get())
                    if laius <= 0:
                        raise ValueError
                except ValueError:
                    messagebox.showerror(
                        "Viga", "Laius peab olema positiivne täisarv!"
                    )
                    return

            if self.korgus_var.get().strip():
                try:
                    korgus = int(self.korgus_var.get())
                    if korgus <= 0:
                        raise ValueError
                except ValueError:
                    messagebox.showerror(
                        "Viga", "Kõrgus peab olema positiivne täisarv!"
                    )
                    return

        vesimark = self.vesimark_var.get().strip() or None
        halltoonid = self.halltoonid_var.get()

        self.edenemisriba["value"] = 25
        self.olek_label.config(text="Olek: Töötlen pilte...:)")
        self.root.update_idletasks()

        try:
            arv = tootle_kaust(
                sisend_kaust=s_kaust,
                valjund_kaust=v_kaust,
                laius=laius,
                korgus=korgus,
                vesimark=vesimark,
                halltoonid=halltoonid,
            )
            self.edenemisriba["value"] = 100
            self.olek_label.config(
                text=f"Olek: Valmis! Töödeldud {arv} pilti."
            )
            messagebox.showinfo(
                "Edukas!", f"Piltide töötlus lõpetatud.\nTöödeldud: {arv} pilti."
            )
            self.edenemisriba["value"] = 0
        except Exception as e:
            self.edenemisriba["value"] = 0
            self.olek_label.config(text="Olek: Töötlus ebaõnnestus.")
            messagebox.showerror(
                "Viga töötlusel", f"Tekkis tõrge: {str(e)}"
            )


def main():
    root = tk.Tk()
    app = PildihaldurGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
