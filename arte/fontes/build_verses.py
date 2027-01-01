import re,json,unicodedata
SRC='/tmp/blivre_src/x/BibliaLivre-master/textos/f4/tr/'
FILES={'Gênesis':'gen','Êxodo':'exod','Levítico':'lev','Números':'num','Deuteronômio':'deut','Josué':'jos','Juízes':'juiz','Rute':'rute','1 Samuel':'1sa','2 Samuel':'2sa','1 Reis':'1rs','2 Reis':'2rs','1 Crônicas':'1crn','2 Crônicas':'2crn','Esdras':'esd','Neemias':'nee','Ester':'est','Jó':'jo','Salmos':'sal','Provérbios':'prov','Eclesiastes':'ecl','Cântico dos Cânticos':'cant','Isaías':'isa','Jeremias':'jer','Lamentações':'lam','Ezequiel':'eze','Daniel':'dan','Oseias':'ose','Joel':'joel','Amós':'amos','Obadias':'oba','Jonas':'jon','Miqueias':'miq','Naum':'naum','Habacuque':'hab','Sofonias':'sof','Ageu':'ageu','Zacarias':'zac','Malaquias':'mal','Mateus':'mat','Marcos':'mar','Lucas':'luc','João':'joao','Atos':'atos','Romanos':'rom','1 Coríntios':'1cor','2 Coríntios':'2cor','Gálatas':'gal','Efésios':'efes','Filipenses':'fil','Colossenses':'col','1 Tessalonicenses':'1tes','2 Tessalonicenses':'2tes','1 Timóteo':'1tim','2 Timóteo':'2tim','Tito':'tito','Filemom':'flm','Hebreus':'heb','Tiago':'tiag','1 Pedro':'1ped','2 Pedro':'2ped','1 João':'1joao','2 João':'2joao','3 João':'3joao','Judas':'jud','Apocalipse':'apo'}
def load(code):
    t=open(SRC+code+'.txt',encoding='utf-8-sig').read()
    t=re.sub(r'\\fn.*?\\\*fn',' ',t,flags=re.S)
    V={}
    for m in re.finditer(r'\\v [^.\s]+\.(\d+)\.(\d+)\s*\n(.*?)(?=\\v |\Z)',t,re.S):
        txt=re.sub(r'\\\*?[a-z-]+\s*',' ',m.group(3));txt=re.sub(r'\s+',' ',txt).strip()
        V[(int(m.group(1)),int(m.group(2)))]=txt
    return V
cache={}
def verses(ref):
    """Aceita 'Livro 1-3', 'Livro 5', 'Livro 3-4, 12, 28' (capítulos) e 'Livro 1:1-2:25' (versículos)."""
    if ';' in ref:return [x for part in ref.split(';') for x in verses(part)]
    m=re.match(r'^(.+?) (\d.*)$',ref.strip()); b,rest=m.group(1),m.group(2)
    if b not in cache:cache[b]=load(FILES[b])
    V=cache[b];out=[]
    if ':' in rest:
        m=re.match(r'(\d+):(\d+)(?:-(?:(\d+):)?(\d+))?$',rest);c1,v1=int(m.group(1)),int(m.group(2));c2=int(m.group(3) or c1);v2=int(m.group(4) or v1)
        return [(b,c,v,t) for (c,v),t in sorted(V.items()) if (c1,v1)<=(c,v)<=(c2,v2)]
    chs=set()
    for seg in rest.split(','):
        x,_,y=seg.strip().partition('-');chs|=set(range(int(x),int(y or x)+1))
    return [(b,c,v,t) for (c,v),t in sorted(V.items()) if c in chs]
GOOD=['senhor','deus','coração','bem-aventurad','amor','ama','paz','confi','graça','fé','salva','luz','palavra','justo','justiça','alegr','misericórdia','força','esperança','refúgio','vida','sabedoria','pai','espírito','cristo','jesus','fiel','bondade','louv','eterno','socorro','caminho','verdade','perdo']
BAD=['perec','saudaç','indign','tremor','perseg','ódio','odiar','odeia','matar','mata','morte','morto','sangue','ira','furor','destru','inimig','maldi','prostitu','espada','queim','castig','vingan','ímpio','ímpios','demônio','adulter','nu ','nua','cadáver','abomina','extermin','ferir','fere','feriu','sodom','mulher estranha','escravo','cort','chor','maldade','soberb','iníquo','perver','morre','assass','tormento']
def norm(s):return s.lower()
import chave
KEYS=chave.parse()
def score(t,book):
    l=len(t);s=0
    if l<45 or l>190:return -99
    tl=norm(t)
    s+=sum(2 for g in GOOD if g in tl)
    s-=sum(5 for b in BAD if b in tl)
    s-=abs(l-110)/40
    if not re.search(r'[.!?]$',t):s-=3
    if re.match(r'^[a-zçãéêíóú]',t):s-=4
    if re.match(r'^(E |Mas |Porque |Pois |Então |Por isso)',t):s-=1.5
    if t.count(':')>1 or '“' in t[:3]:s-=1
    names=[w for w in re.findall(r'\b[A-ZÁÉÍÓÚÂÊÔÃÕ][a-zà-ú]+',t[1:]) if w not in('Deus','Senhor','Cristo','Espírito','Pai','Filho','Santo','Aleluia','Amém','Jesus')];s-=len(names)*1.6
    if re.search(r'\b(disse|dizendo|respondeu|perguntou|falou)\b',tl):s-=2.5
    if t.endswith('?'):s-=2.5
    if re.search(r'\b(y|el|los|las|que no)\b',t):s-=20
    s-=sum(5 for w in ('quebr','despedaç','ferro','feri','golpe','maligno','blasfêm','não vos perdoará','não será perdoad','não lhe será','cegos','gado','casco','abismo','eunuco','circunc','sacrifíc','holocaust','ofert','bode','carneiro','novilho','diabo','tentado','guisado','caça','morra','se não perdoardes','palpita','consumidos','ventre') if w in tl)
    if re.search(r'^(Graça|Haja convosco|A todos que estais|Para (Timóteo|Tito)|Paz seja com)',t):s-=14
    if re.search(r'\bgerou\b|\b\d+\b|mil|centos',tl):s-=6
    # fala de ímpios, zombadores ou de dúvida não serve como versículo do dia
    if re.search(r'(diz em seu coração|dizem|disseram|não há deus|deus se esqueceu|nunca verá|até quando|por que me|por que tu)',tl):s-=12
    s-=sum(4 for w in ('esquec','escond','tolo','insensat','zomba','escarne','soberb','orgulh','mentir','mentiros','engan','perverso','maus','iníquo','malfeitor','cilada','laço','armadilha','adúlter','preguiç','vergonha','choro','gemido','lágrima') if w in tl)
    s+=sum(1.5 for w in ('jesus','cristo','espírito','graça','salvação','perdo','esperança','fiel','confia','eterno','vida eterna','alegria','bendito','louvai','louvarei') if w in tl)
    s+={'Salmos':3,'Provérbios':2}.get(book,0)
    if book in('Romanos','1 Coríntios','2 Coríntios','Gálatas','Efésios','Filipenses','Colossenses','1 Tessalonicenses','2 Tessalonicenses','1 Timóteo','2 Timóteo','Tito','Hebreus','Tiago','1 Pedro','2 Pedro','1 João','Isaías'):s+=1.5
    return s
def vscore(b,c,v,t):
    if (b,c,v) in KEYS and len(t)<=280:
        return 30-abs(len(t)-120)/60-(8 if re.search(r'\b(disse|dizendo|respondeu)\b',t.lower()) else 0)
    return score(t,b)
PT=json.loads(re.search(r'<script type="application/json" id="plan">(.*?)</script>',open('/home/claude/lar-diario/index.html',encoding='utf-8').read(),re.S).group(1))
out=[];low=0
for row in PT:
    cands=[]
    for ref in row[1:]:
        best=sorted(((vscore(b,c,v,t),b,c,v,t) for b,c,v,t in verses(ref)),reverse=True)[:5]
        cands+= [x for x in best if x[0]>-2]
    cands=sorted(cands,reverse=True)
    pick=[]
    seen=set()
    for s,b,c,v,t in cands:
        if (b,c,v) not in KEYS and s<5 and pick: continue
        if len(pick)>0 and abs(c-int(pick[-1][0].split(' ')[-1].split(':')[0]))==0 and (b+' '+str(c)) in [p[0].rsplit(':',1)[0] for p in pick] and len(cands)>4:continue
        t=re.sub(r'\s*(Salmo|Cântico|Oração|Masquil|Mictão)\b[^.]*:?$','',t).strip()
        t=re.sub(r'([.;:!?,])([A-ZÁÉÍÓÚÂÊÔa-zá-ú])',r'\1 \2',t)
        t=re.sub(r'\s+([.,;:!?])',r'\1',t)
        t=re.sub(r'\s+(?:[1-3] )?[A-ZÁÉÍÓÚ][a-zá-ú]+ \d+:[\d,:\-]+\.?$','',t).strip()
        t=t[0].upper()+t[1:].replace('”','').replace('“','').strip()
        pick.append([b+' '+str(c)+':'+str(v),t]);seen.add(b)
        if len(pick)==3:break
    if not pick:low+=1; pick=[x for x in out[-1]] if out else []
    out.append(pick)
json.dump(out,open('/tmp/edit/v7/versiculos.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('days',len(out),'empty',low)
for i in (0,1,6,100,200,364):print(i+1,out[i])
