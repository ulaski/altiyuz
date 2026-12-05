"""Canonical pollster keys across Wikipedia (tr/en) and siyasetmarkt naming."""
import re

ALIASES = {
    'asal': 'ASAL', 'genar': 'GENAR', 'areda survey': 'AREDA', 'areda': 'AREDA',
    'area': 'AREA', 'metropoll': 'METROPOLL', 'özdemir': 'OZDEMIR', 'özdemir/uspum': 'OZDEMIR',
    'gündemar': 'GUNDEMAR', 'optimar': 'OPTIMAR', 'betimar': 'BETIMAR', 'betima': 'BETIMAR',
    'saros': 'SAROS', 'yöneylem': 'YONEYLEM', 'panoramatr': 'PANORAMATR', 'panorama tr': 'PANORAMATR',
    'konda': 'KONDA', 'türkiye raporu': 'TURKIYE_RAPORU', "türkiye'nin fikri": 'TURKIYENIN_FIKRI',
    'ada': 'ADA', 'team': 'TEAM', 'toplum çlş. ens.': 'TCE', 'toplum çalışmaları enstitüsü': 'TCE',
    'kontak': 'KONTAK', 'im global': 'IMGLOBAL', 'i̇m global': 'IMGLOBAL', 'gezici': 'GEZICI',
    'artıbir': 'ARTIBIR', 'sonar': 'SONAR', 'ank-ar': 'ANKAR', 'rawest': 'RAWEST', 'aksoy': 'AKSOY',
    'ideapolitik': 'IDEAPOLITIK', 'i̇deapolitik': 'IDEAPOLITIK', 'orc': 'ORC', 'alf': 'ALF', 'avrasya': 'AVRASYA',
    'tag': 'TAG', 'sosyo politik': 'SOSYOPOLITIK', 'mak': 'MAK', 'i̇vem': 'IVEM', 'ivem': 'IVEM',
    'i̇ea': 'IEA', 'iea': 'IEA', 'hbs': 'HBS', 'bulgu': 'BULGU', 'tüsiar': 'TUSIAR', 'themis': 'THEMIS',
    'remres': 'REMRES', 'pusula': 'PUSULA', 'piar': 'PIAR', 'europoll': 'EUROPOLL', 'argetus': 'ARGETUS',
    'ar-g': 'ARG', 'anapollia': 'ANAPOLLIA', 'konsensus': 'KONSENSUS', 'mediar': 'MEDIAR',
    'plus mayak': 'PLUSMAYAK', 'varyans': 'VARYANS', 'ipsos': 'IPSOS', 'chp': 'CHP_INTERNAL',
    'hbs araştırma': 'HBS', 'ser-ar': 'SERAR', 'ocr': 'OCR', 'verimetre anket': 'VERIMETRE',
    'verimetre': 'VERIMETRE', 'veri saptama merkezi': 'VSM', 'mak danışmanlık': 'MAK',
    'siyasetmarkt': 'SIYASETMARKT', 'atlas': 'ATLAS', 'rota': 'ROTA', 'eksen': 'EKSEN',
    'i̇lsa': 'ILSA', 'ilsa': 'ILSA', 'yön': 'YON',
}


def tr_lower(s):
    return s.replace('İ', 'i').replace('I', 'ı').lower()


def key(name):
    s = re.sub(r'\s+', ' ', (name or '')).strip()
    s = s.split(' / ')[0].strip()
    lo = tr_lower(s)
    lo = re.sub(r'\b(araştırma|arastirma|anket araştırma)\b', '', lo).strip()
    lo = lo.replace('i̇', 'i')
    if lo in ALIASES:
        return ALIASES[lo]
    lo2 = lo.replace('i̇', 'i')
    for k, v in ALIASES.items():
        if k.replace('i̇', 'i') == lo2:
            return v
    return re.sub(r'[^A-Z0-9]', '', s.upper()) or 'UNKNOWN'
