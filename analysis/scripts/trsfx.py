"""Türkçe sayı ekleri: sayının okunuşundaki son kelimeye göre ünlü uyumu (ör. %33'ü, %50'ye, %72'sinde)."""
_W1 = dict(zip('123456789', ['bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi', 'sekiz', 'dokuz']))
_W10 = dict(zip('123456789', ['on', 'yirmi', 'otuz', 'kırk', 'elli', 'altmış', 'yetmiş', 'seksen', 'doksan']))
_V = 'aıoueiöü'

def _last(n):
    s = str(n).lstrip('%').split(',')[-1].lstrip('0') or '0'
    if s == '0': return 'sıfır'
    if s[-1] != '0': return _W1[s[-1]]
    if len(s) > 1 and s[-2] != '0': return _W10[s[-2]]
    return 'yüz' if len(s) > 2 and s[-3] != '0' else 'bin'

def sfx(n, form):
    """form: 'poss' (%33'ü), 'dat' (%50'ye), 'possloc' (%72'sinde)."""
    w = _last(n); v = [c for c in w if c in _V][-1]; ev = w[-1] in _V
    I = {'a': 'ı', 'ı': 'ı', 'o': 'u', 'u': 'u', 'e': 'i', 'i': 'i', 'ö': 'ü', 'ü': 'ü'}[v]; A = 'a' if v in 'aıou' else 'e'
    r = {'poss': ('s' if ev else '') + I, 'dat': ('y' if ev else '') + A, 'possloc': ('s' if ev else '') + I + 'nd' + A}[form]
    return f"{n}'{r}"

if __name__ == '__main__':
    for n, f, e in [('%33', 'poss', "%33'ü"), ('%50', 'dat', "%50'ye"), ('%50', 'poss', "%50'si"), ('%17', 'poss', "%17'si"), ('%72', 'possloc', "%72'sinde"),
                    ('%41', 'poss', "%41'i"), ('%60', 'poss', "%60'ı"), ('%39', 'poss', "%39'u"), ('%34,3', 'dat', "%34,3'e"), ('17', 'poss', "17'si"), ('%40', 'possloc', "%40'ında")]:
        assert sfx(n, f) == e, (n, f, sfx(n, f), e)
    print('ok')
