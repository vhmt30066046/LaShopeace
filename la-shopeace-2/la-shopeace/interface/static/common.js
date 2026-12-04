var TOKEN=localStorage.getItem("tk")||"";
async function api(path,body){var o={headers:{Authorization:TOKEN}};if(body!==undefined){o.method="POST";o.body=JSON.stringify(body)}
 var r=await fetch("/api/"+path,o),d=await r.json();if(r.status==401&&TOKEN){localStorage.removeItem("tk");location.reload()}if(d.error)throw new Error(d.error);return d}
function $(i){return document.getElementById(i)}
function toast(t){var e=$("toast");e.textContent=t;e.className="on";setTimeout(function(){e.className=""},2200)}
function money(n){return Number(n).toLocaleString()}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
async function doLogin(admin){try{var d=await api("login",{username:$("u").value.trim(),password:$("p").value});
 if(admin&&d.role!="admin"||!admin&&d.role=="admin"){throw new Error(admin?"Not an admin account":"Admins sign in at /admin")}
 TOKEN=d.token;localStorage.setItem("tk",TOKEN);location.reload()}catch(e){toast(e.message)}}
async function doRegister(){try{await api("register",{username:$("u").value.trim(),password:$("p").value});toast("Account created. Now log in.")}catch(e){toast(e.message)}}
function logout(){localStorage.removeItem("tk");location.reload()}
