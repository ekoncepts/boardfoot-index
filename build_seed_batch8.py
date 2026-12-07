#!/usr/bin/env python3
"""Append dealer-posted $/bf prices for dealer batch 8 (Monday 2026-12-07) to seed.csv and dealers.csv.
Sources saved under raw/batch8/ (gitignored). Same rules as earlier batches: plain/flat-sawn stock at each dealer's standard grade and
smallest-quantity (retail) tier; quartersawn (except sapele), rift, figured, curly, spalted, wormy, rustic/knotty, #1/#2 Common, shorts,
roasted/thermal, specials, live edge, width premiums and per-linear-foot items are skipped. Mahogany rows only when the dealer says African mahogany.
Odd-step rows skipped (price lower at a thicker stock than a thinner one): Alderfer hickory 5/4, sapele 12/4, African mahogany 5/4-8/4;
Exotic Woods hard maple 6/4, sapele 6/4, basswood 9/4-10/4; Kluttz soft maple 6/4, walnut 9/4-16/4; Ghent ash 10/4.
Rows outside the current index range for their species/thickness are skipped (see --dry output), not published.
Exotic Woods and The Wood Vault post CAD prices: converted to USD at the Bank of Canada daily rate for 2026-12-04 (1.4213 CAD per USD,
raw/batch8/boc.html); the original CAD price and rate are kept in the surfacing note.
Idempotent: removes earlier rows for these dealers first. Appends with CRLF; existing lines are kept byte-for-byte."""
import csv,io,re,sys,collections,statistics,json
from decimal import Decimal as Dn, ROUND_HALF_UP
TODAY='2026-12-07'
SP=['Poplar','Red Oak','Hickory','Soft Maple','Ash','Cherry','Hard Maple','White Oak','Sapele','Walnut','Mahogany','Basswood','Alder']
FX=Dn('1.4213')
assert ('2026-12-04','1.4213') in [(o['d'],o['FXUSDCAD']['v']) for o in json.load(open('raw/batch8/boc.html'))['observations']]
CADN='posted CAD ${}/bf converted to USD at 1.4213 CAD/USD (Bank of Canada, 2026-12-04)'
def cad(v): return (Dn(str(v))/FX).quantize(Dn('0.01'),ROUND_HALF_UP)
rows=[]
def add(sp,th,su,p,dn,city,st,url):
    assert sp in SP and re.fullmatch(r'\d+/4',th),(sp,th)
    p=Dn(str(p)).quantize(Dn('0.01'),ROUND_HALF_UP); assert Dn('1')<p<Dn('60'),(sp,th,p)
    rows.append(dict(species=sp,thickness=th,surfacing=su,price_per_bf=str(p),dealer=dn,city=city,state=st,source_url=url,date_checked=TODAY))
def bulk(dn,city,st,url,su,table,cadp=False):
    for sp,vals in table.items():
        for th,v in vals.items():
            s=su(sp,th) if callable(su) else su
            if cadp: add(sp,th,s+'; '+CADN.format(v),cad(v),dn,city,st,url)
            else: add(sp,th,s,v,dn,city,st,url)

EW='Exotic Woods'; EWU='https://exotic-woods.com/product-category/wood/rough-lumber/domestic/'
bulk(EW,'Burlington','ON',EWU,lambda sp,th:'rough lumber (taxes extra)'+({'Hard Maple':', White grade','Alder':', clear (not rustic)','Mahogany':', African mahogany'}.get(sp,'')),{
 'Alder':{'4/4':'8.00','6/4':'9.50','8/4':'10.50'},
 'Ash':{'4/4':'6.50','5/4':'6.90','6/4':'7.25','8/4':'7.50','12/4':'8.50','16/4':'9.50'},
 'Basswood':{'4/4':'4.50','5/4':'4.50','6/4':'4.75','8/4':'5.50','12/4':'6.50','16/4':'7.50'},
 'Cherry':{'4/4':'6.25','5/4':'7.25','6/4':'7.50','8/4':'7.95','12/4':'10.75'},
 'Hickory':{'4/4':'5.00','5/4':'6.50','6/4':'7.75','8/4':'8.50'},
 'Mahogany':{'4/4':'9.00','5/4':'9.15','6/4':'9.25','8/4':'9.50','12/4':'11.25','16/4':'11.50'},
 'Hard Maple':{'4/4':'7.25','5/4':'7.50','8/4':'8.00','10/4':'9.00','12/4':'10.00','16/4':'11.50'},
 'Soft Maple':{'4/4':'5.50','5/4':'5.55','6/4':'5.70','8/4':'5.95'},
 'Red Oak':{'4/4':'5.25','5/4':'5.50','6/4':'6.15','8/4':'6.50','10/4':'9.50','16/4':'11.50'},
 'White Oak':{'4/4':'11.00','5/4':'14.00','6/4':'14.50','8/4':'15.00','10/4':'21.90','12/4':'23.00'},
 'Poplar':{'4/4':'4.80','5/4':'5.00','6/4':'5.15','8/4':'5.25','10/4':'5.75','12/4':'6.00','16/4':'7.25'},
 'Sapele':{'4/4':'9.20','8/4':'9.50','10/4':'10.50','16/4':'11.50'},
 'Walnut':{'4/4':'16.00','5/4':'16.50','6/4':'17.00','8/4':'17.50','10/4':'17.75','12/4':'18.00','16/4':'18.50'}},cadp=True)

AL='Alderfer Lumber'; ALU='https://alderferlumber.com/pages/price-list'
bulk(AL,'Mt Pleasant Mills','PA',ALU,lambda sp,th:'kiln dried, FAS (price list last updated 11/30/2026)'+({'Alder':'; Superior/Clear alder','Mahogany':'; African mahogany'}.get(sp,'')),{
 'Alder':{'4/4':'6.58','8/4':'7.33'},
 'Ash':{'4/4':'5.08','5/4':'6.25','6/4':'6.50','8/4':'6.98'},
 'Basswood':{'4/4':'2.50','5/4':'2.83','6/4':'3.17','8/4':'3.50'},
 'Cherry':{'4/4':'4.17','5/4':'4.50','6/4':'4.75','8/4':'4.92'},
 'Hard Maple':{'4/4':'4.67','5/4':'5.33','6/4':'5.67','8/4':'6.67'},
 'Hickory':{'4/4':'4.67','8/4':'7.92'},
 'Poplar':{'4/4':'2.73','5/4':'2.82','6/4':'2.91','8/4':'3.00','10/4':'3.64','12/4':'4.55'},
 'Red Oak':{'4/4':'3.42','5/4':'3.92','6/4':'4.17','8/4':'4.25','10/4':'7.77','12/4':'8.88'},
 'Soft Maple':{'4/4':'5.00','5/4':'5.50','6/4':'5.50','8/4':'5.92','10/4':'6.00'},
 'Walnut':{'4/4':'13.75','5/4':'13.92','6/4':'14.08','8/4':'14.58'},
 'White Oak':{'4/4':'7.50','5/4':'8.50','6/4':'9.00','8/4':'10.83'},
 'Sapele':{'4/4':'7.75','5/4':'7.92','6/4':'8.00','8/4':'8.75'},
 'Mahogany':{'4/4':'6.92'}})

MK='McKinney Hardwood Lumber'; MKU='https://www.mckinneyhardwoodlumber.com/blank'
bulk(MK,'McKinney','TX',MKU,lambda sp,th:'kiln dried, Select & Better/FAS'+('; 90/90 color sort' if sp=='Walnut' and th=='4/4' else ''),{
 'Walnut':{'4/4':'12.50','5/4':'13.00','6/4':'13.50','8/4':'14.00'},
 'Cherry':{'4/4':'6.00','6/4':'6.50','8/4':'7.00'},'Hard Maple':{'4/4':'7.00','8/4':'8.00'},
 'Poplar':{'4/4':'3.50','8/4':'4.00'},'Ash':{'4/4':'6.00','5/4':'6.25','8/4':'6.50'}})

FW='Forged of Wood and Stone'; FWU='https://www.forgedofwood.com/hardwood-lumber-price-list'
FWS='kiln dried, Select & Better, S2S SLR1E (Winter 2025/2026 list; owner confirmed current 2026-11-17)'
bulk(FW,'Gilson','IL',FWU,FWS,{
 'Ash':{'4/4':'5.00','5/4':'5.00','8/4':'5.75'},'Basswood':{'4/4':'4.00'},'Cherry':{'4/4':'5.75','5/4':'5.75','8/4':'6.75'},
 'Hickory':{'4/4':'4.50','5/4':'4.50','8/4':'6.50','9/4':'6.50'},'Soft Maple':{'4/4':'5.00','5/4':'5.00','8/4':'6.00'},
 'Hard Maple':{'4/4':'5.25','5/4':'5.25','8/4':'6.75'},'Red Oak':{'4/4':'4.75','5/4':'4.75'},
 'White Oak':{'4/4':'8.50','5/4':'8.50','8/4':'9.95'},'Poplar':{'4/4':'4.00','5/4':'4.00'},
 'Walnut':{'4/4':'9.50','5/4':'9.75','8/4':'12.00'}})

WV='The Wood Vault (KJP Select Hardwoods)'; WVU='https://woodvault.com/products/44-hickory-lumber-full-length'
add('Hickory','4/4',"full length 8', 10 BF pack $79.95 CAD (1-board and volume packs priced differently); "+CADN.format('8.00'),cad('7.995'),WV,'Ottawa','ON',WVU)
add('Basswood','4/4',"full length 10', 10 BF pack $49.95 CAD (1-board and volume packs priced differently); "+CADN.format('5.00'),cad('4.995'),WV,'Ottawa','ON','https://woodvault.com/products/44-basswood-lumber-full-length')

KL='Kluttz Lumber Company'; KLU='https://www.kluttzlumber.com/_files/ugd/2bccaa_e21cbf5dd2fc42b296e5e01481e04d27.pdf'
bulk(KL,'Concord','NC',KLU,lambda sp,th:'Hardwoods List dated 12/3/2026; boards wider than 9" add $1.00/bf'+({'Red Oak':'; rough','Hickory':'; rough' if th=='8/4' else '','White Oak':'; rough' if th=='4/4' else '','Sapele':'; flat sawn' if th=='4/4' else '; rough'}.get(sp,'')),{
 'Ash':{'4/4':'5.50','6/4':'5.50','8/4':'5.50'},'Cherry':{'4/4':'4.25','5/4':'5.00','8/4':'5.00','16/4':'8.00'},
 'Hickory':{'4/4':'5.00','8/4':'7.00'},'Soft Maple':{'4/4':'5.00','8/4':'5.50','10/4':'5.50'},'Hard Maple':{'4/4':'5.25','8/4':'6.00'},
 'Red Oak':{'4/4':'4.00','5/4':'4.50','6/4':'4.50','8/4':'4.50'},'White Oak':{'4/4':'7.50','5/4':'8.00','8/4':'9.00'},
 'Poplar':{'4/4':'3.75','5/4':'4.00','8/4':'4.00','16/4':'6.00'},'Sapele':{'4/4':'6.00','5/4':'7.00','6/4':'7.00','8/4':'7.00'},
 'Walnut':{'4/4':'11.00','6/4':'11.50','8/4':'11.50'}})

GH='Ghent Wood Products'; GHU='https://ghentwoodproducts.com/price-list'
bulk(GH,'Ghent','NY',GHU,lambda sp,th:'kiln dried rough, 4"-7" widths (wider boards cost more; list dated 10/2/2026)'+({'Walnut':'; Prime','Poplar':'; FIF FAS','Ash':'; Select & Better','Mahogany':'; African mahogany','Sapele':''}.get(sp,'; Select')),{
 'Ash':{'4/4':'4.16','5/4':'4.42','6/4':'4.68','8/4':'5.20','12/4':'5.72'},
 'Walnut':{'4/4':'10.92','5/4':'12.22','6/4':'12.48','8/4':'14.04','10/4':'14.30','12/4':'16.85','16/4':'19.82'},
 'Cherry':{'4/4':'4.80','5/4':'6.01','6/4':'6.55','8/4':'7.28','10/4':'8.20','16/4':'10.92'},
 'Hickory':{'4/4':'4.58','5/4':'5.15','6/4':'5.72','8/4':'6.29'},
 'Hard Maple':{'4/4':'6.50','5/4':'6.92','6/4':'7.18','8/4':'7.97','10/4':'8.68','12/4':'10.13','16/4':'11.58'},
 'Soft Maple':{'4/4':'6.50','5/4':'6.50','6/4':'6.76','8/4':'7.97'},
 'Poplar':{'4/4':'3.00','5/4':'3.35','6/4':'3.55','8/4':'3.95','10/4':'4.05','12/4':'4.05'},
 'Red Oak':{'4/4':'4.12','5/4':'4.95','6/4':'5.03','8/4':'5.03'},
 'White Oak':{'4/4':'8.06','5/4':'8.32','6/4':'9.88','8/4':'10.92','10/4':'15.34','12/4':'17.42','16/4':'18.98'},
 'Basswood':{'4/4':'2.81'},
 'Mahogany':{'4/4':'6.52','5/4':'6.64','6/4':'6.76','8/4':'7.24','10/4':'7.59','12/4':'7.96','16/4':'8.43'},
 'Sapele':{'4/4':'6.76','5/4':'6.87','6/4':'7.48','8/4':'7.65','10/4':'7.83','12/4':'8.20','16/4':'8.67'}})

NEW=[EW,AL,MK,FW,WV,KL,GH]
old=[r for r in csv.DictReader(open('seed.csv')) if r['dealer'] not in NEW and not r['dealer'].startswith('Customer')]
by=collections.defaultdict(list)
for r in old: by[(r['species'],r['thickness'])].append(float(r['price_per_bf']))
out=[]
for r in rows:
    a=by.get((r['species'],r['thickness'])); p=float(r['price_per_bf'])
    if not a: print('NO-COMPARE',r['dealer'],r['species'],r['thickness'],p); continue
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
 D(EW,'Burlington','ON','Yes (North America, F.O.B. Burlington)','Ordering & shipping page says they ship across North America F.O.B. Burlington; call or email to confirm stock. Walk-in Mon-Fri 8-5, Sat 8-3. Prices are posted in Canadian dollars per board foot, taxes extra; shown here converted to USD at 1.4213 CAD/USD (Bank of Canada, 2026-12-04)','https://exotic-woods.com/ordering-shipping/'),
 D(AL,'Mt Pleasant Mills','PA','Yes (all 50 states)','Site footer says nationwide shipping to all 50 states; yard open Mon-Fri 7 AM-4 PM. FAS prices from the posted price list (last updated 11/30/2026); 10"+ wide boards cost more','https://alderferlumber.com/pages/price-list'),
 D(MK,'McKinney','TX','Yes (area not stated)','Site says they can ship lumber but shipping often costs more than the lumber; walk-in sales by appointment only (call or email first)','https://www.mckinneyhardwoodlumber.com/blank'),
 D(FW,'Gilson','IL','Not stated','No shipping policy found. Walk-ins Fri 8-5 and Sat 8-3, Mon-Thu by appointment; call ahead to confirm stock. Boards over 10" wide add 10-40%; shorts under 72" are 10% less','https://www.forgedofwood.com/hardwood-lumber-price-list'),
 D(WV,'Ottawa','ON','Yes (Canada, US and international by FedEx/carrier)','Shipping policy: US and international orders ship via FedEx with duties and brokerage calculated at checkout; lumber may need local truck delivery in Canada. All orders charged in Canadian dollars; shown here converted to USD at 1.4213 CAD/USD (Bank of Canada, 2026-12-04). Prices are 10 BF pack price / 10','https://woodvault.com/policies/shipping-policy'),
 D(KL,'Concord','NC','Not stated','No shipping policy found; retail yard open Mon-Thu 7:30-5, Fri 7:30-4, Sat 8-2. Hardwoods list dated 12/3/2026; boards wider than 9" add $1.00/bf; shop fee may apply for millwork','https://www.kluttzlumber.com/'),
 D(GH,'Ghent','NY','Not stated','No shipping policy found; yard open Mon-Fri 7-4:30, Sat 8-12. KD rough price list dated 10/2/2026 priced by board foot by width band (4"-7" shown); quantity discounts available','https://ghentwoodproducts.com/price-list')]
for d in nd: d['date_added']=TODAY
dl+=[d for d in nd if d['dealer'] not in HOLD]
with open('dealers.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=dcols,lineterminator='\n'); w.writeheader(); w.writerows(dl)
print(collections.Counter(r['dealer'] for r in rows)); print(len(rows),'rows added; held:',HOLD or 'none')
print(collections.Counter((r['dealer'],r['species']) for r in rows if r['species'] in ('Basswood','Alder')))
