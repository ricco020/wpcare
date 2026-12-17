const http=require('http'),fs=require('fs'),path=require('path');
const ROOT=path.join(__dirname,'public'),PORT=process.env.PORT||3000;
const SITE=(process.env.SITE_URL||'').replace(/\/$/,'');
const LANGS=['fr','en','es','de','it','pt','nl'];
const T={'.html':'text/html;charset=utf-8','.xml':'application/xml','.txt':'text/plain;charset=utf-8','.svg':'image/svg+xml','.css':'text/css','.js':'text/javascript'};
const MSG={fr:'Nettoyage WordPress Wpcare',en:'Wpcare WordPress cleanup',es:'Limpieza WordPress Wpcare',de:'Wpcare WordPress Bereinigung',it:'Pulizia WordPress Wpcare',pt:'Limpeza WordPress Wpcare',nl:'Wpcare WordPress-reiniging'};
function pick(h){for(const p of (h||'').split(',')){const l=p.trim().slice(0,2).toLowerCase();if(LANGS.includes(l))return l}return 'en'}
async function checkout(req,res){let b='';for await(const c of req){b+=c;if(b.length>5000)break}
 const f=new URLSearchParams(b);const lang=LANGS.includes(f.get('lang'))?f.get('lang'):'en';const site=(f.get('site')||'').slice(0,200);
 if(!/^https?:\/\/[^\s]+$/.test(site)){res.writeHead(400);return res.end('bad url')}
 console.log(JSON.stringify({lead:site,lang}));
 const k=process.env.STRIPE_SECRET_KEY;if(!k){res.writeHead(503,{'content-type':'text/plain'});return res.end('Payment temporarily unavailable')}
 const base=SITE||('https://'+req.headers.host);
 if(f.get('diag')==='1'){const d=new URLSearchParams({mode:'payment','line_items[0][quantity]':'1','line_items[0][price]':'price_1UnYcZIjutMXe9x8sAySuaP7','success_url':base+'/'+lang+'/','cancel_url':base+'/'+lang+'/start/','metadata[site]':site,'metadata[product]':'diagnostic','metadata[deductible_from]':'wpcare_cleanup_299','metadata[deduction_days]':'30','billing_address_collection':'required','customer_creation':'always'});
  const r0=await fetch('https://api.stripe.com/v1/checkout/sessions',{method:'POST',headers:{Authorization:'Bearer '+k,'content-type':'application/x-www-form-urlencoded'},body:d});const j0=await r0.json();
  if(j0.url){res.writeHead(303,{Location:j0.url});return res.end()}
  console.log('stripe err',JSON.stringify(j0).slice(0,200));res.writeHead(502);return res.end('Payment error')}
 const care=f.get('care')==='1';const p=new URLSearchParams({mode:care?'subscription':'payment','line_items[0][quantity]':'1','line_items[0][price_data][currency]':'eur','line_items[0][price_data][unit_amount]':'29900','line_items[0][price_data][product_data][name]':MSG[lang],'line_items[0][price_data][product_data][description]':site,'success_url':base+'/'+lang+'/','cancel_url':base+'/'+lang+'/start/','metadata[site]':site,'billing_address_collection':'required','phone_number_collection[enabled]':'false'});
 if(care){p.set('line_items[1][quantity]','1');p.set('line_items[1][price_data][currency]','eur');p.set('line_items[1][price_data][unit_amount]','4900');p.set('line_items[1][price_data][recurring][interval]','month');p.set('line_items[1][price_data][product_data][name]',MSG[lang]+' (maintenance 49 EUR/mois)');p.set('metadata[care]','1')}
 const r=await fetch('https://api.stripe.com/v1/checkout/sessions',{method:'POST',headers:{Authorization:'Bearer '+k,'content-type':'application/x-www-form-urlencoded'},body:p});const j=await r.json();
 if(j.url){res.writeHead(303,{Location:j.url});return res.end()}
 console.log('stripe err',JSON.stringify(j).slice(0,200));res.writeHead(502);res.end('Payment error');}
http.createServer((req,res)=>{
 let u,p;try{u=new URL(req.url,'http://x');p=decodeURIComponent(u.pathname)}catch(e){res.writeHead(400);return res.end('bad url')}
 // Aggregate page requests without storing IP addresses, query strings or full referrers.
 if((req.method==='GET' && /^\/(?:[a-z]{2}(?:\/[a-z0-9-]+)?\/?)?$/.test(p)) || (req.method==='POST' && p==='/checkout')){
  const ua=req.headers['user-agent']||'';let ref='direct';try{if(req.headers.referer)ref=new URL(req.headers.referer).origin}catch(e){ref='invalid'}
  console.log(JSON.stringify({event:'access',method:req.method,page:p,referrer:ref,bot:!ua||/bot|spider|crawler|slurp|curl|wget|headless|playwright|lighthouse|python|httpclient|monitor|uptime/i.test(ua)}));
 }
 if(req.method==='POST'&&p==='/checkout')return checkout(req,res).catch(e=>{res.writeHead(500);res.end('err')});
 if(p==='/'){res.writeHead(302,{Location:'/'+pick(req.headers['accept-language'])+'/',Vary:'Accept-Language'});return res.end()}
 if(p.includes('..')){res.writeHead(400);return res.end()}
 let f=path.join(ROOT,p);if(p.endsWith('/'))f=path.join(f,'index.html');
 if(!path.extname(f)&&fs.existsSync(f+'/index.html')){res.writeHead(301,{Location:p+'/'});return res.end()}
 fs.readFile(f,(e,d)=>{if(e){res.writeHead(404,{'content-type':'text/html'});return res.end('<h1>404</h1><a href="/">Wpcare</a>')}
  res.writeHead(200,{'content-type':T[path.extname(f)]||'application/octet-stream','cache-control':'public,max-age=300'});res.end(d)})
}).listen(PORT);
