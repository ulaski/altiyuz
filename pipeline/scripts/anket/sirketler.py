"""Anket şirketi adlarını tek bir anahtara indirger (Wikipedia ve siyasetmarkt yazımları farklı)."""
import re

TAKMA_ADLAR = {
    'asal': 'ASAL', 'genar': 'GENAR', 'areda survey': 'AREDA', 'areda': 'AREDA',
    'area': 'AREA', 'metropoll': 'METROPOLL', 'özdemir': 'OZDEMIR', 'özdemir/uspum': 'OZDEMIR',
    'gündemar': 'GUNDEMAR', 'optimar': 'OPTIMAR', 'betimar': 'BETIMAR', 'betima': 'BETIMAR',
    'saros': 'SAROS', 'yöneylem': 'YONEYLEM', 'panoramatr': 'PANORAMATR', 'panorama tr': 'PANORAMATR',
    'konda': 'KONDA', 'türkiye raporu': 'TURKIYE_RAPORU', "türkiye'nin fikri": 'TURKIYENIN_FIKRI',
    'ada': 'ADA', 'team': 'TEAM', 'toplum çlş. ens.': 'TCE', 'toplum çalışmaları enstitüsü': 'TCE',
    'kontak': 'KONTAK', 'im global': 'IMGLOBAL', 'gezici': 'GEZICI',
    'artıbir': 'ARTIBIR', 'sonar': 'SONAR', 'ank-ar': 'ANKAR', 'rawest': 'RAWEST', 'aksoy': 'AKSOY',
    'ideapolitik': 'IDEAPOLITIK', 'orc': 'ORC', 'alf': 'ALF', 'avrasya': 'AVRASYA',
    'tag': 'TAG', 'sosyo politik': 'SOSYOPOLITIK', 'mak': 'MAK', 'ivem': 'IVEM',
    'iea': 'IEA', 'hbs': 'HBS', 'bulgu': 'BULGU', 'tüsiar': 'TUSIAR', 'themis': 'THEMIS',
    'remres': 'REMRES', 'pusula': 'PUSULA', 'piar': 'PIAR', 'europoll': 'EUROPOLL', 'argetus': 'ARGETUS',
    'ar-g': 'ARG', 'anapollia': 'ANAPOLLIA', 'konsensus': 'KONSENSUS', 'mediar': 'MEDIAR',
    'plus mayak': 'PLUSMAYAK', 'varyans': 'VARYANS', 'ipsos': 'IPSOS', 'chp': 'CHP_IC',
    'hbs araştırma': 'HBS', 'ser-ar': 'SERAR', 'verimetre anket': 'VERIMETRE',
    'verimetre': 'VERIMETRE', 'veri saptama merkezi': 'VSM', 'mak danışmanlık': 'MAK',
    'siyasetmarkt': 'SIYASETMARKT', 'atlas': 'ATLAS', 'rota': 'ROTA', 'eksen': 'EKSEN',
    'ilsa': 'ILSA', 'yön': 'YON', 'net-ar': 'NETAR', 'netar': 'NETAR',
    'angora': 'ANGORA',
    'ocr': 'ORC',  # siyasetmarkt'taki yazım hatası: üç kaydın da bağlantısı ORC'nin hesabına gidiyor
}
BILINEN = set(TAKMA_ADLAR.values())
# Parti iç anketleri ve toplayıcının kendi anketleri: düşük ağırlık
IC_ANKET = {'CHP_IC', 'SIYASETMARKT'}


def kucuk(s: str) -> str:
    return s.replace('İ', 'i').replace('I', 'ı').lower().replace('i̇', 'i')


def anahtar(ad: str) -> str:
    s = re.sub(r'\s+', ' ', ad or '').strip().split(' / ')[0].strip()
    k = kucuk(s)
    k = re.sub(r'\b(anket araştırma|araştırma|arastirma)\b', '', k).strip()
    if k in TAKMA_ADLAR:
        return TAKMA_ADLAR[k]
    return re.sub(r'[^A-Z0-9]', '', s.upper()) or 'BILINMIYOR'
