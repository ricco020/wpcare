import json,os,html,shutil
SITE=os.environ.get('SITE','https://wpcarerescue.com').rstrip('/')
LANGS=['fr','en','es','de','it','pt']
OUT='public'
D={l:json.load(open(f'gen/content_{l}.json' if os.path.exists(f'gen/content_{l}.json') else 'gen/content_en.json')) for l in LANGS}
SLUGS=list(D['en']['cases'].keys())
LABEL={'fr':'FR','en':'EN','es':'ES','de':'DE','it':'IT','pt':'PT'}
e=html.escape
CARE={'fr':'Ajouter la maintenance Wpcare : 49 EUR par mois, résiliable à tout moment (surveillance, mises à jour, sauvegardes)','en':'Add Wpcare monthly care: 49 EUR per month, cancel any time (monitoring, updates, backups)','es':'Añadir el mantenimiento Wpcare: 49 EUR al mes, cancelable en cualquier momento (supervisión, actualizaciones, copias)','de':'Wpcare-Wartung hinzufügen: 49 EUR pro Monat, jederzeit kündbar (Überwachung, Updates, Backups)','it':'Aggiungi la manutenzione Wpcare: 49 EUR al mese, disdetta in qualsiasi momento (monitoraggio, aggiornamenti, backup)','pt':'Adicionar a manutenção Wpcare: 49 EUR por mês, cancelável a qualquer momento (monitorização, atualizações, backups)'}
CSS=open('gen/style.css').read()
def head(l,title,desc,path):
    alts=''.join(f'<link rel="alternate" hreflang="{x}" href="{SITE}/{x}{path}">' for x in LANGS)
    alts+=f'<link rel="alternate" hreflang="x-default" href="{SITE}/en{path}">'
    return f'''<!doctype html><html lang="{l}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{SITE}/{l}{path}">{alts}<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Figtree:wght@400;600&display=swap" rel="stylesheet"><style>{CSS}</style>'''
def chrome(l,path,body,ld=''):
    u=D[l]['ui']
    sw=''.join(f'<a href="/{x}{path}" hreflang="{x}"{" aria-current=true" if x==l else ""}>{LABEL[x]}</a>' for x in LANGS)
    return f'''</head><body><a class="skip" href="#main">{e(u['skip'])}</a><header><a class="logo" href="/{l}/"><svg width="30" height="30" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="7" fill="#102C34"/><path d="M3 17h7l3-8 5 15 3-7h8" fill="none" stroke="#B8E3D7" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>Wpcare</a><input type="checkbox" id="mn" aria-label="Menu"><label class="burger" for="mn" aria-hidden="true"><i></i></label><div class="menu"><nav><a href="/{l}/#cases">{e(u['nav_cases'])}</a><a href="/{l}/offer/">{e(u['nav_offer'])}</a><a class="btn sm" href="/{l}/start/">{e(u['nav_cta'])}</a></nav><div class="lang" aria-label="{e(u['lang'])}">{sw}</div></div></header><main id="main">{body}</main><footer><p>{e(u['footer'])}</p></footer>{ld}</body></html>'''
def write(p,s):
    os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'w').write(s)
def lj(o): return '<script type="application/ld+json">'+json.dumps(o,ensure_ascii=False)+'</script>'
urls=[]
def case_list(l,cur=None):
    c=D[l]['cases']
    return ''.join(f'<li><a href="/{l}/{s}/"><span class="code">WP-{i+1:02d}</span><span>{e(c[s]["nav"])}</span></a></li>' for i,s in enumerate(SLUGS) if s!=cur)
for l in LANGS:
    u=D[l]['ui']; c=D[l]['cases']
    # home
    org={"@context":"https://schema.org","@type":"ProfessionalService","name":"Wpcare","url":f"{SITE}/{l}/","inLanguage":l,"description":u['hero_p'],"offers":[{"@type":"Offer","name":u['offer_clean'],"price":"299","priceCurrency":"EUR"},{"@type":"Offer","name":u['offer_care'],"price":"49","priceCurrency":"EUR"}]}
    body=f'''<section class="hero"><div class="hero-t"><p class="tag">WP / 24H</p><h1>{e(u['hero_h1'])}</h1><p class="lead">{e(u['hero_p'])}</p><p class="price-big">299 &euro;</p><a class="btn" href="/{l}/start/">{e(u['cta'])}</a><p class="sub">{e(u['cta_sub'])}</p></div><aside class="monitor" aria-hidden="true"><b>WPCARE<span>MONITOR</span></b><svg viewBox="0 0 320 90"><path class="pulse" stroke="#E85D48" d="M0 52l18-6 10 14 14-34 12 38 16-26 12 8 14-14 10 20 8-10"/><path class="pulse" stroke="#B8E3D7" d="M134 50h28l8-14 10 40 10-30 8 4h22l8-8h54"/></svg><span class="st">STABLE</span></aside></section>
<section class="how"><h2>{e(u['how_h2'])}</h2><ol>{''.join(f'<li>{e(x)}</li>' for x in u['how'])}</ol></section>
<section id="cases"><h2>{e(u['symptoms_h2'])}</h2><ul class="cases">{case_list(l)}</ul></section>'''
    write(f'{OUT}/{l}/index.html',head(l,u['hero_h1'].split('.')[0]+' | Wpcare',u['hero_p'],'/')+chrome(l,'/',body,lj(org))); urls.append(f'/{l}/')
    # offer
    li=lambda a:''.join(f'<li>{e(x)}</li>' for x in a)
    body=f'''<section class="page"><h1>{e(u['offer_h1'])}</h1><div class="plans"><article><h2>{e(u['offer_clean'])}</h2><p class="price">{e(u['offer_clean_price'])}</p><ul>{li(u['offer_clean_list'])}</ul><a class="btn" href="/{l}/start/">{e(u['cta'])}</a></article><article class="alt"><h2>{e(u['offer_care'])}</h2><p class="price">{e(u['offer_care_price'])}</p><ul>{li(u['offer_care_list'])}</ul></article></div><p class="note">{e(u['offer_note'])}</p></section>'''
    write(f'{OUT}/{l}/offer/index.html',head(l,u['offer_h1']+' | Wpcare',u['offer_note'],'/offer/')+chrome(l,'/offer/',body)); urls.append(f'/{l}/offer/')
    body=f'''<section class="page start"><div class="start-h"><h1>{e(u['order_h1'])}</h1><p class="amt">{e(u['offer_clean_price'])}</p><p>{e(u['order_p'])}</p></div><form method="post" action="/checkout"><input type="hidden" name="lang" value="{l}"><label>{e(u['order_url'])}<input name="site" type="url" required placeholder="https://"></label><label class="care"><input type="checkbox" name="care" value="1"> {e(CARE[l])}</label><button class="btn" type="submit">{e(u['order_btn'])}</button></form></section>'''
    write(f'{OUT}/{l}/start/index.html',head(l,u['order_h1']+' | Wpcare',u['order_p'],'/start/')+chrome(l,'/start/',body).replace('<head>','<head>',1)); urls.append(f'/{l}/start/')
    for i,s in enumerate(SLUGS):
        k=c[s]
        faq=[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in k['faq']]
        ld=lj({"@context":"https://schema.org","@graph":[{"@type":"Article","headline":k['h1'],"inLanguage":l,"author":{"@type":"Organization","name":"Wpcare"},"mainEntityOfPage":f"{SITE}/{l}/{s}/"},{"@type":"FAQPage","mainEntity":faq},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Wpcare","item":f"{SITE}/{l}/"},{"@type":"ListItem","position":2,"name":k['nav'],"item":f"{SITE}/{l}/{s}/"}]}]})
        body=f'''<article class="case"><aside class="dossier"><p class="tag">WP-{i+1:02d}</p><p class="price-s">{e(u['offer_clean_price'])}</p><a class="btn" href="/{l}/start/">{e(u['cta'])}</a></aside><div class="txt"><h1>{e(k['h1'])}</h1><p class="lead">{e(k['intro'])}</p><h2>{e(u['causes'])}</h2><ul>{li(k['causes'])}</ul><h2>{e(u['steps'])}</h2><ol>{li(k['steps'])}</ol><h2>{e(u['faq'])}</h2>{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in k['faq'])}<p class="cta-row"><a class="btn" href="/{l}/start/">{e(u['cta'])}</a> <span class="sub">{e(u['cta_sub'])}</span></p><h2>{e(u['related'])}</h2><ul class="cases">{case_list(l,s)}</ul></div></article>'''
        write(f'{OUT}/{l}/{s}/index.html',head(l,k['h1']+' | Wpcare',k['meta'],f'/{s}/')+chrome(l,f'/{s}/',body,ld)); urls.append(f'/{l}/{s}/')
# root x-default
write(f'{OUT}/index.html','<!doctype html><meta charset="utf-8"><title>Wpcare</title><meta http-equiv="refresh" content="0;url=/en/"><link rel="canonical" href="'+SITE+'/en/">'+''.join(f'<a href="/{x}/">{x}</a> ' for x in LANGS))
def alt(p): return ''.join(f'<xhtml:link rel="alternate" hreflang="{x}" href="{SITE}/{x}{p}"/>' for x in LANGS)
sm='<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
for u_ in urls:
    p=u_[3:]
    sm+=f'<url><loc>{SITE}{u_}</loc>{alt(p)}</url>'
write(f'{OUT}/sitemap.xml',sm+'</urlset>')
write(f'{OUT}/robots.txt',f'User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
write(f'{OUT}/llms.txt',f'# Wpcare\nWordPress malware cleanup, 299 EUR excl. VAT, maintenance 49 EUR/month. Languages: {", ".join(LANGS)}.\n'+''.join(f'{SITE}{x}\n' for x in urls))
write(f'{OUT}/favicon.svg','<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#102C34"/><path d="M16 6v20M6 16h20" stroke="#F2E9D8" stroke-width="4"/><circle cx="16" cy="16" r="4" fill="#E4572E"/></svg>')
print(len(urls),'pages')
