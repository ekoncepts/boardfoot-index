# North American Hardwood Dealers (/directory/). Executed by build_pages.py
# (shares that file's globals: csv, re, dealers, dname, place_name, tel, e,
#  quote_plus, DCSS, contact_html, write, shell).
ND=list(csv.DictReader(open('directory/dealers-directory.csv')))
# First date each directory listing appeared in git history. The Nov 20, 2026 launch listings are the original set and never count as new.
import subprocess, io
def _nd_key(d):
  return ((d.get('name') or '').strip().lower(), (d.get('city') or '').strip().lower(), (d.get('state_prov') or '').strip().lower())
_ND_FIRST={}
try:
  _hist=subprocess.check_output(['git','log','--reverse','--format=%h %ad','--date=short','--','directory/dealers-directory.csv'], text=True).strip().splitlines()
except Exception:
  _hist=[]
for _line in _hist:
  _h,_dt=_line.split()
  try:
    _raw=subprocess.check_output(['git','show',f'{_h}:directory/dealers-directory.csv'], text=True)
  except Exception:
    continue
  for _r in csv.DictReader(io.StringIO(_raw)):
    _k=_nd_key(_r)
    if _k not in _ND_FIRST: _ND_FIRST[_k]=_dt
def nd_added(d):
  a=_ND_FIRST.get(_nd_key(d),'')
  return '' if (not a or a<='2026-11-20') else a
_ND_DATES=sorted({nd_added(d) for d in ND if nd_added(d)}, reverse=True)
_ND_MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def _nd_new_label(a):
  y,m,dd=a.split('-'); return f'Added since {_ND_MON[int(m)-1]} {int(dd)}, {y}'
ND_NEW_OPTS=''.join(f'<option value="{e(a)}">{_nd_new_label(a)}</option>' for a in _ND_DATES)
_ND_STOP={'lumber','hardwood','hardwoods','wood','woods','products','sawmill','mill','millworks','fine','group','supply'}
def _nd_tok(n):
  n=re.sub(r'\s*\((affiliate|FAS grade|[^)]*BF tier)\)$','',n,flags=re.I)
  n=n.lower(); n=re.sub(r"[.,'()/&+]",' ',n)
  n=re.sub(r'\b(inc|llc|ltd|ltee|co|company|corp|corporation|limited|the|of)\b','',n)
  return [t for t in n.split() if t]
def nd_index(name,st,city):
  ti=_nd_tok(name); sig=set(ti)-_ND_STOP; city=(city or '').lower(); best=None
  for full,d in dealers.items():
    if d['state']!=st: continue
    tr=_nd_tok(dname(full)); sr=set(tr)-_ND_STOP
    ok=(ti==tr) or (sig and sig==sr) or (sig and sr and (sig<=sr or sr<=sig))
    if not ok:
      ni,nr=' '.join(ti),' '.join(tr)
      if ni and nr and len(ni)>6 and len(nr)>6 and (ni in nr or nr in ni): ok=True
    if not ok: continue
    dcity=d['city'].lower(); city_ok=bool(city and dcity and (city in dcity or dcity in city))
    if city_ok or ti==tr or (sig and sig==sr):
      cand=(city_ok, dname(full), full)
      if best is None or cand>best: best=cand
  return best
_ND_CAT_SLUG={'Retail hardwood dealers':'retail','Wholesalers and distributors':'wholesale','Small businesses and independents':'independent','Hobbyist and woodworking suppliers':'hobbyist','Sawmills':'sawmill','Portable / Mobile Sawmills':'portable','Slab Sellers':'slab'}
_ND_CAT_ORDER=['Retail hardwood dealers','Wholesalers and distributors','Small businesses and independents','Hobbyist and woodworking suppliers','Sawmills','Portable / Mobile Sawmills','Slab Sellers']
_ND_ICON_PATHS={'slab': '<path d="M2.5 8.2c1.6-1.3 3.1-.2 4.6-1 1.6-.9 3-.1 4.6-.9 1.6-.8 3.2.3 4.8-.6 1.4-.7 2.8 0 3.9-.4v8.6c-1.2.6-2.6-.1-4 .6-1.6.8-3.1-.3-4.7.6-1.6.8-3.1-.1-4.7.8-1.6.8-3.1-.1-4.5.6z"/><path d="M2.5 16.5v2.2c1.5-.7 2.9.2 4.5-.6 1.6-.9 3.1 0 4.7-.8 1.6-.9 3.1.2 4.7-.6 1.4-.7 2.8 0 4-.6v-2.4"/><ellipse cx="13" cy="11.2" rx="2.6" ry="1.3"/>', 'retail': '<rect x="2.5" y="3.5" width="17" height="4.4" rx=".8"/><rect x="4.5" y="9.8" width="17" height="4.4" rx=".8"/><rect x="2.5" y="16.1" width="17" height="4.4" rx=".8"/><path d="M17 3.5v4.4M19 9.8v4.4M17 16.1v4.4"/>', 'sawmill': '<path d="M20.2 12.0 L22.5 13.3 L19.9 14.3 L19.4 15.6 L20.9 17.8 L18.1 17.5 L17.1 18.4 L17.5 21.1 L15.2 19.6 L13.8 20.0 L13.0 22.5 L11.6 20.2 L10.2 20.0 L8.4 22.0 L8.0 19.2 L6.9 18.4 L4.4 19.4 L5.3 16.8 L4.6 15.6 L1.9 15.4 L3.9 13.4 L3.8 12.0 L1.5 10.7 L4.1 9.7 L4.6 8.4 L3.1 6.2 L5.9 6.5 L6.9 5.6 L6.5 2.9 L8.8 4.4 L10.2 4.0 L11.0 1.5 L12.4 3.8 L13.8 4.0 L15.6 2.0 L16.0 4.8 L17.1 5.6 L19.6 4.6 L18.7 7.2 L19.4 8.4 L22.1 8.6 L20.1 10.6Z" fill="currentColor" stroke="none"/><circle cx="12" cy="12" r="2.6" fill="var(--bg)" stroke="none"/>', 'portable': '<rect x="3" y="6" width="11" height="3.4" rx="1.7"/><path d="M2.5 11h11.5v4H2.5zM14 10h4l3 3.4V15h-7z"/><circle cx="6.5" cy="17.2" r="2" fill="var(--bg)"/><circle cx="17.5" cy="17.2" r="2" fill="var(--bg)"/>', 'wholesale': '<path d="M3 9.5 12 4l9 5.5V20H3z"/><path d="M8 20v-7h8v7M8 15.3h8M8 17.6h8"/>', 'hobbyist': '<path d="M2.5 15.5h19v3.2h-19zM5 15.5v-3.2h8.5l2.2-2.6h3.8v5.8"/><path d="M16 9.7V7.5"/><circle cx="8" cy="9.4" r="1.6"/>', 'independent': '<path d="M3.5 9.5 5.3 4h13.4l1.8 5.5zM3.5 9.5c0 1.7 1.4 2.8 2.9 2.8s2.8-1.1 2.8-2.8c0 1.7 1.3 2.8 2.8 2.8s2.8-1.1 2.8-2.8c0 1.7 1.4 2.8 2.9 2.8s2.8-1.1 2.8-2.8"/><path d="M5.5 12.5V20h13v-7.5M10 20v-4.5h4V20"/>'}
_ND_ICON_COL={'retail': '#7A4A1E', 'wholesale': '#1565C0', 'sawmill': '#2E7D32', 'portable': '#C62828', 'independent': '#7B1FA2', 'hobbyist': '#F2B705', 'slab': '#00897B'}
_ND_ICON_FG={'hobbyist': '#2B2118'}
def nd_icon(slug,cat):
  g=_ND_ICON_PATHS.get(slug)
  if not g: return ''
  col=_ND_ICON_COL[slug]
  return (f'<span class="cico" style="--bg:{col};--fg:{_ND_ICON_FG.get(slug,'#fff')}" role="img" aria-label="{e(cat)}" title="{e(cat)}">'
          f'<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{g}</svg></span>')
_ND_CC={'United States':'US','Canada':'CA'}
def nd_sort(d):
  return (0 if d['country']=='United States' else 1, place_name(d['state_prov']), re.sub(r'^the\s+','',d['name'],flags=re.I).lower())
ND.sort(key=nd_sort)
def nd_card(d):
  st=d['state_prov']; pl=place_name(st); cc=_ND_CC.get(d['country'],d['country'])
  cat=d['category']; slug=_ND_CAT_SLUG.get(cat,'other')
  line2=f"{e(d['city'])}, {st}"+(f" {e(d['postal'])}" if d['postal'] else '')
  addr=(f"{e(d['address'])}<br>{line2}" if d['address'] else f"{line2}<br><small>Street address not published</small>")
  qparts=[d['name'],d['city'],st,pl,d['country'],cat]
  if d['trade_only']=='yes': qparts.append('trade wholesale only')
  hit=nd_index(d['name'],st,d['city'])
  aff=bool(hit and is_aff(hit[2]))
  site=d.get('website') or ''
  site_rel='noopener'
  if aff and AFF and AFF.get('url'):
    site=AFF['url']; site_rel='sponsored noopener'
  ct=[]
  if d['phone']: ct.append('Phone: '+tel(d['phone']))
  if d['toll_free']: ct.append('Toll-free: '+tel(d['toll_free']))
  if d['fax']: ct.append('Fax: '+e(d['fax']))
  for em in [x.strip() for x in (d['email'] or '').split(';') if x.strip()]:
    ct.append(f'Email: <a href="mailto:{e(em)}">{e(em)}</a>')
  links=[]
  if site: links.append(f'<a href="{e(site)}" rel="{site_rel}">Website</a>')
  if d['contact_form']: links.append(f'<a href="{e(d["contact_form"])}" rel="noopener">Contact form</a>')
  if d['address'] or d['city']:
    mq=d['name']+', '+(d['address']+', ' if d['address'] else '')+d['city']+', '+st+(' '+d['postal'] if d['postal'] else '')
    links.append(f'<a href="https://www.google.com/maps/search/?api=1&amp;query={quote_plus(mq)}" target="_blank" rel="noopener">Map</a>')
  badges=''
  if aff:
    badges+=aff_badge('../')
  if hit:
    q=quote_plus(hit[1])
    badges+=f' <a class="d-prices" href="../dealers/?q={e(q)}" title="Posted board-foot prices on BoardFoot Index">See prices</a>'
  if d['trade_only']=='yes':
    badges+=' <span class="d-trade">Trade/wholesale only</span>'
  src=d.get('verification_source') or d.get('website') or ''
  src_html=(f'From the <a href="{e(src)}" rel="nofollow noopener">dealer&rsquo;s website</a>, checked {e(d["checked_date"])}.' if src
            else f'From the dealer&rsquo;s website, checked {e(d["checked_date"])}.')
  other=(f'<p class="d-note">{e(d["other"])}</p>' if d.get('other') else '')
  return (f'<div class="dcard" data-c="{cc}" data-s="{e(st)}" data-cat="{slug}" data-q="{e(" ".join(qparts).lower())}" data-added="{e(nd_added(d))}">'
          f'<h3>'+nd_icon(slug,cat)+(f'<a href="{e(site)}" rel="{site_rel}">{e(d["name"])}</a>' if site else e(d['name']))+badges+'</h3>'
          f'<p class="d-loc">{e(d["city"])}, {e(pl)} · {e(cat)}</p>'
          f'<p class="d-addr">{addr}</p>'
          +(f'<p class="d-ct">{"<br>".join(ct)}</p>' if ct else '')
          +other
          +(f'<p class="d-links">{" · ".join(links)}</p>' if links else '')
          +f'<p class="d-src"><small>{src_html}</small></p></div>')
nd_us=sum(1 for d in ND if d['country']=='United States')
nd_ca=len(ND)-nd_us
nd_states=[]
for d in ND:
  if d['state_prov'] not in nd_states: nd_states.append(d['state_prov'])
def nd_optgroup(country, code):
  sts=[s for s in nd_states if any(d['state_prov']==s and d['country']==country for d in ND)]
  opts=''.join(f'<option value="{s}" data-c="{code}">{e(place_name(s))} ({sum(1 for d in ND if d["state_prov"]==s)})</option>' for s in sts)
  return f'<optgroup label="{e(country)}">{opts}</optgroup>'
nd_state_opts=nd_optgroup('United States','US')+nd_optgroup('Canada','CA')
nd_cat_opts=''.join(f'<option value="{_ND_CAT_SLUG[c]}">{e(c)} ({sum(1 for d in ND if d["category"]==c)})</option>' for c in _ND_CAT_ORDER if any(d['category']==c for d in ND))
def nd_legend():
  items='<button type="button" class="dkey" data-cat="" aria-pressed="true"><span class="dkname">All types</span><span class="dkn">'+str(len(ND))+'</span></button>'
  for c in _ND_CAT_ORDER:
    n=sum(1 for d in ND if d['category']==c)
    if not n: continue
    sl=_ND_CAT_SLUG[c]
    items+=f'<button type="button" class="dkey" data-cat="{sl}" aria-pressed="false" title="Show only: {e(c)}">{nd_icon(sl,c)}<span class="dkname">{e(c)}</span><span class="dkn">{n}</span></button>'
  return f'<div id="dlegend" role="group" aria-label="Dealer type key. Select a type to filter the list."><p class="dkhead"><b>Key:</b> select a type to filter <small>(select it again to show all)</small></p><div class="dkeys">{items}</div></div>'
NDCSS=DCSS+'''<style>.cico{color:var(--fg,#fff);display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:6px;background:var(--bg);margin-right:.45em;vertical-align:middle;flex:none;box-shadow:0 1px 0 rgba(43,33,24,.18);cursor:help}.cico svg{display:block}#dlegend{background:#fdf6ea;border:1px solid #e5d8c7;border-radius:8px;padding:.6rem .8rem;margin:.8rem 0}#dlegend .dkhead{margin:0 0 .45rem;color:#2b2118;font-size:.9rem}.dkeys{display:flex;flex-wrap:wrap;gap:.45rem}.dkey{display:inline-flex;align-items:center;gap:.4rem;font:inherit;font-size:.88rem;color:#2b2118;background:#fff;border:1px solid #c9b59c;border-radius:999px;padding:.25rem .65rem .25rem .3rem;cursor:pointer;line-height:1.2}.dkey[data-cat=""]{padding-left:.7rem}.dkey .cico{margin:0;cursor:pointer}.dkey:hover{border-color:#7a4a1e;background:#faf1e3}.dkey:focus-visible{outline:2px solid #7a4a1e;outline-offset:2px}.dkey[aria-pressed="true"]{background:#7a4a1e;border-color:#7a4a1e;color:#fff;font-weight:700}.dkn{font-size:.78rem;font-weight:700;background:#eee8df;color:#5b4a3a;border-radius:999px;padding:.05em .5em}.dkey[aria-pressed="true"] .cico{box-shadow:0 0 0 2px #fdf6ea}.dkey[aria-pressed="true"] .dkn{background:#fdf6ea;color:#7a4a1e}@media (max-width:640px){.dkey{font-size:.82rem}}</style><style>#dfilter{row-gap:.55rem}.dcard h3 a.d-prices{display:inline-block;font-size:.75rem;font-weight:700;background:#7a4a1e;color:#fff;border-radius:3px;padding:.18em .5em;margin-left:.4em;text-decoration:none;vertical-align:middle;white-space:nowrap}.dcard h3 a.d-prices:hover,.dcard h3 a.d-prices:focus{color:#fff;text-decoration:underline}.d-trade{display:inline-block;font-size:.75rem;font-weight:600;background:#eee8df;color:#5b4a3a;border:1px solid #c9b59c;border-radius:3px;padding:.15em .45em;margin-left:.35em;vertical-align:middle;white-space:nowrap}#dfilter select{max-width:100%}@media (max-width:640px){#dfilter label,#dfilter select{flex-basis:100%}}</style>'''
NDJS='''(function(){var nw=document.getElementById('dnew'),country=document.getElementById('dcountry'),state=document.getElementById('dstate'),cat=document.getElementById('dcat'),inp=document.getElementById('dsearch'),cards=document.querySelectorAll('.dcard'),cnt=document.getElementById('dcount'),none=document.getElementById('dnone'),tot=cards.length;
function stateLabel(){var o=state.options[state.selectedIndex];return o&&o.value?o.text.replace(/ \\(\\d+\\)$/,''):'';}
function apply(){var c=country.value,s=state.value,k=cat.value,nv=nw?nw.value:'',t=inp.value.trim().toLowerCase(),w=t?t.split(/\\s+/):[],n=0;
Array.prototype.forEach.call(state.options,function(o){if(!o.value)return;var cc=o.getAttribute('data-c');o.hidden=!!(c&&cc&&cc!==c);});
if(s&&state.selectedOptions[0]&&state.selectedOptions[0].hidden){state.value='';s='';}
cards.forEach(function(card){var q=' '+(card.getAttribute('data-q')||'');var on=(!c||card.getAttribute('data-c')===c)&&(!s||card.getAttribute('data-s')===s)&&(!k||card.getAttribute('data-cat')===k)&&w.every(function(x){return q.indexOf(' '+x)>-1});if(nv){var a=card.getAttribute('data-added')||'';on=on&&!!a&&a>=nv}card.hidden=!on;if(on)n++;});
var msg=(n===tot?'Showing all '+tot+' dealers':'Showing '+n+' of '+tot+' dealers');
if(c)msg+=' in '+(c==='US'?'the United States':'Canada');if(s)msg+=' — '+stateLabel();
cnt.textContent=msg;none.hidden=n>0;
Array.prototype.forEach.call(document.querySelectorAll('#dlegend .dkey'),function(b){b.setAttribute('aria-pressed',(b.getAttribute('data-cat')||'')===k?'true':'false');});
var u=new URL(location.href);function set(key,val){if(val)u.searchParams.set(key,val);else u.searchParams.delete(key);}
set('since',nv);set('country',c);set('state',s);set('cat',k);set('q',t?inp.value.trim():'');history.replaceState(null,'',u);}
var p=new URLSearchParams(location.search);
if(p.get('country')&&country.querySelector('option[value="'+p.get('country')+'"]'))country.value=p.get('country');
var st=(p.get('state')||'').toUpperCase();if(st&&state.querySelector('option[value="'+st+'"]'))state.value=st;
if(p.get('cat')&&cat.querySelector('option[value="'+p.get('cat')+'"]'))cat.value=p.get('cat');
if(p.get('q'))inp.value=p.get('q');
var sn=p.get('since');if(nw&&sn&&nw.querySelector('option[value="'+sn.replace(/[^0-9-]/g,'')+'"]'))nw.value=sn;
if(nw)nw.addEventListener('change',apply);
country.addEventListener('change',apply);state.addEventListener('change',apply);cat.addEventListener('change',apply);
var keys=document.querySelectorAll('#dlegend .dkey');keys.forEach(function(b){b.addEventListener('click',function(){var v=b.getAttribute('data-cat');cat.value=(v&&cat.value===v)?'':v;apply();});});
inp.addEventListener('input',apply);inp.addEventListener('search',apply);apply();})();'''
ndbody=f'''{NDCSS}<h1>North American Hardwood Dealers</h1>
<p><b>Know a dealer we missed?</b> <a href="../suggest-dealer/">Suggest a dealer</a></p>
<p>A contact directory of hardwood lumber dealers in the United States and Canada, for anyone buying lumber &mdash; hobbyists, trades, and businesses. {len(ND)} listings ({nd_us} in the United States, {nd_ca} in Canada) are shown here because we verified their contact details on the company&rsquo;s own website. For posted board-foot prices, use <a href="../dealers/">Board-Foot Prices</a>.</p>
<p>Last reviewed November 2026. We review this list twice a year.</p>
<p><a href="dealers-directory.csv" download>Download spreadsheet (CSV)</a></p>
<div class="box" id="dfilter">
<input type="search" id="dsearch" placeholder="Search by name, city, or state" autocomplete="off" aria-label="Search dealers by name, city, or state">
<label for="dcountry"><b>Country:</b></label> <select id="dcountry"><option value="">United States and Canada</option><option value="US">United States ({nd_us})</option><option value="CA">Canada ({nd_ca})</option></select>
<label for="dstate"><b>State / Province:</b></label> <select id="dstate"><option value="">All states and provinces</option>{nd_state_opts}</select>
<label for="dcat"><b>Type:</b></label> <select id="dcat"><option value="">All types</option>{nd_cat_opts}</select>
<label for="dnew"><b>New:</b></label> <select id="dnew" title="Show only dealers added on or after a date"><option value="">Sort by date added</option>{ND_NEW_OPTS}</select>
<span id="dcount" aria-live="polite">Showing all {len(ND)} dealers</span>
</div>
{nd_legend()}
<p id="dnone" hidden>No dealers match. Try a different spelling, or set the filters to show all dealers.</p>
<div class="dgrid">{"".join(nd_card(d) for d in ND)}</div>
<p><b>Know a dealer we missed?</b> <a href="../suggest-dealer/">Suggest a dealer</a>. Spot a wrong address or phone number? Contact us: {contact_html()}. Dealers already on the Index have a <b>See prices</b> badge.</p>
<script>{NDJS}</script>'''
write('directory',shell("North American Hardwood Dealers | BoardFoot Index",f"Contact information for {len(ND)} website-verified hardwood lumber dealers across the United States and Canada, organized by type and location. Prices are listed on the Board-Foot Prices page.",'directory/',ndbody))
HOME_NA=f'<p><b>North American Hardwood Dealers:</b> a contact directory of {len(ND)} website-verified hardwood lumber dealers in the United States and Canada, for anyone buying lumber. <a href="directory/">Browse the directory</a></p>\n<p><b>Know a dealer we missed?</b> <a href="suggest-dealer/">Suggest a dealer</a></p>'
