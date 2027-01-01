import re, json
p = '/home/claude/lar-diario/index.html'
s = open(p).read()
m = re.search(r'(<script id="appjs">)(.*?)(</script>)', s, re.S)
js = m.group(2)
L = js.split('\n')
assert L[48].startswith(' const head=') and L[63].startswith(" document.getElementById('app').innerHTML")
idx = json.load(open('/tmp/edit/v7/bookidx.json'))

newrender = open('/tmp/edit/v3render.js').read().rstrip('\n')
L[48:64] = newrender.split('\n')
js = '\n'.join(L)


def rep(a, b):
    global js
    assert js.count(a) == 1, (a[:70], js.count(a))
    js = js.replace(a, b)


helpers = open('/tmp/edit/v3helpers.js').read().replace('__BK__', json.dumps(idx, ensure_ascii=False, separators=(',', ':')))
rep("/* Janela de baixo: leitura e confirmações. */", helpers + "\n/* Janela de baixo: leitura e confirmações. */")

# leitor dentro do app
a = js.find('function openReader(i,j){')
b = js.find(" if(!openSheet(html))open(bgUrl(ref,last),'_blank','noopener')}", a)
b = js.find('\n', b)
js = js[:a] + open('/tmp/edit/v3reader.js').read().rstrip('\n') + js[b:]

rep("function openSheet(html){if(!sheet){sheet=document.createElement('dialog');sheet.className='sheet';document.body.appendChild(sheet);",
    "function openSheet(html,cls){if(!sheet){sheet=document.createElement('dialog');document.body.appendChild(sheet);sheet.addEventListener('close',()=>{stopSpeak();rdState=null});")
rep("if(typeof sheet.showModal!=='function')return false;sheet.innerHTML=",
    "if(typeof sheet.showModal!=='function')return false;sheet.className='sheet'+(cls?' '+cls:'');sheet.innerHTML=")

rep(" else if(d.read){openReader(sel,+d.read)}", open('/tmp/edit/v3clicks.js').read().rstrip('\n'))
rep(" else if('start' in d){const c=document.getElementById('dia');if(c)c.scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'})}",
    " else if('start' in d){const fr=ls.get('lardiario.seen')!=='1';ls.set('lardiario.seen','1');render();scrollTo(0,0);if(fr)onboard()}")
rep(" else if(d.sel){sel=+d.sel;render();document.getElementById('dia').scrollIntoView({behavior:reduce?'auto':'smooth',block:'start'})}",
    " else if(d.sel){sel=+d.sel;render();document.getElementById('dia').scrollIntoView({behavior:'auto',block:'start'})}")
rep("\nrender();\nif(FIREBASE_CONFIG", "\napplyZoom();render();\nif(FIREBASE_CONFIG")
rep("el.innerHTML='<div class=\"instbox\"><p><b>Instale o LAR Diário</b></p>'+(deferred?'<button class=\"done\" data-install>Instalar app</button>'",
    "el.innerHTML='<h4>Colocar o LAR Diário na tela do celular</h4>'+(deferred?'<button class=\"big\" data-install>Instalar o app</button>'")
rep(":'<p>No menu do navegador (⋮), toque em “Instalar app” ou “Adicionar à tela inicial”.</p>')+'</div>'}",
    ":'<p class=\"sub\">Assim ele abre com um toque, como um aplicativo.</p>')+(deferred?'':'<button class=\"big alt\" data-installgo>Ver o passo a passo</button>')}")
# teclado: não trocar de dia com o leitor aberto
s = s[:m.start(2)] + js + s[m.end(2):]
open(p, 'w').write(s)
print('ok')
