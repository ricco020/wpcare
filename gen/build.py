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
NEXT={
'en':('What happens next',['Pay securely by card through Stripe.','We email you, at the address you gave Stripe, to agree a safe way to share access.','We clean the site and check it against Google Safe Browsing.','You receive a written report of what was found and fixed.'],'Card payment by Stripe. Written report included. No lost-ranking promises.'),
'fr':('Ce qui se passe ensuite',['Paiement sécurisé par carte via Stripe.','Nous vous écrivons à l\'adresse donnée à Stripe pour convenir d\'un moyen sûr de partager les accès.','Nous nettoyons le site et le vérifions avec Google Safe Browsing.','Vous recevez un rapport écrit de ce qui a été trouvé et corrigé.'],'Paiement par carte via Stripe. Rapport écrit inclus. Aucune promesse de récupération du positionnement.'),
'es':('Qué pasa después',['Pago seguro con tarjeta a través de Stripe.','Le escribimos al correo que dio a Stripe para acordar una forma segura de compartir los accesos.','Limpiamos el sitio y lo comprobamos con Google Safe Browsing.','Recibe un informe escrito de lo encontrado y corregido.'],'Pago con tarjeta por Stripe. Informe escrito incluido. Sin promesas de recuperar posiciones.'),
'de':('Wie es danach weitergeht',['Sichere Kartenzahlung über Stripe.','Wir schreiben Ihnen an die bei Stripe angegebene Adresse, um einen sicheren Weg für die Zugangsdaten zu vereinbaren.','Wir bereinigen die Seite und prüfen sie mit Google Safe Browsing.','Sie erhalten einen schriftlichen Bericht über Funde und Korrekturen.'],'Kartenzahlung über Stripe. Schriftlicher Bericht inklusive. Keine Ranking-Versprechen.'),
'it':('Cosa succede dopo',['Pagamento sicuro con carta tramite Stripe.','Le scriviamo all\'indirizzo dato a Stripe per concordare un modo sicuro di condividere gli accessi.','Puliamo il sito e lo verifichiamo con Google Safe Browsing.','Riceve un rapporto scritto di cosa è stato trovato e corretto.'],'Pagamento con carta tramite Stripe. Rapporto scritto incluso. Nessuna promessa sul posizionamento.'),
'pt':('O que acontece a seguir',['Pagamento seguro por cartão via Stripe.','Escrevemos para o email dado ao Stripe para combinar uma forma segura de partilhar os acessos.','Limpamos o site e verificamo-lo com o Google Safe Browsing.','Recebe um relatório escrito do que foi encontrado e corrigido.'],'Pagamento por cartão via Stripe. Relatório escrito incluído. Sem promessas de recuperar posições.')}
def nxt(l):
    t,st,tr=NEXT[l]
    return f'<section class="next"><h2>{e(t)}</h2><ol>'+''.join(f'<li>{e(x)}</li>' for x in st)+'</ol></section>',f'<p class="trust">{e(tr)}</p>'
REP={
'en':('What the written report contains','This is the structure you receive after a cleanup. It is a format, not a client case: we publish no client names and no invented results.',['Scope: site address, WordPress and PHP versions, date and time of intake.','Files: every infected or modified file with its path, what it did and what we did about it.','Database: rogue admin users, injected options or posts, suspicious scheduled tasks.','Actions: what was removed, what was restored, which passwords, keys and salts were reset.','Verification: Google Safe Browsing status and a fresh scan after cleanup.','Remaining risks: outdated plugins or themes and the order to update them.'],'See the offer'),
'fr':('Ce que contient le rapport écrit','Voici la structure du rapport remis après un nettoyage. C\'est un format, pas un cas client : nous ne publions ni nom de client ni résultat inventé.',['Périmètre : adresse du site, versions de WordPress et de PHP, date et heure de prise en charge.','Fichiers : chaque fichier infecté ou modifié avec son chemin, ce qu\'il faisait et ce que nous avons fait.','Base de données : comptes administrateur inconnus, options ou articles injectés, tâches planifiées suspectes.','Actions : ce qui a été supprimé, restauré, et les mots de passe, clés et sels réinitialisés.','Vérification : statut Google Safe Browsing et nouvelle analyse après nettoyage.','Risques restants : extensions ou thèmes obsolètes et l\'ordre de mise à jour.'],'Voir l\'offre'),
'es':('Qué contiene el informe escrito','Esta es la estructura del informe que recibe tras una limpieza. Es un formato, no un caso de cliente: no publicamos nombres de clientes ni resultados inventados.',['Alcance: dirección del sitio, versiones de WordPress y PHP, fecha y hora de recepción.','Archivos: cada archivo infectado o modificado con su ruta, lo que hacía y lo que hicimos.','Base de datos: usuarios administradores desconocidos, opciones o entradas inyectadas, tareas programadas sospechosas.','Acciones: lo eliminado, lo restaurado y las contraseñas, claves y sales restablecidas.','Verificación: estado en Google Safe Browsing y un nuevo análisis tras la limpieza.','Riesgos restantes: plugins o temas desactualizados y el orden para actualizarlos.'],'Ver la oferta'),
'de':('Was der schriftliche Bericht enthält','Das ist die Struktur des Berichts nach einer Bereinigung. Es ist ein Format, kein Kundenfall: Wir veröffentlichen keine Kundennamen und keine erfundenen Ergebnisse.',['Umfang: Adresse der Seite, WordPress- und PHP-Version, Datum und Uhrzeit der Übernahme.','Dateien: jede infizierte oder geänderte Datei mit Pfad, ihrer Wirkung und unserer Maßnahme.','Datenbank: unbekannte Administratoren, eingeschleuste Optionen oder Beiträge, verdächtige geplante Aufgaben.','Maßnahmen: was entfernt und was wiederhergestellt wurde, welche Passwörter, Schlüssel und Salts zurückgesetzt wurden.','Prüfung: Status bei Google Safe Browsing und ein neuer Scan nach der Bereinigung.','Restrisiken: veraltete Plugins oder Themes und die Reihenfolge der Updates.'],'Zum Angebot'),
'it':('Cosa contiene il rapporto scritto','Questa è la struttura del rapporto che riceve dopo una pulizia. È un formato, non un caso cliente: non pubblichiamo nomi di clienti né risultati inventati.',['Ambito: indirizzo del sito, versioni di WordPress e PHP, data e ora della presa in carico.','File: ogni file infetto o modificato con il suo percorso, cosa faceva e cosa abbiamo fatto.','Database: utenti amministratori sconosciuti, opzioni o articoli iniettati, attività pianificate sospette.','Azioni: cosa è stato rimosso, ripristinato e quali password, chiavi e salt sono stati reimpostati.','Verifica: stato su Google Safe Browsing e nuova scansione dopo la pulizia.','Rischi residui: plugin o temi obsoleti e l\'ordine di aggiornamento.'],'Vedi l\'offerta'),
'pt':('O que contém o relatório escrito','Esta é a estrutura do relatório que recebe após uma limpeza. É um formato, não um caso de cliente: não publicamos nomes de clientes nem resultados inventados.',['Âmbito: endereço do site, versões do WordPress e do PHP, data e hora de receção.','Ficheiros: cada ficheiro infetado ou modificado com o seu caminho, o que fazia e o que fizemos.','Base de dados: administradores desconhecidos, opções ou artigos injetados, tarefas agendadas suspeitas.','Ações: o que foi removido, restaurado e que palavras-passe, chaves e salts foram redefinidos.','Verificação: estado no Google Safe Browsing e nova análise após a limpeza.','Riscos restantes: plugins ou temas desatualizados e a ordem de atualização.'],'Ver a oferta'),
}
SEC={'en':{'signs':'How to recognise it','pro':'When to call a professional','included':'What the 299 EUR cleanup covers for this case'},
'fr':{},'es':{},'de':{},'it':{},'pt':{}}
def sec(l,key,k,kind):
    if key not in k or key not in SEC.get(l,{}): return ''
    h=f'<h2>{e(SEC[l][key])}</h2>'
    if kind=='p': return h+f'<p>{e(k[key])}</p>'
    return h+'<ul>'+''.join(f'<li>{e(x)}</li>' for x in k[key])+'</ul>'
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
    body=f'''<section class="page"><h1>{e(u['offer_h1'])}</h1><div class="plans"><article><h2>{e(u['offer_clean'])}</h2><p class="price">{e(u['offer_clean_price'])}</p><ul>{li(u['offer_clean_list'])}</ul><a class="btn" href="/{l}/start/">{e(u['cta'])}</a></article><article class="alt"><h2>{e(u['offer_care'])}</h2><p class="price">{e(u['offer_care_price'])}</p><ul>{li(u['offer_care_list'])}</ul></article></div>{nxt(l)[1]}<p class="note">{e(u['offer_note'])}</p><p class="note"><a href="/{l}/report/">{e(REP[l][0])}</a></p></section>'''
    write(f'{OUT}/{l}/offer/index.html',head(l,u['offer_h1']+' | Wpcare',u['offer_note'],'/offer/')+chrome(l,'/offer/',body)); urls.append(f'/{l}/offer/')
    rp=REP[l]
    body=f'''<section class="page"><h1>{e(rp[0])}</h1><p class="lead">{e(rp[1])}</p><ol>{li(rp[2])}</ol><a class="btn" href="/{l}/start/">{e(u['cta'])}</a> <p class="note"><a href="/{l}/offer/">{e(rp[3])}</a></p></section>'''
    write(f'{OUT}/{l}/report/index.html',head(l,rp[0]+' | Wpcare',rp[1],'/report/')+chrome(l,'/report/',body)); urls.append(f'/{l}/report/')
    body=f'''<section class="page start"><div class="start-h"><h1>{e(u['order_h1'])}</h1><p class="amt">{e(u['offer_clean_price'])}</p><p>{e(u['order_p'])}</p></div><form method="post" action="/checkout"><input type="hidden" name="lang" value="{l}"><label>{e(u['order_url'])}<input name="site" type="url" required placeholder="https://"></label><label class="care"><input type="checkbox" name="care" value="1"> {e(CARE[l])}</label><button class="btn" type="submit">{e(u['order_btn'])}</button></form>{nxt(l)[1]}{nxt(l)[0]}</section>'''
    write(f'{OUT}/{l}/start/index.html',head(l,u['order_h1']+' | Wpcare',u['order_p'],'/start/')+chrome(l,'/start/',body).replace('<head>','<head>',1)); urls.append(f'/{l}/start/')
    for i,s in enumerate(SLUGS):
        k=c[s]
        faq=[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in k['faq']]
        ld=lj({"@context":"https://schema.org","@graph":[{"@type":"Article","headline":k['h1'],"inLanguage":l,"author":{"@type":"Organization","name":"Wpcare"},"mainEntityOfPage":f"{SITE}/{l}/{s}/"},{"@type":"FAQPage","mainEntity":faq},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Wpcare","item":f"{SITE}/{l}/"},{"@type":"ListItem","position":2,"name":k['nav'],"item":f"{SITE}/{l}/{s}/"}]}]})
        body=f'''<article class="case"><aside class="dossier"><p class="tag">WP-{i+1:02d}</p><p class="price-s">{e(u['offer_clean_price'])}</p><a class="btn" href="/{l}/start/">{e(u['cta'])}</a></aside><div class="txt"><h1>{e(k['h1'])}</h1><p class="lead">{e(k['intro'])}</p>{sec(l,'signs',k,'ul')}<h2>{e(u['causes'])}</h2><ul>{li(k['causes'])}</ul><h2>{e(u['steps'])}</h2><ol>{li(k['steps'])}</ol>{sec(l,'pro',k,'p')}{sec(l,'included',k,'p')}<h2>{e(u['faq'])}</h2>{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in k['faq'])}<p class="cta-row"><a class="btn" href="/{l}/start/">{e(u['cta'])}</a> <span class="sub">{e(u['cta_sub'])}</span></p><h2>{e(u['related'])}</h2><ul class="cases">{case_list(l,s)}</ul></div></article>'''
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
