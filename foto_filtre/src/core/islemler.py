import numpy as np
from PIL import Image, ImageTk, ImageDraw, ImageFilter

def yukle(yol: str) -> np.ndarray:
    """Dosyadan oku, RGB'ye çevir, numpy dizisi döndür."""
    return np.array(Image.open(yol).convert("RGB"))

def kaydet(d:np.ndarray,yol:str) -> None:
    """numpy dizisini dosyaya yaz."""
    Image.fromarray(d.astype(np.uint8)).save(yol)

def gri(d:np.ndarray) -> np.ndarray:
    """Gri tonlama. Göz yeşili en çok, maviyi en az görür;
    bu yüzden ağırlıklı ortalama: 0.299R + 0.587G + 0.114B."""
    g = 0.299 * d[:,:,0] + 0.587 * d[:,:,1] + 0.114 * d[:,:,2]
    g = g.astype(np.uint8)
    return np.stack([g,g,g],axis=2) #üç kanala kopyala (gri de RGB dir)

def parlaklik(d:np.ndarray,miktar:int) -> np.ndarray:
    """Her piksele 'miktar' ekle/çıkar. 0–255 dışına taşmayı 'clip' önler
    (yoksa 260 değeri 4'e döner = beyaz yerine siyah noktalar)."""
    sonuc = d.astype(np.int16) + miktar
    return np.clip(sonuc,0,255).astype(np.uint8)

def negatif(d:np.ndarray) -> np.ndarray:
    """Negatif: her değeri 255'ten çıkar. Siyah↔beyaz, renkler tersine döner."""
    return (255-d).astype(np.uint8)

def esik(d: np.ndarray, t: int = 128) -> np.ndarray:
    g = gri(d)[:,:,0]
    bw = np.where(g >= t,255,0).astype(np.uint8)
    return np.stack([bw,bw,bw],axis=2)

def sepya(d:np.ndarray) -> np.ndarray:
    """Sepya (eski fotoğraf tonu): her kanalı üç kanalın ağırlıklı toplamıyla
        yeniden hesapla. Bir 'renk karıştırma' örneği."""
    r,g,b =d[:,:,0],d[:,:,1],d[:,:,2]
    yr = 0.393 * r + 0.769 * g + 0.189 * b
    yg = 0.349 * r + 0.686 * g + 0.168 * b
    yb = 0.272 * r + 0.534 * g + 0.131 * b
    out = np.stack([yr,yg,yb],axis=2)
    return np.clip(out,0,255).astype(np.uint8)

def bulanik(d:np.ndarray,yaricap:float = 3) -> np.ndarray:
    """Bulanıklaştırma (Gauss). Her piksel komşularının ortalamasına kayar;
       Pillow bu matematiği bizim için yapar."""
    im = Image.fromarray(d).filter(ImageFilter.GaussianBlur(yaricap))
    return np.array(im)

def kenar(d: np.ndarray) -> np.ndarray:
    """Kenar bulma: komşu pikseller arasındaki ani değişimleri işaretler.
       Pillow'un FIND_EDGES filtresiyle; sonuç tek kanalı üçe kopyalanır."""
    im = Image.fromarray(d).convert("L").filter(ImageFilter.FIND_EDGES)
    k = np.array(im).astype(np.uint8)
    return np.stack([k,k,k],axis=2)

def damga(d: np.ndarray, metin: str = "@ Foto Filtre") -> np.ndarray:
    im = Image.fromarray(d).convert("RGBA")
    w, h = im.size

    # 1) Ayrı, tamamen şeffaf katman
    katman = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ciz = ImageDraw.Draw(katman)

    # 2) Katmana yarı saydam şerit + beyaz yazı
    serit_yukseklik = max(24, h // 12)
    ciz.rectangle([0, h - serit_yukseklik, w, h], fill=(0, 0, 0, 110))
    ciz.text((12, h - serit_yukseklik + 5), metin, fill=(255, 255, 255, 235))

    # 3) İki katmanı üst üste bindir ve RGB'ye çevir
    return np.array(Image.alpha_composite(im, katman).convert("RGB"))


def dondur(d:np.ndarray) -> np.ndarray:
    """90° saat yönünde döndür. Dikkat: TEK BİR piksel değeri bile DEĞİŞMEZ —
    sadece piksellerin YERİ değişir (satırlar sütun olur). Renk filtreleri
    değeri değiştirir, bu ise yalnızca dizilimi değiştirir. np.rot90 varsayılan
    olarak sola döndürür; k=-1 ile sağa (saat yönü) döndürürüz. .copy() ile
    diziyi yeniden bitişik (contiguous) yaparız ki Pillow sorunsuz göstersin."""
    return np.rot90(d, k=-1).copy()

def aynala(d:np.ndarray) -> np.ndarray:
    """Yatay aynalama (sağ-sol ters çevir). Döndür gibi GEOMETRİK bir işlem:
    piksel değerleri hiç değişmez, sadece her satır ters çevrilir (ilk sütun
    son sütun olur). np.fliplr tam da bunu yapar; .copy() ile dizi bitişik kalır."""
    return np.fliplr(d).copy()


def keskinlestir(d: np.ndarray) -> np.ndarray:
    """Keskinleştirme. Bulanığın TERSİ: komşu pikseller arası farkları artırır,
    böylece kenarlar/ayrıntılar daha net görünür. Zor matematiği yine Pillow
    yapar (ImageFilter.SHARPEN) — tek satırda çağırırız."""
    im = Image.fromarray(d).filter(ImageFilter.SHARPEN)
    return np.array(im)

