import json,re
R=json.load(open('/tmp/edit/crono/raw.json'))
AB={'Sl':'Salmos','Nm':'Números','Dt':'Deuteronômio','Sm':'Samuel','Cr':'Crônicas','Rs':'Reis','Mt':'Mateus','Mc':'Marcos','Lc':'Lucas','Cl':'Colossenses','Fm':'Filemom','Oséias':'Oseias','Cânticos':'Cântico dos Cânticos'}
BOOKS=set("Gênesis Êxodo Levítico Números Deuteronômio Josué Juízes Rute Esdras Neemias Ester Jó Salmos Provérbios Eclesiastes Isaías Jeremias Lamentações Ezequiel Daniel Oseias Joel Amós Obadias Jonas Miqueias Naum Habacuque Sofonias Ageu Zacarias Malaquias Mateus Marcos Lucas João Atos Romanos Gálatas Efésios Filipenses Colossenses Tito Filemom Hebreus Tiago Judas Apocalipse".split())|{'1 Samuel','2 Samuel','1 Reis','2 Reis','1 Crônicas','2 Crônicas','Cântico dos Cânticos','1 Coríntios','2 Coríntios','1 Tessalonicenses','2 Tessalonicenses','1 Timóteo','2 Timóteo','1 Pedro','2 Pedro','1 João','2 João','3 João'}
out=[];mx=0
for k,v in R:
    parts=[]
    for p in v.split(';'):
        p=p.strip()
        m=re.match(r'^(\d?)\s*([A-Za-zÀ-ú]+)\s+(\d.*)$',p)
        assert m,(k,p)
        n,b,rest=m.groups(); b=AB.get(b,b); book=(n+' '+b) if n else b
        assert book in BOOKS,(k,book)
        rest=re.sub(r'\s*,\s*',', ',rest).strip()
        parts.append(book+' '+rest)
    mx=max(mx,len(parts)); out.append([k]+parts)
print('max parts',mx, sum(len(r)-1 for r in out))
json.dump(out,open('/tmp/edit/crono/plan.json','w'),ensure_ascii=False,separators=(',',':'))
for r in out[:3]+out[125:152:6]+out[198:201]:print(r)
