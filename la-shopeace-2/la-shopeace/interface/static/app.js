var PAGE=0;
function img(p){var m=/https?:[^\s,;|'"\]]+/.exec(p.img||"");return m?'<img loading="lazy" src="'+esc(m[0])+'" alt="">':'<div class="ph"></div>'}
function card(p,mode){var b=mode=="cart"?'<button onclick="act(\'cart\',\'remove\',\''+p.id+'\')">Remove</button>':'<button class="p" onclick="act(\'cart\',\'add\',\''+p.id+'\')">Add to cart</button><button onclick="act(\'wish\',\'add\',\''+p.id+'\')">Save</button>';
 if(mode=="wish")b='<button class="p" onclick="act(\'cart\',\'add\',\''+p.id+'\')">Add to cart</button><button onclick="act(\'wish\',\'remove\',\''+p.id+'\')">Remove</button>';
 return '<article class="card">'+img(p)+'<div><span class="t">'+esc(p.title)+'</span><span class="pr">'+money(p.price)+(p.qty?' x '+p.qty:'')+'</span><span class="m">'+p.rating.toFixed(1)+' stars ('+money(p.rc)+') <span class="tag">'+esc(p.stype)+'</span></span><span class="m">'+esc(p.shop)+' &middot; stock '+p.stock+'</span><span class="row">'+b+'</span></div></article>'}
function grid(id,items){$(id).innerHTML=items.map(function(p){return card(p)}).join("")||'<p class="m">Nothing matches these filters. Try widening them.</p>'}
async function load(pg){PAGE=pg;var u="products?page="+pg+"&q="+encodeURIComponent($("q").value)+"&min="+$("mn").value+"&max="+$("mx").value+"&rating="+$("rt").value+"&stype="+$("st").value+"&sort="+$("so").value;
 var d=await api(u),h=d.items.map(function(p){return card(p)}).join("");if(pg==0)$("list").innerHTML=h||'<p class="m">Nothing matches these filters. Try widening them.</p>';else $("list").insertAdjacentHTML("beforeend",h);$("more").className=d.more?"":"hide"}
async function act(kind,a,id){try{var d=await api(kind+"/"+a,{id:id});toast(a=="add"?"Added":"Removed");counts();if(!$(kind).className)render(kind)}catch(e){toast(e.message)}}
async function counts(){var c=await api("cart"),w=await api("wish");$("cc").textContent=c.count;$("wc").textContent=w.count}
async function render(v){var el=$(v);
 if(v=="cart"||v=="wish"){var d=await api(v);el.innerHTML='<h2>'+(v=="cart"?"Your cart":"Wishlist")+'</h2><p><button onclick="undo(\''+v+'\')">Undo last action</button> '+(v=="cart"?'<b>Items: '+d.count+' &middot; Total: '+money(d.total)+'</b> <select id="pay"><option>card</option><option>wallet</option><option>cash on delivery</option></select> <button class="p" onclick="pay()">Pay now</button>':'')+'</p><div class="grid">'+(d.items.map(function(p){return card(p,v)}).join("")||'<p class="m">Empty. Add something from the shop.</p>')+'</div>'}
 if(v=="orders"){var o=await api("orders");el.innerHTML='<h2>Your orders</h2>'+(o.orders.map(function(x){return '<div class="panel"><b>Order #'+x.id+'</b> <span class="tag">'+x.status+'</span> &middot; '+money(x.total)+' ('+esc(x.pay)+')<br>'+x.items.map(function(i){return esc(i.title)+' x '+i.qty}).join("<br>")+'</div>'}).join("")||'<p class="m">No orders yet.</p>')}}
async function undo(v){await api(v+"/undo",{});counts();render(v)}
async function pay(){try{var d=await api("checkout",{pay:$("pay").value});toast("Paid. Order #"+d.order);counts();show("orders")}catch(e){toast(e.message)}}
function show(v){["shop","wish","cart","orders"].forEach(function(s){$(s).className=s==v?"":"hide"});if(v!="shop")render(v);else recs()}
async function recs(){var r=await api("recommend");$("recs").innerHTML='<h2>You may like this</h2><div class="grid">'+r.items.map(function(p){return card(p)}).join("")+'</div>'}
if(TOKEN){$("login").className="hide";$("app").className="";api("best").then(function(d){grid("best",d.items)}).then(load.bind(null,0)).then(counts).then(recs).catch(function(){})}
