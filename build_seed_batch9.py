#!/usr/bin/env python3
"""Append dealer-posted $/bf prices for dealer batch 9 (Monday 2026-12-14) to seed.csv and dealers.csv.
Sources saved under raw/batch9/ (gitignored). Same rules as batch 8: plain/flat-sawn stock at each dealer's standard grade and
smallest-quantity tier; quartersawn (except sapele), rift, figured, curly, spalted, wormy/ambrosia, rustic/knotty, #1/#2 Common, shorts,
thermal, live edge, width premiums, out-of-stock rows (Fish Brothers) and per-linear-foot items are skipped. Odd-step rows (lower price at a
thicker stock) are skipped. Rows outside the current index range for their species/thickness are skipped (see --dry), not published.
Milwaukie Hardwoods' plain 'Maple' is skipped (hard vs bigleaf soft maple not stated). Idempotent."""
import csv,io,re,sys,collections,statistics
from decimal import Decimal as Dn, ROUND_HALF_UP
TODAY='2026-12-14'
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

FS='Freestate Timbers'
bulk(FS,'Timonium','MD','https://www.freestatetimbers.com/store/domestic-lumber','posted list (store catalog, local pickup)',{
 'Alder':{'4/4':'5.88','6/4':'6.19','8/4':'6.99'},
 'Ash':{'4/4':'5.25','5/4':'5.40','6/4':'7.20','8/4':'7.47'},
 'Basswood':{'4/4':'5.37'},
 'Cherry':{'4/4':'7.40','5/4':'7.60','6/4':'7.79','8/4':'8.65'},
 'Hickory':{'4/4':'5.95','5/4':'6.25','6/4':'7.99','8/4':'8.00'},
 'Hard Maple':{'4/4':'7.90','5/4':'7.95','6/4':'8.00','8/4':'9.80'},
 'Soft Maple':{'4/4':'7.80'},
 'Red Oak':{'4/4':'5.00','5/4':'5.75','6/4':'6.25','8/4':'6.90'},
 'White Oak':{'4/4':'10.50','5/4':'11.00','6/4':'12.95','8/4':'14.00'},
 'Poplar':{'4/4':'4.50','5/4':'4.75','6/4':'5.00','8/4':'5.50'},
 'Walnut':{'4/4':'14.25','5/4':'15.00','6/4':'15.50','8/4':'16.00'}})

CU='Carolina Urban Lumber'; CUU='https://carolinaurbanlumber.com/s/Dec-Lumber-Price-Sheet.pdf'
bulk(CU,'Pineville','NC',CUU,lambda sp,th:'FAS, surfaced S2S (7/8" for 4/4)'+(', African mahogany' if sp=='Mahogany' else ''),{
 'Ash':{'4/4':'5.19','6/4':'7.50','8/4':'7.83'},
 'Cherry':{'4/4':'4.30','6/4':'5.59','8/4':'6.10'},
 'Mahogany':{'4/4':'9.15','8/4':'10.30'},
 'Hard Maple':{'4/4':'5.90','6/4':'7.10','8/4':'7.50'},
 'Soft Maple':{'4/4':'6.10','6/4':'6.75','8/4':'7.30'},
 'Red Oak':{'4/4':'3.70','6/4':'5.30','8/4':'5.50'},
 'White Oak':{'4/4':'8.50','6/4':'12.50','8/4':'13.90'},
 'Poplar':{'4/4':'3.10','6/4':'3.50','8/4':'3.70'},
 'Walnut':{'4/4':'12.70','6/4':'13.30','8/4':'16.50'}})

VH='Valley Hardwood Supply'; VHU='https://docs.google.com/spreadsheets/d/1uUdfVOmhUFGdY7lCLdf7hvt01EsqseIjvHg8-sLW_Sk/'
bulk(VH,'Dilworth','MN',VHU,lambda sp,th:'posted price list (clear/prime grade; updated November 2026)'+(', African mahogany' if sp=='Mahogany' else ''),{
 'Alder':{'4/4':'7.00','8/4':'8.00'},
 'Ash':{'4/4':'6.00','6/4':'7.00','8/4':'8.00'},
 'Basswood':{'4/4':'5.00'},
 'Cherry':{'4/4':'7.50','5/4':'8.50','6/4':'9.50','8/4':'10.50'},
 'Hard Maple':{'4/4':'7.50','5/4':'9.00','6/4':'9.00','8/4':'10.00'},
 'Hickory':{'4/4':'6.25'},
 'Mahogany':{'4/4':'12.00','8/4':'12.00'},
 'Poplar':{'4/4':'6.00','5/4':'6.50','6/4':'6.50','8/4':'7.00'},
 'Red Oak':{'4/4':'6.50','5/4':'7.00','6/4':'7.50','8/4':'8.50'},
 'Sapele':{'4/4':'14.00','8/4':'14.00'},
 'Soft Maple':{'4/4':'7.00'},
 'Walnut':{'4/4':'12.00','5/4':'12.50','6/4':'13.00','8/4':'14.50'},
 'White Oak':{'4/4':'10.00','5/4':'11.00','6/4':'12.00','8/4':'14.00'}})

FB='Fish Brothers Board Company'; FBU='https://www.fishbrothersboardco.com/collections/domestic-hardwoods'
bulk(FB,'Tulsa','OK',FBU,lambda sp,th:'standard grade, in-stock items only'+(' (Select & Better)' if sp=='Walnut' else ''),{
 'Walnut':{'4/4':'21.25','8/4':'22.75'},
 'Cherry':{'4/4':'7.65','8/4':'8.75'},
 'Hard Maple':{'4/4':'6.85','8/4':'9.55'},
 'Poplar':{'4/4':'4.25','8/4':'5.25'},
 'Red Oak':{'4/4':'5.55','6/4':'7.65','8/4':'7.70'},
 'Soft Maple':{'4/4':'6.98'},
 'White Oak':{'4/4':'12.35','8/4':'15.75'}})
bulk(FB,'Tulsa','OK','https://www.fishbrothersboardco.com/collections/import-hardwood','imported lumber, in-stock items only',{'Sapele':{'4/4':'10.92','8/4':'11.30'}})

MW='Milwaukie Hardwoods'; MWU='https://milwaukiehardwoods.com/product-category/dimensional-lumber/'
bulk(MW,'Milwaukie','OR',MWU,'urban-logged dimensional lumber, sold by thickness',{
 'Alder':{'4/4':'6.00','5/4':'7.00','6/4':'8.00','8/4':'9.00'},
 'Ash':{'4/4':'8.00','5/4':'9.00','6/4':'10.00','8/4':'11.00'},
 'Walnut':{'4/4':'11.00','5/4':'12.00','6/4':'13.00','8/4':'14.00'},
 'Cherry':{'4/4':'8.00','5/4':'9.00','6/4':'11.00','8/4':'12.00'},
 'Red Oak':{'4/4':'8.00','5/4':'9.00','6/4':'10.00','8/4':'11.00'},
 'White Oak':{'4/4':'9.00','5/4':'10.00','6/4':'11.00','8/4':'12.00'}})

HH='Helena Hardwoods'; HHU='https://www.helenahardwoods.com/lumber-plywood'
bulk(HH,'Helena','MT',HHU,lambda sp,th:'kiln dried, SLR1E (straight-line ripped one edge); price list dated 12/1/26'+(', Select & Better' if sp in('Cherry','Hard Maple','White Oak','Basswood') else ', FAS' if sp in('Ash','Poplar','Red Oak') else ', Superior' if sp=='Alder' else ''),{
 'Alder':{'4/4':'5.30','5/4':'6.10','6/4':'6.90'},
 'Ash':{'4/4':'5.10','5/4':'6.55','6/4':'6.70','8/4':'6.95'},
 'Basswood':{'4/4':'4.75'},
 'Cherry':{'4/4':'6.89','6/4':'7.30','8/4':'7.80'},
 'Hickory':{'4/4':'6.60','8/4':'8.40'},
 'Hard Maple':{'4/4':'6.45','5/4':'7.10','6/4':'7.30','8/4':'8.20'},
 'Soft Maple':{'4/4':'5.50','8/4':'7.60'},
 'Poplar':{'4/4':'4.30','5/4':'5.20','6/4':'5.50','8/4':'5.60'},
 'Red Oak':{'4/4':'5.85','5/4':'5.85','6/4':'6.00','8/4':'6.35'},
 'Walnut':{'4/4':'13.10'},
 'White Oak':{'4/4':'9.40','5/4':'11.10','6/4':'11.80','8/4':'13.60'}})

SB='Stoney Brooke Sawyers'; SBU='https://img1.wsimg.com/blobby/go/d2a92901-afc9-4d7c-af4a-1a319df22879/Stoneybrooke_Price_List%20(1).pdf'
bulk(SB,'Center Conway','NH',SBU,lambda sp,th:'kiln dried rough, Select & Better; price sheet effective Oct 2026'+(' (unselected)' if sp=='Soft Maple' else ''),{
 'Ash':{'4/4':'5.50','5/4':'6.05','6/4':'6.35','8/4':'6.90'},
 'Cherry':{'4/4':'7.35','5/4':'7.55','6/4':'7.80','8/4':'7.90'},
 'Hickory':{'4/4':'5.25','5/4':'6.45','8/4':'8.55'},
 'Hard Maple':{'4/4':'7.80','5/4':'8.15','6/4':'8.65','8/4':'8.80'},
 'Soft Maple':{'5/4':'7.70','6/4':'7.80','8/4':'8.80'},
 'Red Oak':{'4/4':'4.50','5/4':'5.50','6/4':'6.15','8/4':'6.55'},
 'White Oak':{'4/4':'11.00','5/4':'13.20','6/4':'13.50','8/4':'15.15'},
 'Poplar':{'4/4':'4.50','5/4':'4.70','6/4':'4.85','8/4':'5.05'},
 'Walnut':{'4/4':'14.60','5/4':'15.15','6/4':'15.40','8/4':'16.50'},
 'Alder':{'4/4':'8.00','8/4':'9.65'}})

JH="Joe's Hardwood Company"; JHU='https://www.joeshardwoodcompany.com/prices'
bulk(JH,'New Hill','NC',JHU,'FAS, rough/as posted; 10"+ wide boards add $1/bf',{
 'Ash':{'4/4':'5.00','5/4':'5.25','6/4':'5.50','8/4':'5.75'},
 'Cherry':{'4/4':'5.25','5/4':'6.40','6/4':'6.50','8/4':'7.00'},
 'Hard Maple':{'4/4':'6.00','5/4':'6.25','6/4':'6.50','8/4':'6.75'},
 'Hickory':{'4/4':'4.25','6/4':'5.00'},
 'Poplar':{'4/4':'3.25','5/4':'3.35','6/4':'3.45','8/4':'3.50'},
 'Red Oak':{'4/4':'4.00','5/4':'4.25','8/4':'4.50'},
 'Sapele':{'5/4':'7.25','8/4':'7.50'},
 'Soft Maple':{'4/4':'5.50','5/4':'5.60','6/4':'5.75','8/4':'6.00'},
 'Walnut':{'4/4':'12.00','5/4':'12.25','6/4':'12.50','8/4':'12.75'},
 'White Oak':{'4/4':'7.50','5/4':'8.00','6/4':'10.00','8/4':'11.00'}})

NEW=[FS,CU,VH,FB,HH,SB,JH]
old=[r for r in csv.DictReader(open('seed.csv')) if r['dealer'] not in NEW and not r['dealer'].startswith('Customer')]
by=collections.defaultdict(list)
for r in old: by[(r['species'],r['thickness'])].append(float(r['price_per_bf']))
out=[]
for r in rows:
    a=by.get((r['species'],r['thickness'])); p=float(r['price_per_bf'])
    if not a: print('NO-COMPARE',r['dealer'],r['species'],r['thickness'],p); out.append(r); continue
    if p>max(a) or p<min(a): out.append(r); print('OUTSIDE (skipped)',r['dealer'],r['species'],r['thickness'],p,'min',min(a),'med',statistics.median(a),'max',max(a))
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
 D(FS,'Timonium','MD','No (local pickup)','Store catalog says no online sales; walk-in pickup only at 9572 Deereco Rd. Prices are per board foot (owner confirmed 2026-12-07); call (410) 561-9444 to confirm stock','https://www.freestatetimbers.com/store/domestic-lumber'),
 D(CU,'Pineville','NC','Not stated','No shipping policy found; shop open Mon-Fri 8-3, Sat by appointment. Price list effective December 2026; prices per board foot, FAS, surfaced; custom orders welcome','https://carolinaurbanlumber.com/s/Dec-Lumber-Price-Sheet.pdf'),
 D(VH,'Dilworth','MN','Not stated','No shipping policy found on the site (it links an online store); store open Mon-Fri 8-5, Sat 8-noon. Price list updated November 2026, priced per board foot','https://valleyhardwoodsupply.com/'),
 D(FB,'Tulsa','OK','Not stated','No shipping terms found for lumber; walk-in shop Tue-Fri 9-6, Sat 9-1 (Mon by appointment). Prices are live online-store prices per board foot; only in-stock thicknesses used','https://www.fishbrothersboardco.com/policies/shipping-policy'),
 # held: D(MW,'Milwaukie','OR','Not stated','No shipping policy found; urban-logged lumber sold from the Milwaukie yard (call 503-309-0309). Online store prices per board foot, no list date','https://milwaukiehardwoods.com/product-category/dimensional-lumber/'),
 D(HH,'Helena','MT','Not stated','No shipping policy found; showroom open Mon-Fri 9-5:30. Price list dated 12/1/26 per board foot; boards 10"+ wide cost 15-25% more','https://www.helenahardwoods.com/lumber-plywood'),
 D(JH,'New Hill','NC','Not stated','No shipping policy found; shop by appointment Mon-Fri (919-747-1012), Sat 10-12 (call ahead). Prices posted per board foot, FAS; boards 10"+ wide add $1/bf','https://www.joeshardwoodcompany.com/prices'),
 D(SB,'Center Conway','NH','Not stated','No shipping policy found; pickup at 230 Heath Rd (winter hours Th-Fri 9-2, Sat 9-12, or by appointment). Price sheet effective Oct 2026, kiln dried rough per board foot; 9"+ wide boards cost more','https://stoneybrookesawyers.com/price-sheet')]
for d in nd: d['date_added']=TODAY
dl+=[d for d in nd if d['dealer'] not in HOLD]
with open('dealers.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=dcols,lineterminator='\n'); w.writeheader(); w.writerows(dl)
print(collections.Counter(r['dealer'] for r in rows)); print(len(rows),'rows added; held:',HOLD or 'none')
print(collections.Counter((r['dealer'],r['species']) for r in rows if r['species'] in ('Basswood','Alder')))
