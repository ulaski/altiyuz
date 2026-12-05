"""calisma_* betikleri icin ortak yardimcilar: il plaka kodu -> slug, Turkce ad katlama."""
import json, os

PLAKA = dict(enumerate("""adana adiyaman afyonkarahisar agri amasya ankara antalya artvin aydin balikesir
bilecik bingol bitlis bolu burdur bursa canakkale cankiri corum denizli diyarbakir edirne elazig erzincan
erzurum eskisehir gaziantep giresun gumushane hakkari hatay isparta mersin istanbul izmir kars kastamonu
kayseri kirklareli kirsehir kocaeli konya kutahya malatya manisa kahramanmaras mardin mugla mus nevsehir
nigde ordu rize sakarya samsun siirt sinop sivas tekirdag tokat trabzon tunceli sanliurfa usak van yozgat
zonguldak aksaray bayburt karaman kirikkale batman sirnak bartin ardahan igdir yalova karabuk kilis
osmaniye duzce""".split(), start=1))

_TR = str.maketrans({'ç':'c','ğ':'g','ı':'i','ö':'o','ş':'s','ü':'u','â':'a','î':'i','û':'u',
                     'Ç':'c','Ğ':'g','I':'i','İ':'i','Ö':'o','Ş':'s','Ü':'u','Â':'a'})

def fold(s):
    s = str(s).strip().translate(_TR).lower()
    s = s.replace('i̇', 'i')
    return ''.join(ch for ch in s if ch.isalnum())

ALIAS = {'afyon': 'afyonkarahisar', 'kmaras': 'kahramanmaras', 'icel': 'mersin',
         'urfa': 'sanliurfa', 'antep': 'gaziantep'}

def slug_from_name(s):
    f = fold(s)
    f = ALIAS.get(f, f)
    return f if f in set(PLAKA.values()) else None

def repo_iller(repo_root):
    d = json.load(open(os.path.join(repo_root, 'public/data/bolgeler.json'), encoding='utf-8'))
    return sorted({b['il'] for b in d['bolgeler']})
