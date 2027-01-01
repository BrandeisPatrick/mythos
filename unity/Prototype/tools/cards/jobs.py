"""Who stands how and where on the cards: python3 jobs.py figures|prints|full"""
import json,os,sys
d=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../../../Mythos/Assets/Mythos/Resources/mythos-data.json'))
# pose: act, frame, side, height, roll, size
P=dict(dravenna='attack:hit:-.35:.05:-6:1.12',rimelda='idle:12:-.4:.08:6:1.08',frostvane='attack:hit:.4:.05:-8:1.12',cindermaw='idle:12:-.4:.05:6:1.15',glacendra='idle:12:.35:.05:5:1.1',ovember='idle:12:.3:.1:-8:1.0',kindrake='idle:12:-.4:.1:7:1.04',
torulon='idle:12:.4:.45:-16:1.12',catenyx='idle:12:-.4:.3:10:1.12',trefyrn='idle:12:.4:.4:-10:1.15',tetranyx='idle:12:-.4:.3:8:1.1',pentavyrn='idle:12:.4:.3:-8:1.12',nodurath='attack:hit:-.4:.1:6:1.08',
kartouche='idle:12:.45:.15:10:1.02',driftara='attack:hit:-.5:.4:10:1.25',quartermane='idle:12:.6:.55:-26:1.3',endurion='idle:12:-.6:.6:26:1.3',rimbolo='attack:hit:.3:.1:12:1.0',behemotor='idle:12:-.6:.55:24:1.25',
corvantis='idle:12:.6:.5:-26:1.25',bombarque='idle:12:-.6:.5:26:1.3',hangarde='idle:12:.6:.3:-16:1.2',sondelle='idle:12:-.3:.08:8:1.0',
tytonelle='attack:hit:.25:.0:-6:1.12',balaenor='idle:12:-.3:.0:6:1.2',alcyrix='attack:hit:.35:.1:-8:1.0',rondivane='idle:12:.3:.1:-14:1.3',pavorion='idle:12:-.35:.02:5:1.08',kondorath='attack:hit:.1:-.05:-6:1.16',
salvard='idle:12:.45:.2:-12:1.2',skirrow='idle:12:-.6:.55:26:1.3',vexillor='idle:12:.35:.15:-6:1.0',arcwright='idle:12:-.4:.1:7:1.0',meteorn='attack:hit:.3:.0:-6:1.06',
girasolde='idle:12:-.4:.05:8:1.04',snaptrix='idle:12:.3:.05:-6:1.02',amanitor='attack:hit:.3:.0:6:1.04',nepelikar='idle:12:-.3:.05:-6:1.0',verdantis='idle:12:.35:.0:5:1.1',akenelle='idle:12:-.3:.1:6:1.0',boutonelle='idle:12:.3:.1:-6:1.0',
blottle='idle:12:-.35:.08:5:1.06',quartowl='idle:12:.3:.08:-5:1.02',markadder='idle:12:-.4:.12:7:1.02',snaptome='attack:hit:.4:.12:-7:1.12',arcanthe='idle:12:-.5:.35:18:1.25',folianix='idle:12:.35:.1:-5:1.12')
# the aces, with a camera set by hand
ACES=['ashkarion:attack:28:1.7:-3.75:.5:1.6:30:6:.03:-.02','sylvagrand:idle:12:-1.5:-4.3:.7:1.55:34:4:.06:0','dawnkeel:idle:12:1.5:-4.1:2.5:1.35:31:-26:0:0','bastigon:attack:16:3.0:-4.9:1.7:1.15:27:5:0:0','torquebull:attack:28:2.4:-5.0:.8:1.35:32:8:.03:0','vigilette:idle:12:2.2:-3.9:2.1:.95:31:-16:0:0','velocyne:attack:16:2.3:-3.9:1.7:1.05:30:-18:.02:0']
# one ace a deck in full, for the screen after a duel
FULL=['ashkarion:attack:hit:-.3:.02:0','nodurath:attack:hit:-.4:.1:0','torquebull:idle:12:.55:.2:-10','dawnkeel:idle:12:-.6:.5:18:.9','kondorath:attack:hit:.15:.0:0','bastigon:idle:12:.5:.25:5','sylvagrand:idle:12:.3:.02:0','folianix:idle:12:.35:.1:0']
H=dict(Racer='F',Starship='F',Dragon='D',Topology='D',Bird='X',Trooper='X',Garden='R',Magician='R'); ACC=dict(D='#f0c860',F='#35efbc',X='#a070ff',R='#f2d070')
B=dict(D=['curtain_00:.86','opera_04:.80','curtain_01:.84','opera_05:.84','curtain_03:.84','curtain_02:.84'],F=['city_12:.86','city_13:.86','street_16:.88','city_15:.86','city_14:.86','street_17:.86'],X=['camp_08:1.4','lane_09:1.15','gate_06:.95','camp_07:1.3','lane_10:1.15','park_11:1.5'],R=['isle_18:.84','isle_20:.84','isle_21:.84','isle_19:.84'])
FIX=dict(ashkarion='curtain_00:.86',kondorath='camp_08:1.5',sylvagrand='isle_18:.84',dawnkeel='city_13:.86',bastigon='lane_09:1.15',torquebull='city_12:.86')
n=dict(D=0,F=0,X=0,R=0); figures=list(ACES); prints=[]
for k in H:
    for m in d['monsters']:
        if m.get('deck')!=k or m.get('old'): continue
        s=m['slug']; f=H[k]; b=FIX.get(s)
        if s in P: figures.append(s+':'+P[s])
        if not b: n[f]+=1; b=B[f][n[f]%len(B[f])]
        prints.append('%s:%s:%s:%s'%(s,b.split(':')[0],ACC[f],b.split(':')[1]))
print(' '.join(dict(figures=figures,prints=prints,full=FULL)[sys.argv[1]]))
