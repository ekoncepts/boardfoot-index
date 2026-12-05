# Suggest a Dealer page (/suggest-dealer/). Executed by build_pages.py
# (shares that file's globals: info_page, write, CE, CONTACT_EMAIL, json).
#
# Submissions: mailto fallback to boardfootindex@gmail.com, subject "Dealer suggestion".
# The existing price-report Apps Script cannot accept these (its honeypot field is
# named "website", which is a field on this form). After Harry deploys
# apps-script/SuggestDealer.gs, paste the web app URL into SUGGEST_ENDPOINT below
# and rebuild so the form posts there, with mailto as a fallback if the request fails.

SUGGEST_ENDPOINT = ""  # paste Apps Script web app URL after deploying SuggestDealer.gs

SUGGEST_CSS = """
<style>
#suggest-form{max-width:36rem}
#suggest-form .field{margin:0 0 1rem}
#suggest-form label{display:block;margin:0 0 .3rem;font-size:.95rem}
#suggest-form .hint{font-weight:400;color:#5b4a3a;font-size:.85rem}
#suggest-form input[type=text],#suggest-form input[type=email],#suggest-form textarea{
  display:block;width:100%;max-width:32rem;box-sizing:border-box;padding:.5rem .6rem;margin:0;
  border:1px solid #c9b8a4;border-radius:4px;font:inherit;color:#2b2118;background:#fff}
#suggest-form textarea{min-height:6.5rem;resize:vertical}
#suggest-form .row{display:flex;flex-wrap:wrap;gap:1rem;max-width:32rem}
#suggest-form .row .field{flex:1 1 10rem;margin-bottom:1rem}
#suggest-form .hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
#suggest-form button.bf-btn{padding:.55rem 1.2rem;font-size:1rem;margin:.2rem 0 0}
#suggest-form button.bf-clear{padding:.55rem 1.2rem;font-size:1rem;margin:.2rem 0 0 .6rem;background:#fff;color:#2b2118;border:1px solid #c9b8a4;border-radius:4px;cursor:pointer}
#suggest-form button.bf-clear:hover{background:#f5efe6}
#suggest-msg{margin:.8rem 0 0}
@media (max-width:640px){
#suggest-form .row{display:block}
#suggest-form .row .field{max-width:32rem}
}
</style>
"""

SUGGEST_JS = """
<script>
(function(){
var form=document.getElementById('suggest-form'), msg=document.getElementById('suggest-msg');
if(!form||!msg)return;
var ENDPOINT=%s, EMAIL=%s;
function val(name){var el=form.elements[name];return el?String(el.value||'').trim():'';}
function bodyOf(){
  var lines=['Dealer name: '+val('dealer_name')];
  lines.push('Website: '+(val('website')||'(none given)'));
  if(val('city')) lines.push('City: '+val('city'));
  if(val('state')) lines.push('State / Province: '+val('state'));
  if(val('note')) lines.push('What they carry / note: '+val('note'));
  if(val('submitter_email')) lines.push('Submitter email: '+val('submitter_email'));
  return lines.join('\\n');
}
function openMailto(){
  var href='mailto:'+EMAIL
    +'?subject='+encodeURIComponent('Dealer suggestion')
    +'&body='+encodeURIComponent(bodyOf());
  msg.textContent='Opening your email app. If it does not open, write to '+EMAIL+' with the details above.';
  window.location.href=href;
}
form.addEventListener('submit',function(e){
  e.preventDefault();
  if(val('fax')){msg.textContent='Thanks. We will review this suggestion.';form.reset();return;}
  if(!val('dealer_name')){msg.textContent='Please enter the dealer name.';return;}
  if(!ENDPOINT){openMailto();return;}
  msg.textContent='Sending…';
  fetch(ENDPOINT,{method:'POST',body:new URLSearchParams(new FormData(form))})
    .then(function(r){return r.json();})
    .then(function(j){
      if(j&&j.ok){msg.textContent='Thanks. We will review this suggestion.';form.reset();}
      else{msg.textContent='Please check the required fields.';}
    })
    .catch(function(){openMailto();});
});
})();
</script>
""" % (json.dumps(SUGGEST_ENDPOINT), json.dumps(CONTACT_EMAIL))

suggest_body = f"""{SUGGEST_CSS}
<h1>Suggest a dealer</h1>
<p>Know a hardwood dealer, sawmill, or slab seller that should be on the <a href="../directory/">Dealer Directory</a>? Send the details below. We review every suggestion before anything is added.</p>
<p>This form opens a message in your email app addressed to {CE}. Nothing is added automatically.</p>
<form id="suggest-form" class="box" novalidate>
<div class="field"><label for="dealer_name"><b>Dealer name</b> <span class="hint">(required)</span></label>
<input id="dealer_name" name="dealer_name" type="text" maxlength="200" required autocomplete="organization"></div>
<div class="field"><label for="website"><b>Website</b> <span class="hint">(optional &mdash; leave blank if they don&rsquo;t have one)</span></label>
<input id="website" name="website" type="text" inputmode="url" maxlength="300" placeholder="https://" autocomplete="off"></div>
<div class="row">
<div class="field"><label for="city"><b>City</b> <span class="hint">(optional)</span></label>
<input id="city" name="city" type="text" maxlength="100" autocomplete="address-level2"></div>
<div class="field"><label for="state"><b>State / Province</b> <span class="hint">(optional)</span></label>
<input id="state" name="state" type="text" maxlength="50" autocomplete="address-level1"></div>
</div>
<div class="field"><label for="note"><b>What they carry, or a note</b> <span class="hint">(optional)</span></label>
<textarea id="note" name="note" maxlength="1000" placeholder="Species, slabs, milling, or anything else we should know"></textarea></div>
<div class="field"><label for="submitter_email"><b>Your email</b> <span class="hint">(optional, only if we need to follow up)</span></label>
<input id="submitter_email" name="submitter_email" type="email" maxlength="200" autocomplete="email"></div>
<div class="hp" aria-hidden="true"><label for="fax">Leave this blank</label>
<input id="fax" name="fax" type="text" tabindex="-1" autocomplete="off"></div>
<button type="submit" class="bf-btn">Send suggestion</button><button type="reset" class="bf-clear" onclick="document.getElementById('suggest-msg').textContent=''">Clear form</button>
<p id="suggest-msg" role="status"></p>
</form>
{SUGGEST_JS}"""

write("suggest-dealer", info_page(
    "Suggest a Dealer | BoardFoot Index",
    "Suggest a hardwood dealer, sawmill, or slab seller for the BoardFoot Index directory. Every suggestion is reviewed before it is added.",
    "suggest-dealer/",
    suggest_body,
))
