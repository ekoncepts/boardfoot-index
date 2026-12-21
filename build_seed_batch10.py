#!/usr/bin/env python3
"""Append dealer-posted $/bf prices for dealer batch 10 (Monday 2026-12-21) to seed.csv and dealers.csv.
Sources saved under raw/batch10/ (gitignored). Same rules as batch 9: plain/flat-sawn stock at each dealer's standard grade;
quartersawn (except sapele), rift, figured, curly, rustic/knotty, #1/#2 Common, ambrosia, live edge, width premiums, per-linear-foot items skipped.
Odd-step rows (lower price at thicker stock) skipped. Rows outside the current index range for their species/thickness skipped (see --dry).
Lumber and Craft walnut skipped: product titles say [BF] but the product descriptions say "sold by the linear foot".
AMC Hardwoods sells 100 BF packs; pack price / 100 = $/bf (rough packs). Idempotent."""
import csv,io,re,sys,collections,statistics
from decimal import Decimal as Dn, ROUND_HALF_UP
TODAY='2026-12-21'
SP=['Poplar','Red Oak','Hickory','Soft Maple','Ash','Cherry','Hard Maple','White Oak','Sapele','Walnut','Mahogany','Basswood','Alder']
rows=[]
def add(sp,th,su,p,dn,city,st,url):
    assert sp in SP and re.fullmatch(r'\d+/4',th),(sp,th)
    p=Dn(str(p)).quantize(Dn('0.01'),ROUND_HALF_UP); assert Dn('1')<p<Dn('60'),(sp,th,p)
    rows.append(dict(species=sp,thickness=th,surfacing=su,price_per_bf=str(p),dealer=dn,city=city,state=st,source_url=url,date_checked=TODAY))
def bulk(dn,city,st,url,su,table):
    for sp,vals in table.items():
        for th,v in vals.items():
            add(sp,th,su(sp,th) if callable(su) else su,v,dn,city,st,url)

LC='Lumber and Craft'; LCU='https://www.lumberandcraft.com/all-products'
bulk(LC,'Johnson City','TN',LCU,lambda sp,th:{'Ash':'FAS rough','Cherry':'Select & Better rough' if th=='4/4' else 'FAS rough','Hard Maple':'Select & Better rough' if th=='4/4' else 'FAS rough','Red Oak':'FAS rough','White Oak':'FAS rough','Poplar':'FAS rough','Soft Maple':'Select & Better, S2S straight-line ripped'}[sp]+'; online shop, call to order',{
 'Ash':{'4/4':'5.90','8/4':'6.70'},
 'Cherry':{'4/4':'4.10','8/4':'5.90'},
 'Hard Maple':{'4/4':'5.60','8/4':'7.70'},
 'Red Oak':{'4/4':'4.20','8/4':'5.90'},
 'White Oak':{'4/4':'11.70','8/4':'15.60'},
 'Poplar':{'4/4':'3.60','8/4':'3.90'},
 'Soft Maple':{'4/4':'6.90'}})

DW='Dogwood Sawmill'; DWU='https://www.dogwoodsawmill.com/inventory'
bulk(DW,'Tulsa','OK',DWU,'S3S; locally sourced urban lumber, live inventory listing ("Asking $8 a BF")',{'Walnut':{'4/4':'8.00','5/4':'8.00'}})

GM="Gordon's Mill"; GMU='https://gordonsmill.com/pricing-sheet/'
bulk(GM,'Delia','KS',GMU,lambda sp,th:'skip planed'+(' premium grade' if sp in ('Walnut','Cherry','Hickory','Red Oak') else ' natural' if sp=='Soft Maple' else '')+'; base price for boards under 6" wide (+$0.50 6-10", +$1.00 10"+)',{
 'Walnut':{'4/4':'14.00'},
 'Cherry':{'4/4':'7.50'},
 'Hickory':{'4/4':'7.50'},
 'Soft Maple':{'4/4':'5.25','8/4':'8.00'},
 'Red Oak':{'4/4':'5.75','8/4':'7.75'},
 'White Oak':{'8/4':'12.75'}})

MW='Memphis Wood Company'; MWU='https://memphiswoodcompany.com/dimensional-lumber'
bulk(MW,'Arlington','TN',MWU,lambda sp,th:{'Ash':'FAS, S2S (6/4 rough)','Cherry':'S2S FAS','Hard Maple':'S2S FAS','Red Oak':'S2S and rough cut, ungraded','White Oak':'S2S FAS','Poplar':'rough cut, ungraded, 8-17" wide','Sapele':'S2S FAS','Walnut':'S2S (4/4) or rough cut (5/4)','Mahogany':'Honduran mahogany, S2S, very wide'}[sp]+'; current stock list',{
 'Ash':{'4/4':'7.00','6/4':'7.00','8/4':'8.00'},
 'Cherry':{'4/4':'7.00','8/4':'7.00'},
 'Hard Maple':{'4/4':'8.00','8/4':'8.00'},
 'Red Oak':{'4/4':'4.00'},
 'White Oak':{'4/4':'7.00'},
 'Poplar':{'4/4':'4.00'},
 'Sapele':{'4/4':'9.00','8/4':'9.00'},
 'Walnut':{'4/4':'10.00','5/4':'10.00'},
 'Mahogany':{'8/4':'8.00'}})

SW='Siwek Lumber & Millwork'; SWU='https://siweklumber.com/hardwood-finish-lumber/'
bulk(SW,'Minneapolis','MN',SWU,lambda sp,th:('S3S' if sp in ('Cherry','Hickory','Hard Maple') else 'hit & miss planed')+(', Select' if sp not in ('Cherry','Alder') else ', Prime' if sp=='Cherry' and th=='4/4' else ', Select' if sp=='Cherry' else ', Superior')+'; S3S Hardwoods price sheet Oct 2026 (per board foot; the March 2026 sheet on the same page labels these columns BF)',{
 'Alder':{'4/4':'6.30','8/4':'7.20'},
 'Basswood':{'4/4':'3.60','6/4':'5.40','8/4':'5.40'},
 'Cherry':{'4/4':'5.40','5/4':'6.00','6/4':'6.60','8/4':'6.90'},
 'Hickory':{'4/4':'5.10','5/4':'5.10','6/4':'6.00','8/4':'6.30'},
 'Hard Maple':{'4/4':'5.70','5/4':'6.60','6/4':'7.20','8/4':'7.50'},
 'Poplar':{'4/4':'3.90','5/4':'4.50','6/4':'4.50','8/4':'4.50'},
 'Red Oak':{'4/4':'3.90','5/4':'3.90','6/4':'4.20','8/4':'4.80'},
 'Walnut':{'4/4':'17.70'},
 'Ash':{'4/4':'5.40','5/4':'6.00','6/4':'6.60','8/4':'6.90'},
 'White Oak':{'4/4':'12.60','5/4':'13.50','6/4':'15.00','8/4':'17.10'},
 'Mahogany':{'4/4':'10.50','5/4':'10.80','8/4':'12.00'}})

GS='Great Spirit Hardwoods'; GSU='https://greatspirithardwoods.com/doc/great-spirit-hardwoods-price-list.pdf'
bulk(GS,'East Dundee','IL',GSU,lambda sp,th:'kiln dried rough, Select and Better'+(' (premium)' if sp=='Walnut' else ' (Pennsylvania cherry)' if sp=='Cherry' else '')+'; pricing flyer Fall Sale, PDF dated Dec 5 2026; sold by the board foot, no wide-board charges',{
 'Cherry':{'4/4':'6.50','6/4':'6.95','8/4':'7.50'},
 'Walnut':{'4/4':'13.50','6/4':'14.45','8/4':'15.35'},
 'Mahogany':{'4/4':'7.75','6/4':'7.95','8/4':'8.45'},
 'Sapele':{'4/4':'7.75','6/4':'8.40','8/4':'8.40'},
 'Ash':{'4/4':'6.95','8/4':'7.25'},
 'Hard Maple':{'4/4':'7.25','6/4':'8.75','8/4':'9.95'},
 'Hickory':{'4/4':'7.50','6/4':'7.85','8/4':'9.15'},
 'White Oak':{'4/4':'10.35','6/4':'11.95','8/4':'14.95'},
 'Poplar':{'4/4':'4.95'},
 'Red Oak':{'6/4':'6.95','8/4':'7.25'}})

AMC='AMC Hardwoods'; AMCU='https://www.amchardwoods.com/collections/hardwood-lumber'
bulk(AMC,'Marcus Hook','PA',AMCU,lambda sp,th:'rough, FAS'+(' (Prime)' if sp=='Walnut' else '')+'; 100 BF pack price divided by 100'+(' (6"+ wide boards)' if (sp,th) in (('Cherry','4/4'),('Red Oak','4/4')) else ''),{
 'Cherry':{'4/4':'5.55','5/4':'5.85','6/4':'6.55','8/4':'7.05'},
 'Red Oak':{'4/4':'4.40','5/4':'4.75','8/4':'5.20'},
 'White Oak':{'4/4':'10.30','8/4':'11.45'},
 'Hard Maple':{'4/4':'7.20','5/4':'7.70'},
 'Walnut':{'4/4':'12.84','5/4':'14.35','8/4':'15.40'},
 'Sapele':{'4/4':'7.00','5/4':'7.30','8/4':'7.30'}})

NEW=[LC,DW,GM,MW,SW,GS,AMC]
old=[r for r in csv.DictReader(open('seed.csv')) if r['dealer'] not in NEW and not r['dealer'].startswith('Customer')]
by=collections.defaultdict(list)
for r in old: by[(r['species'],r['thickness'])].append(float(r['price_per_bf']))
out=[]
for r in rows:
    a=by.get((r['species'],r['thickness'])); p=float(r['price_per_bf'])
    if not a: print('NO-COMPARE',r['dealer'],r['species'],r['thickness'],p); out.append(r); continue
    if p>max(a) or p<min(a): out.append(r); print('OUTSIDE (skipped)',r['dealer'],r['species'],r['thickness'],p,'min',min(a),'med',statistics.median(a),'max',max(a))
    elif p>1.6*statistics.median(a) or p<0.6*statistics.median(a): print('FAR FROM MEDIAN',r['dealer'],r['species'],r['thickness'],p,'med',statistics.median(a))
rows=[r for r in rows if r not in out]
if '--dry' in sys.argv:
    print(collections.Counter(r['dealer'] for r in rows),len(rows)); sys.exit()
HOLD=set(a for a in sys.argv[1:] if not a.startswith('--'))
rows=[r for r in rows if r['dealer'] not in HOLD]
cols=list(csv.DictReader(open('seed.csv')).fieldnames)
lines=open('seed.csv',newline='').read().splitlines(keepends=True)
lines=[l for l in lines if not any((','+d+',') in l or (',"'+d+'",') in l for d in NEW)]
if not lines[-1].endswith('\n'): lines[-1]+='\r\n'
buf=io.StringIO(); csv.DictWriter(buf,fieldnames=cols,lineterminator='\r\n').writerows(rows)
open('seed.csv','w',newline='').write(''.join(lines)+buf.getvalue())
dcols=list(csv.DictReader(open('dealers.csv')).fieldnames); dl=[d for d in csv.DictReader(open('dealers.csv')) if d['dealer'] not in NEW]
def D(n,c,s,ships,note,u): return dict(dealer=n,city=c,state=s,ships=ships,shipping_note=note,shipping_source_url=u,date_checked=TODAY,affiliate='')
nd=[
 D(LC,'Johnson City','TN','Not stated','No shipping policy found; store by appointment Mon-Fri, closed weekends (423-557-5043). Online shop lists FAS/Select & Better lumber marked [BF], call to order. Walnut listings say "sold by the linear foot" in the description, so walnut is not included','https://www.lumberandcraft.com/'),
 D(DW,'Tulsa','OK','Not stated','No shipping policy found; urban sawmill, hours Mon-Fri 8-4 by appointment, Sat 9-4. Inventory page lists live stock "a BF"; only black walnut 4/4 and 5/4 S3S is a tracked species with a stated thickness','https://www.dogwoodsawmill.com/inventory'),
 D(GM,'Delia','KS','Yes (delivery, area not stated)','Pricing sheet says planing and delivery are available for a cost; lumber store by appointment (785-554-2918). Prices per BDFT (board foot) for boards under 6" wide; 6-10" add $0.50, 10"+ add $1.00','https://gordonsmill.com/pricing-sheet/'),
 D(MW,'Arlington','TN','Not stated','No shipping policy found; dimensional lumber current-stock page, priced per bdft (901-878-9090)','https://memphiswoodcompany.com/dimensional-lumber'),
 D(SW,'Minneapolis','MN','Not stated','No shipping policy found; yard open Mon-Fri 7-5, Sat 8-4. S3S Hardwoods price sheet images dated Oct 2026; per board foot (the March 2026 sheet on the same page labels the hardwood columns BF)','https://siweklumber.com/hardwood-finish-lumber/'),
 D(GS,'East Dundee','IL','Yes (national, volume)','Site says retail store sales and national volume shipping; sold by the board foot with no wide-board charges. Pricing flyer (Fall Sale) PDF dated Dec 5 2026, kiln dried Select and Better','https://greatspirithardwoods.com/solid-hardwoods.php'),
 D(AMC,'Marcus Hook','PA','Yes (freight quote)','Shop packs for local pickup; freight quote before delivery orders. Lumber sold in 100 BF packs, so the per-board-foot price is the rough pack price divided by 100. 501 Market St, Marcus Hook PA 19061','https://www.amchardwoods.com/'),
]
for d in nd: d['date_added']=TODAY
dl+=[d for d in nd if d['dealer'] not in HOLD]
with open('dealers.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=dcols,lineterminator='\n'); w.writeheader(); w.writerows(dl)
print(collections.Counter(r['dealer'] for r in rows)); print(len(rows),'rows added; held:',HOLD or 'none')
print(collections.Counter((r['dealer'],r['species']) for r in rows if r['species'] in ('Basswood','Alder')))
