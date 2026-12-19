"""Bizim taraf: ortak rakip (Ankara Barosu) karşılaştırması + maça çıkacak 8 oyuncunun sezon (kümülatif) profili.
Kaynaklar: maç 1 ve maç 2 resmi istatistikleri (repo), ING–Baro PDF ayrıştırması. Çıktı: data/our_side.json"""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')  # analysis/
M1 = json.load(open(os.path.join(R, 'data', 'official_stats.json')))
M1A = json.load(open(os.path.join(R, 'data', 'analysis_out.json')))
M2 = json.load(open(os.path.join(R, 'roketsan', 'data', 'official_stats.json')))
M2P = json.load(open(os.path.join(R, 'roketsan', 'data', 'pbp_analysis.json')))
IB = json.load(open(os.path.join(R, 'matches', '2026-12-20-ing', 'data', 'ing_bar_pbp.json')))
IS = json.load(open(os.path.join(R, 'matches', '2026-12-20-ing', 'data', 'ing_scout.json')))
ROSTER = {p['no']: p for p in json.load(open(os.path.join(R, 'roketsan', 'data', 'roster.json')))['players']}
SEASON = json.load(open(os.path.join(R, '..', 'season', '2026-27', 'season.json')))
AVAIL = [p['no'] for p in SEASON['availability']['2026-12-20-ing']['available']]

def ff(t, o, poss):
    """t, o: takım toplamları (FGM/FGA/3PM/FTA/OREB/DREB/TOV/PTS). Dört faktör + hücum başı sayı."""
    return {'pts': t['PTS'], 'poss': poss, 'ppp': t['PTS'] / poss, 'efg': (t['FGM'] + 0.5 * t['3PM']) / t['FGA'], 'tov': t['TOV'] / poss,
            'orb': t['OREB'] / (t['OREB'] + o['DREB']), 'ftr': t['FTA'] / t['FGA'], '3par': t['3PA'] / t['FGA'], 'fga': t['FGA'], 'fta': t['FTA'],
            'oreb': t['OREB'], 'to': t['TOV'], '3pm': t['3PM'], '3pa': t['3PA'], 'fgm': t['FGM'], 'ast': t.get('AST')}
def tot_m(T):
    T = dict(T); T['FGM'] = T['2PM'] + T['3PM']; T['FGA'] = T['2PA'] + T['3PA']; return T

# --- Maç 1: biz – Baro (resmi kutu skor; hücum sayısı videodan sayıldı) ---
us1, bar1 = tot_m(M1['Bilkent Cyberpark_total']), tot_m(M1['Ankara Barosu_total'])
pc = M1A['possCount']
G1 = {'us': ff(us1, bar1, pc['BIL']), 'bar': ff(bar1, us1, pc['AB'])}
# --- ING – Baro (FIBA toplam satırı: takım ribaundu ve takım kaybı dahil; hücum sayısı PBP'den) ---
def fiba_tot(t):
    rows = IB['box'][t]; s = {k: sum(r[k] for r in rows) for k in ('fgm', 'fga', '3pm', '3pa', 'fta', 'oreb', 'dreb', 'to', 'pts', 'ast')}
    # FIBA 'Team/Coach' satırı (PDF s.1): ING 0 HR, 4 SR, 1 kayıp · BAR 1 HR, 2 SR, 4 kayıp (hepsi şut saati)
    tr = {'ING': (0, 4, 1), 'BAR': (1, 2, 4)}[t]; s['oreb'] += tr[0]; s['dreb'] += tr[1]; s['to'] += tr[2]
    return {'FGM': s['fgm'], 'FGA': s['fga'], '3PM': s['3pm'], '3PA': s['3pa'], 'FTA': s['fta'], 'OREB': s['oreb'], 'DREB': s['dreb'], 'TOV': s['to'], 'PTS': s['pts'], 'AST': s['ast']}
ing, bar2 = fiba_tot('ING'), fiba_tot('BAR')
G2 = {'ing': ff(ing, bar2, IS['poss']['ING']['poss']), 'bar': ff(bar2, ing, IS['poss']['BAR']['poss'])}
assert (ing['OREB'], ing['DREB'], bar2['OREB'], bar2['DREB']) == (11, 24, 27, 35)
assert ing['TOV'] == 17 and bar2['TOV'] == 11 and ing['PTS'] == 46 and bar2['PTS'] == 83  # FIBA toplam satırı

# Baro oyuncuları iki maçta
def bar_players_m1():
    c = M1['cols']; return {r[1]: dict(zip(c, r)) for r in M1['Ankara Barosu']}
B1 = bar_players_m1(); B2 = {r['name']: r for r in IB['box']['BAR']}
bar_cmp = []
for nm in sorted(set(B1) | set(B2), key=lambda n: -(B1.get(n, {}).get('PTS', 0) + B2.get(n, {}).get('pts', 0))):
    a, b = B1.get(nm), B2.get(nm)
    bar_cmp.append({'name': nm, 'us': a and {'min': a['min'], 'pts': a['PTS'], 'reb': a['REB'], 'fg': f"{a['2PM'] + a['3PM']}/{a['2PA'] + a['3PA']}"},
                    'ing': b and {'min': f"{int(b['min'])}:{round((b['min'] % 1) * 60):02d}", 'pts': b['pts'], 'reb': b['reb'], 'fg': f"{b['fgm']}/{b['fga']}"}})

# --- Bizim 8 oyuncunun iki maçlık birikimi ---
def rows(M):
    c = M['cols']; return {r[0]: dict(zip(c, r)) for r in M['Bilkent Cyberpark']}
P1, P2 = rows(M1), rows(M2)
mm = lambda s: int(s.split(':')[0]) + int(s.split(':')[1]) / 60
cum = []
for no in AVAIL:
    gs = [g for g in (P1.get(no), P2.get(no)) if g]
    s = {k: sum(g[k] for g in gs) for k in ('PTS', '2PM', '2PA', '3PM', '3PA', 'FTM', 'FTA', 'OREB', 'DREB', 'REB', 'AST', 'TOV', 'STL', 'BLK', 'PF')}
    s['MIN'] = sum(mm(g['min']) for g in gs); s['G'] = len(gs)
    tsa = s['2PA'] + s['3PA'] + 0.44 * s['FTA']
    r = ROSTER[no]
    cum.append({'no': no, 'name': r['name'], 'pos': r['pos'], 'h': r['h'], **s, 'pps': (s['PTS'] / tsa) if tsa else None,
                'per10': {k: (10 * s[k] / s['MIN']) if s['MIN'] else None for k in ('PTS', 'REB', 'OREB', 'AST', 'TOV', 'PF')},
                'm1': P1.get(no) and {'min': P1[no]['min'], 'pts': P1[no]['PTS'], 'reb': P1[no]['REB'], 'ast': P1[no]['AST'], 'to': P1[no]['TOV'], 'pf': P1[no]['PF']},
                'm2': P2.get(no) and {'min': P2[no]['min'], 'pts': P2[no]['PTS'], 'reb': P2[no]['REB'], 'ast': P2[no]['AST'], 'to': P2[no]['TOV'], 'pf': P2[no]['PF'], 'pm': P2[no]['PM']}})
# takım düzeyi iki maç
us2, rok = tot_m(M2['Bilkent Cyberpark_total']), tot_m(M2['Roketsan_total'])
G3 = {'us': ff(us2, rok, M2P['poss_summary']['BCP']['poss'] if 'poss_summary' in M2P else 79), 'rok': ff(rok, us2, 79)}
out = {'common': {'us_vs_bar': G1, 'ing_vs_bar': G2, 'bar_players': bar_cmp,
                  'm1_def': M1A['defense']['BIL'], 'm1_qppp': M1A['qppp']},
       'season_team': {'m1': G1['us'], 'm1_opp': G1['bar'], 'm2': G3['us'], 'm2_opp': G3['rok']},
       'cum': cum, 'avail': AVAIL}
json.dump(out, open(os.path.join(R, 'matches', '2026-12-20-ing', 'data', 'our_side.json'), 'w'), ensure_ascii=False, indent=1)
f = lambda x: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in x.items()}
print('US vs BAR', f(G1['us'])); print('BAR vs US', f(G1['bar'])); print('ING vs BAR', f(G2['ing'])); print('BAR vs ING', f(G2['bar']))
print('US vs ROK', f(G3['us'])); print('ROK', f(G3['rok']))
for c in cum: print(c['no'], c['name'], c['pos'], c['h'], 'G', c['G'], 'min', round(c['MIN'], 1), 'pts', c['PTS'], 'reb', c['REB'], 'o', c['OREB'], 'ast', c['AST'], 'to', c['TOV'], 'pf', c['PF'], 'pps', c['pps'] and round(c['pps'], 2), {k: v and round(v, 1) for k, v in c['per10'].items()})
for b in bar_cmp: print(b)
