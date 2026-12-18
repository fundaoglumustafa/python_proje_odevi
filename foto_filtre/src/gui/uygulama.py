import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk

# Kendi filtre modül yoluna göre ayarla (örnek: from src import filtreler as F)
from src.core import islemler as F


class Uygulama:
    def __init__(self, kok: tk.Tk) -> None:
        self.kok = kok
        self.kok.title("Mini Foto Filtre")

        self.orijinal = None
        self.dizi = None
        self.taban = None
        self.tk_resim = None

        # Üst/alt kontrol çerçeveleri
        ust_cerceve = tk.Frame(kok)
        ust_cerceve.pack(pady=6)

        orta_cerceve = tk.Frame(kok)
        orta_cerceve.pack(pady=4)

        alt_cerceve = tk.Frame(kok)
        alt_cerceve.pack(pady=6)

        # Resim alanı
        self.resim_etiketi = tk.Label(kok)
        self.resim_etiketi.pack(padx=10, pady=10)

        # Dosya ve geometrik işlemler
        self._buton_cubugu(
            ust_cerceve,
            [
                ("📂 Aç", self.ac),
                ("↩ Sıfırla", self.sifirla),
                ("↻ Döndür", lambda: self.uygula(F.dondur)),
                ("⇄ Aynala", lambda: self.uygula(F.aynala)),
                ("💾 Kaydet", self.kaydet),
            ],
        )

        # Renk ve filtre butonları
        self._buton_cubugu(
            orta_cerceve,
            [
                ("Gri", lambda: self.uygula(F.gri)),
                ("Parlak +", lambda: self.uygula(lambda d: F.parlaklik(d, 40))),
                ("Negatif", lambda: self.uygula(F.negatif)),
                ("Eşikle", lambda: self.uygula(lambda d: F.esik(d, 128))),
                ("Sepya", lambda: self.uygula(F.sepya)),
                ("Bulanık", lambda: self.uygula(lambda d: F.bulanik(d, 3))),
                ("Kenar", lambda: self.uygula(F.kenar)),
                ("Keskinleştir", lambda: self.uygula(F.keskinlestir)),
            ],
        )

        # Parlaklık kaydırıcısı ve filigran/damga alanı
        self.kaydirici = tk.Scale(
            alt_cerceve,
            from_=-100,
            to=100,
            orient="horizontal",
            label="Parlaklık",
            command=self.kaydir,
        )
        self.kaydirici.pack(side="left", padx=6)

        self.damga_metni = tk.Entry(alt_cerceve, width=20)
        self.damga_metni.insert(0, "@ Adınız")
        self.damga_metni.pack(side="left", padx=4)

        tk.Button(alt_cerceve, text="Damgala", command=self.damgala).pack(
            side="left", padx=4
        )

    def _buton_cubugu(self, cerceve: tk.Frame, dugmeler: list) -> None:
        for metin, komut in dugmeler:
            tk.Button(cerceve, text=metin, command=komut).pack(side="left", padx=3)

    def goster(self) -> None:
        if self.dizi is None:
            return
        im = Image.fromarray(self.dizi)  # numpy -> PIL
        self.tk_resim = ImageTk.PhotoImage(im)
        self.resim_etiketi.config(image=self.tk_resim)

    def uygula(self, fn) -> None:
        if self.dizi is None:
            return
        self.dizi = fn(self.dizi)
        self.taban = self.dizi.copy()
        self.goster()

    def kaydir(self, deger: str) -> None:
        if self.taban is None:
            return
        self.dizi = F.parlaklik(self.taban, int(deger))
        self.goster()

    def damgala(self) -> None:
        if self.dizi is None:
            return
        metin = self.damga_metni.get()
        self.dizi = F.damga(self.dizi, metin)
        self.taban = self.dizi.copy()
        self.goster()

    def ac(self) -> None:
        yol = filedialog.askopenfilename(
            filetypes=[("Görsel Dosyaları", "*.png *.jpg *.jpeg *.bmp")]
        )
        if yol:
            self.orijinal = F.yukle(yol)
            self.dizi = self.orijinal.copy()
            self.taban = self.orijinal.copy()
            self.kaydirici.set(0)
            self.goster()

    def sifirla(self) -> None:
        if self.orijinal is None:
            return
        self.dizi = self.orijinal.copy()
        self.taban = self.orijinal.copy()
        self.kaydirici.set(0)
        self.goster()

    def kaydet(self) -> None:
        if self.dizi is None:
            return
        yol = filedialog.asksaveasfilename(defaultextension=".png")
        if yol:
            F.kaydet(self.dizi, yol)


def calistir() -> None:
    kok = tk.Tk()
    Uygulama(kok)
    kok.mainloop()