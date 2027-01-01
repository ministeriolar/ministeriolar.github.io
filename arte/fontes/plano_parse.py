import re, json, subprocess
PDF='/mnt/user-data/uploads/a278c878-Leitura-Anual-da-Biblia-Cronologica-segunda-opcao-por-capitulos.pdf'
txt=subprocess.run(['pdftotext','-layout',PDF,'-'],capture_output=True,text=True).stdout
pages=txt.split('\f')
ent=re.compile(r'(\d{1,2})\s*-\s+(\S.*?)(?=\s{3,}|$)')
cols_all=[]
for pg in pages:
    lines=pg.split('\n')
    # posições de coluna: onde começam os nomes dos meses/entradas
    starts=sorted(set(m.start() for l in lines for m in re.finditer(r'(?:(?<=\s{2})|^)(\d{2}\s*-\s)',l)))
    # agrupa em 4 colunas
    cl=[]
    for s in starts:
        if not cl or s-cl[-1][-1]>8: cl.append([s])
        else: cl[-1].append(s)
    cstart=[c[0] for c in cl]
    if len(cstart)<4: continue
    cols=[[] for _ in cstart]
    for l in lines:
        for m in re.finditer(r'(\d{1,2})\s*-\s*(\S.*?)(?=\s{3,}|$)',l):
            x=m.start(); ci=max(i for i,c in enumerate(cstart) if x>=c-3)
            cols[ci].append([int(m.group(1)),m.group(2).strip()])
        # linha de continuação (sem número) dentro de uma coluna
        for m in re.finditer(r'(?:^|\s{3,})([A-ZÁÉ][a-zá-ú]+ [\d].*?)(?=\s{3,}|$)',l):
            x=m.start(1)
            if re.match(r'\s*\d{1,2}\s*-',l[max(0,x-6):x]): continue
            ci=max(i for i,c in enumerate(cstart) if x>=c-3)
            if cols[ci] and not re.search(r'\d{1,2}\s*-\s*$',l[:x]): cols[ci][-1][1]+=' '+m.group(1).strip()
    cols_all+=cols
seq=[e for c in cols_all for e in c]
MD=[31,28,31,30,31,30,31,31,30,31,30,31]
out=[];m=0;prev=0
for d,ref in seq:
    if d<=prev and prev>=MD[m] and d<=2: m+=1;prev=0
    if d!=prev+1: print('fix',m+1,prev,'->',d,ref); d=prev+1
    prev=d; out.append(['%02d-%02d'%(m+1,d),ref])
print(len(out), out[:3], out[-3:])
for i,(k,r) in enumerate(out):
    mm,dd=map(int,k.split('-'))
    assert dd<=MD[mm-1],k
json.dump(out,open('/tmp/edit/crono/raw.json','w'),ensure_ascii=False,indent=0)
