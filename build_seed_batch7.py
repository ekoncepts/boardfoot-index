#!/usr/bin/env python3
"""Append dealer-posted $/bf prices for dealer batch 7 (Monday 2026-11-30) to seed.csv and dealers.csv.
Sources saved under raw/batch7/ (gitignored). Same rules as earlier batches: plain/flat-sawn stock at each dealer's standard grade and
smallest-quantity (retail) tier; quartersawn (except sapele, which these dealers list only quartersawn/ribbon), rift, figured, ambrosia, wormy,
rustic/knotty, #1/#2 Common, shorts, specials, live edge and per-linear-foot items are skipped. Mahogany rows only when the dealer says African mahogany.
Odd-step rows skipped (price higher at a thinner stock than a thicker one, or typo-like): Peach State Superior Alder 8/4 $2.60, walnut 5/4 $11.55, ash/hickory/soft maple 5/4;
Lakeshore walnut 6/4 $16.95 (above 8/4 $11.95); Hardwood Lumber Shop (outside the index range, skipped): superior alder 8/4, hickory 6/4-8/4, soft maple 5/4; Pittsford sapele 5/4; also HLS basswood 8/4, poplar 6/4-8/4 and soft maple 6/4-8/4 (non-monotonic).
Idempotent: removes earlier rows for these dealers first. Appends with CRLF; existing lines are kept byte-for-byte."""
import csv,io,re,sys,collections,statistics
from decimal import Decimal as Dn, ROUND_HALF_UP
TODAY='2026-11-30'
SP=['Poplar','Red Oak','Hickory','Soft Maple','Ash','Cherry','Hard Maple','White Oak','Sapele','Walnut','Mahogany','Basswood','Alder']
rows=[]
def add(sp,th,su,p,dn,city,st,url):
    assert sp in SP and re.fullmatch(r'\d+/4',th),(sp,th)
    p=Dn(str(p)).quantize(Dn('0.01'),ROUND_HALF_UP); assert Dn('1')<p<Dn('60'),(sp,th,p)
    rows.append(dict(species=sp,thickness=th,surfacing=su,price_per_bf=str(p),dealer=dn,city=city,state=st,source_url=url,date_checked=TODAY))
def bulk(dn,city,st,url,su,table):
    for sp,vals in table.items():
        for th,v in vals.items(): add(sp,th,su(sp,th) if callable(su) else su,v,dn,city,st,url)

PL='Pittsford Lumber'; PLU='https://www.pittsfordlumber.com/Pittsford-Lumber/Hardwood-Lumber-Hardwoods-Rochester-NY.html'
bulk(PL,'Pittsford','NY',PLU,lambda sp,th:'kiln dried, rough random width/length, skip dressed 1/32" each face (price list dated 9/26)'+('; quartersawn' if sp=='Sapele' else ''),{
 'Ash':{'4/4':'5.95','8/4':'7.95'},'Basswood':{'4/4':'4.95','8/4':'5.95','12/4':'6.95'},'Cherry':{'4/4':'6.95','5/4':'7.50','8/4':'7.95'},
 'Hard Maple':{'4/4':'6.95','5/4':'7.75','8/4':'8.95'},'Poplar':{'4/4':'4.50','6/4':'4.75','8/4':'5.75','12/4':'5.95'},
 'Red Oak':{'4/4':'5.95','5/4':'6.75','8/4':'7.95'},'Walnut':{'4/4':'12.95','5/4':'12.95','8/4':'14.95','12/4':'18.00'},
 'White Oak':{'4/4':'8.25','8/4':'12.95'},'Sapele':{'4/4':'9.95','8/4':'11.50'}})

LK='Lakeshore Hardwoods'; LKU='https://www.lakeshorehardwoods.com/lumber-pricing'
bulk(LK,'Pulaski','NY',LKU,'kiln dried, rough sawn clear face, random width 3"-9" (9"+ add $0.75/bf)',{
 'Ash':{'4/4':'4.95','8/4':'6.95'},'Basswood':{'4/4':'3.90','5/4':'3.95','8/4':'4.25'},'Cherry':{'4/4':'5.95','6/4':'6.90','8/4':'6.95'},
 'Hard Maple':{'4/4':'5.95','6/4':'7.50','8/4':'7.95'},'Hickory':{'4/4':'4.99','6/4':'6.79','8/4':'7.95'},'Poplar':{'4/4':'3.75','6/4':'3.85','8/4':'3.95'},
 'Soft Maple':{'4/4':'4.95','8/4':'6.95'},'Red Oak':{'4/4':'4.95','5/4':'5.50','6/4':'5.75','8/4':'5.95'},
 'Walnut':{'4/4':'10.95','5/4':'12.95','8/4':'11.95'},'White Oak':{'4/4':'8.95','8/4':'12.95'},
 'Sapele':{'4/4':'8.95','6/4':'9.50','8/4':'9.95'}})
for r in rows:
    if r['dealer']==LK and r['species']=='Sapele': r['surfacing']+='; listed as Sapele Mahogany'

BM='Bonesteel Mill and Molding'; BMU='https://bonesteelmillandmolding.com/pb/wp_192dac55/wp_192dac55.html'
bulk(BM,'Sellersburg','IN',BMU,'kiln dried, rough sawn (list price, not the #2 Common discount)',{
 'Ash':{'4/4':'4.75','8/4':'6.50'},'Cherry':{'4/4':'4.25','8/4':'5.75'},'Hickory':{'4/4':'4.00','8/4':'5.50'},'Soft Maple':{'4/4':'4.50','8/4':'6.00'},
 'Hard Maple':{'4/4':'5.50','8/4':'7.00'},'Poplar':{'4/4':'3.00','8/4':'4.00'},'Red Oak':{'4/4':'4.00','8/4':'6.00'},
 'White Oak':{'4/4':'9.00','8/4':'11.50'},'Walnut':{'4/4':'11.00','8/4':'12.50'}})

OC='Ocooch Hardwoods'; OCU='https://ocoochhardwoods.com/lumber/bulk/'
bulk(OC,'Viola','WI',OCU,'S2S, random width 3-10", Select & Better, 10 BF minimum (rough option same price)',{
 'Alder':{'4/4':'4.90'},'Ash':{'4/4':'5.00','8/4':'5.90'},'Basswood':{'4/4':'4.90','8/4':'5.15'},'Cherry':{'4/4':'5.25','6/4':'6.20','8/4':'6.65'},
 'Hard Maple':{'4/4':'5.80','6/4':'6.30','8/4':'6.70'},'Poplar':{'4/4':'4.50','8/4':'5.35'},'Red Oak':{'4/4':'4.90','8/4':'5.40'},
 'Soft Maple':{'4/4':'5.80'},'Walnut':{'4/4':'9.55','8/4':'11.00'},'White Oak':{'4/4':'8.90','8/4':'11.10'}})

PS='Peach State Lumber Products'; PSU='https://cdn.hibuwebsites.com/8146c0f71b4c4391ae7a534b644b0c01/files/uploaded/lumber-pricing-peach-state-lumber-products-ed336ac0.pdf'
bulk(PS,'Kennesaw','GA',PSU,'FAS, grade/surfacing per list (PDF dated 9/9/2026, "last updated 8/5")',{
 'Ash':{'4/4':'5.80','8/4':'8.35'},'Basswood':{'4/4':'3.00','8/4':'3.80'},'Cherry':{'4/4':'4.55','5/4':'5.00','8/4':'5.75'},
 'Hard Maple':{'4/4':'5.90','5/4':'6.30','8/4':'7.45'},'Hickory':{'4/4':'3.60','8/4':'6.50'},'Poplar':{'4/4':'2.90','5/4':'3.30','8/4':'3.50'},
 'Red Oak':{'4/4':'3.50','5/4':'4.50','8/4':'5.80'},'Soft Maple':{'4/4':'5.20','8/4':'7.20'},'Walnut':{'4/4':'13.50','8/4':'15.55'},
 'White Oak':{'4/4':'8.25','5/4':'10.00','8/4':'12.50'},'Alder':{'4/4':'5.15'},'Sapele':{'4/4':'6.20','8/4':'7.00'}})
for r in rows:
    if r['dealer']==PS and r['species']=='Alder': r['surfacing']='Superior alder, '+r['surfacing']
    if r['dealer']==PS and r['species']=='Sapele': r['surfacing']='listed as Sapele (African Mahogany), '+r['surfacing']

HL='Hardwood Lumber Shop'; HLU='https://www.hardwoodlumbershop.com/_files/ugd/7b7dec_12fd0e54089f4f2798c24b2ac5407c1c.pdf'
bulk(HL,'Lakeland','FL',HLU,'rough, in-store net price (list dated 10/23/2026)',{
 'Ash':{'4/4':'7.50','5/4':'7.65','6/4':'7.95','8/4':'8.70'},'Basswood':{'4/4':'4.70'},
 'Cherry':{'4/4':'7.15','5/4':'7.25','6/4':'7.25','8/4':'8.50'},'Hickory':{'4/4':'6.75','5/4':'7.61'},
 'Hard Maple':{'4/4':'7.50','5/4':'8.00','6/4':'8.50','8/4':'9.00'},'Soft Maple':{'4/4':'8.50'},
 'Red Oak':{'4/4':'5.50','5/4':'6.00','6/4':'6.45','8/4':'7.50'},'Poplar':{'4/4':'4.20','5/4':'4.55'},
 'Walnut':{'4/4':'15.25','5/4':'15.60','6/4':'15.75','8/4':'16.25'},'White Oak':{'4/4':'11.50','5/4':'11.75','6/4':'12.30','8/4':'14.75'},
 'Sapele':{'4/4':'10.95','8/4':'11.25'}})
for r in rows:
    if r['dealer']==HL and r['species']=='Walnut': r['surfacing']='Superior grade, '+r['surfacing']
    if r['dealer']==HL and r['species']=='Alder': r['surfacing']='Superior alder, '+r['surfacing']
    if r['dealer']==HL and r['species']=='Sapele': r['surfacing']='quartersawn, '+r['surfacing']

MS='Maryland Select Hardwoods'; MSU='https://maryland-select.com/lumber'
bulk(MS,'La Plata','MD',MSU,'kiln dried, Grade A/FAS (list effective Oct 31, 2026; boards 8"+ wide add $0.30-$1.00/bf)',{
 'Ash':{'4/4':'4.95','5/4':'5.95','8/4':'7.95'},'Cherry':{'4/4':'3.95','5/4':'4.95','8/4':'7.95'},'Hard Maple':{'4/4':'4.95','5/4':'6.95','8/4':'7.95'},
 'Soft Maple':{'4/4':'4.95','5/4':'5.50','8/4':'6.95'},'Red Oak':{'4/4':'3.95','5/4':'4.95','8/4':'6.95'},'White Oak':{'4/4':'7.95','5/4':'9.95','8/4':'11.95'},
 'Poplar':{'4/4':'2.95','5/4':'3.75','6/4':'3.85','8/4':'3.95','10/4':'4.50','12/4':'4.95','16/4':'5.95'},
 'Walnut':{'4/4':'9.50','5/4':'10.50','8/4':'13.95'},'Mahogany':{'8/4':'7.95'}})
for r in rows:
    if r['dealer']==MS and r['species']=='Mahogany': r['surfacing']+='; African mahogany'
    if r['dealer']==MS and r['species']=='Soft Maple': r['surfacing']+='; Red Maple, Clear'

NEW=[PL,LK,BM,OC,PS,HL,MS]
old=[r for r in csv.DictReader(open('seed.csv')) if r['dealer'] not in NEW and not r['dealer'].startswith('Customer')]
by=collections.defaultdict(list)
for r in old: by[(r['species'],r['thickness'])].append(float(r['price_per_bf']))
flags=[]
for r in rows:
    a=by.get((r['species'],r['thickness'])); p=float(r['price_per_bf'])
    if not a: print('NO-COMPARE',r['dealer'],r['species'],r['thickness'],p); continue
    if p>max(a) or p<min(a): flags.append(r); print('OUTSIDE',r['dealer'],r['species'],r['thickness'],p,'min',min(a),'med',statistics.median(a),'max',max(a))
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
 D(PL,'Pittsford','NY','No (pickup only)','Walk-in yard at 50 State Street, Pittsford; tour page says they do not offer mail order. Mon-Fri 9-5, Sat 9-1. Price list dated 9/26; width add-ons apply on some rows (use base column price)','https://www.pittsfordlumber.com/Pittsford-Lumber/home-Pittsford-Lumber.html'),
 D(LK,'Pulaski','NY','Yes (area not stated)','Policy page says products ship in 4-7 days via USPS and FedEx; shipping area not stated. Walk-in at Pulaski mill (266 Manwaring Rd) and a Rochester-area store in Victor. Boards 9" and wider add $0.75/bf; 12"+ add $1.75/bf; cash or check pricing','https://www.lakeshorehardwoods.com/policy'),
 D(BM,'Sellersburg','IN','No (pickup by appointment)','No shipping policy found; kiln-dried lumber is picked up by appointment in Sellersburg (fresh-sawn at the Paris Crossing sawmill). Rough sawn, 4/4 or thinner priced as 4/4; #2 Common is 30% less','https://bonesteelmillandmolding.com/index.html'),
 D(OC,'Viola','WI','Yes (UPS; nationwide, AK/HI by USPS, international at checkout)','UPS rates passed through without markup; zip-code estimate in the cart; lengths over 47 inches can incur an oversized fee. Lumber is S2S random width 3-10 inches, 10 BF minimum; current lead time 2-3 business days','https://ocoochhardwoods.com/shipping/'),
 D(PS,'Kennesaw','GA','Not stated','No shipping policy found; open to the public Mon-Fri 8-4:30 and Sat 8-11:30. Retail/contractor sales (a separate wholesale desk exists). Price list PDF dated 9/9/2026 says last updated 8/5; prices subject to change','https://www.peachstatelumber.com/pricing-info'),
 D(HL,'Lakeland','FL','Not stated','Price sheet says in-store pricing, not available online; walk-in self-service racks Tue-Fri 9-5, Sat 9-2. No shipping policy found. Prices are rough net per board foot','https://www.hardwoodlumbershop.com/hardwoods'),
 D(MS,'La Plata','MD','Not stated','No shipping policy found; open Thu-Sat 9-4 and Mon-Wed by appointment (call to set a time). Boards 8-10 inches wide add $0.30-$0.50/bf and over 10 inches add $0.50-$1.00/bf','https://maryland-select.com/lumber')]
for d in nd: d['date_added']=TODAY
dl+=[d for d in nd if d['dealer'] not in HOLD]
with open('dealers.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=dcols,lineterminator='\n'); w.writeheader(); w.writerows(dl)
print(collections.Counter(r['dealer'] for r in rows)); print(len(rows),'rows added; held:',HOLD or 'none')
print(collections.Counter((r['dealer'],r['species']) for r in rows if r['species'] in ('Basswood','Alder')))
