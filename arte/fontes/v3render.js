 const ny=oldYear()?'<div class="newyear" role="region" aria-label="Ano novo"><p><b>Feliz '+YEAR+'!</b></p><p>Quer começar a leitura do ano do zero? O que você marcou em '+state.y+' fica guardado.</p><div class="acts"><button class="done" data-newyear="fresh">Começar '+YEAR+' do zero</button><button data-newyear="keep">Continuar de onde parei</button></div></div>':'';
 const seen=ls.get('lardiario.seen')==='1';
 const bar='<header class="bar2"><div class="wrap b2"><img class="b2s" src="brand/selo-branco.png" alt="" width="38" height="38"><div class="b2t"><b>LAR Diário</b><span>Leitura da Bíblia em '+state.y+'</span></div><div class="zm" role="group" aria-label="Tamanho da letra"><button data-zoom="-1" aria-label="Diminuir a letra"'+(zi===0?' disabled':'')+'>A−</button><button data-zoom="1" aria-label="Aumentar a letra"'+(zi===ZOOMS.length-1?' disabled':'')+'>A+</button></div></div></header>';
 const wa=i=>'https://api.whatsapp.com/send?text='+encodeURIComponent(shareText(i));
 const isToday=sel===ti,one=nTot(sel)===1;
 const whenTxt=isToday?'Hoje, '+esc(wday(sel)):(ti<0&&sel===0?'A leitura começa em 1º de janeiro de '+state.y:esc(cap(wday(sel))));
 const reads=r.slice(1).map((x,j)=>{const on=mask(sel)>>j&1;
  return '<li class="rd2'+(on?' on':'')+'"><span class="lb">'+labFor(x)+(on&&!one?' · lida ✓':'')+'</span><span class="ps">'+esc(x)+'</span><div class="rb"><button class="big" data-read="'+j+'">'+BOOK+'Ler agora</button><button class="big alt" data-listen="'+j+'">'+SPK+'Ouvir</button></div>'+(one?'':'<button class="part2'+(on?' on':'')+'" data-part="'+j+'" aria-pressed="'+!!on+'"><i aria-hidden="true">'+(on?'✓':'')+'</i>'+(on?'Esta leitura está marcada':'Marcar só esta leitura')+'</button>')+'</li>'}).join('');
 const card='<div class="wrap"><section class="card2" id="dia" aria-live="polite">'+ny
  +'<div class="nav2"><button data-go="-1"'+(sel===0?' disabled':'')+'>‹ Dia anterior</button><button data-go="1"'+(sel===364?' disabled':'')+'>Próximo dia ›</button></div>'
  +(sel!==(ti>=0?ti:0)?'<button class="tdy2" data-today>'+(ti>=0?'Voltar para hoje':'Voltar para o dia 1')+'</button>':'')
  +'<p class="when2">'+whenTxt+'</p><h2>Dia '+(sel+1)+' <span>de 365</span></h2><p class="dt2">'+esc(label(sel))+'</p><ul class="reads2">'+reads+'</ul>'
  +(rd?'<div class="doneb"><p class="ok2">✓ '+(isToday?'Leitura de hoje feita.':'Leitura deste dia feita.')+' Que Deus abençoe!</p><button class="big st" data-share>'+STATUSI+'Postar nos meus status do WhatsApp</button><a class="big alt wa2" target="_blank" rel="noopener" href="'+wa(sel)+'">'+WAICON+'Mandar a leitura para alguém</a><button class="undo" data-tog="'+sel+'">Desmarcar este dia</button></div>'
  :'<button class="main2" data-tog="'+sel+'">'+(isToday?'Já li hoje ✓':'Já li este dia ✓')+'</button>'+(one?'':'<p class="hint2">Leu só uma parte? Use “Marcar só esta leitura”, acima.</p>')+'<a class="big alt wa2" target="_blank" rel="noopener" href="'+wa(sel)+'">'+WAICON+'Mandar a leitura para alguém</a>')
  +'<p class="note" id="msg" role="status"></p></section></div>';
 const prog='<section class="wrap prog"><p>Você leu <b>'+total+'</b> de 365 dias'+(sk>1?'. São <b>'+sk+'</b> dias seguidos!':'.')+'</p><div class="pbar" aria-hidden="true"><i style="width:'+pct+'%"></i></div><div class="more2"><button class="big alt" data-year aria-expanded="'+showYear+'">'+(showYear?'Fechar meu ano':'Ver meu ano')+'</button><button class="big alt" data-more aria-expanded="'+showMore+'">'+(showMore?'Fechar opções':'Mais opções')+'</button></div></section>';
 let year='';
 if(showYear){year='<section class="wrap"><div class="sec2" id="ano"><h3>Meu ano</h3><p class="sub">Toque num mês para ver os dias. Toque num dia para abrir a leitura.</p><div class="mg2">';
  for(let m=0;m<12;m++){const md=PLAN.filter(p=>+p[0].slice(0,2)===m+1),done=md.filter(p=>readIn(state.p,PLAN.indexOf(p))).length;
   year+='<button class="'+(m===mon?'on':'')+(done===md.length?' full':'')+'" data-mon="'+m+'" aria-expanded="'+(m===mon)+'">'+cap(MES[m])+'<small>'+done+' de '+md.length+' dias</small></button>'}
  year+='</div>';
  if(mon>=0){year+='<h4 class="mh">'+cap(MES[mon])+'</h4><div class="dls">';PLAN.forEach((p,i)=>{if(+p[0].slice(0,2)!==mon+1)return;const ok=isRead(i);
   year+='<button class="dl'+(ok?' ok':'')+(i===ti?' hj':'')+'" data-sel="'+i+'"><span><b>'+esc(label(i))+(i===ti?' · hoje':'')+'</b><small>'+esc(p.slice(1).join(' · '))+'</small></span><em aria-label="'+(ok?'lido':'')+'">'+(ok?'✓':(mask(i)?nParts(i)+'/'+nTot(i):''))+'</em></button>'});year+='</div>'}
  year+='</div></section>'}
 let more='';
 if(showMore){
  more='<section class="wrap"><div class="sec2" id="opcoes"><h3>Mais opções</h3>'
  +'<div class="opt2"><h4>Letra e cores</h4><div class="row2"><button class="big alt" data-zoom="-1"'+(zi===0?' disabled':'')+'>A− Letra menor</button><button class="big alt" data-zoom="1"'+(zi===ZOOMS.length-1?' disabled':'')+'>A+ Letra maior</button></div><button class="big alt" data-themetg>'+(dark?SUN+'Usar fundo claro':MOON+'Usar fundo escuro')+'</button></div>'
  +(acct==='off'?'':'<div class="opt2"><h4>Guardar meu progresso</h4><p class="sub">Opcional. Entre com a sua conta Google para não perder as marcações se trocar de celular.</p>'+acctBar()+'</div>')
  +'<div class="opt2" id="inst"></div>'
  +'<div class="opt2"><h4>Passar para outro celular</h4><p class="sub">'+(who?'Seu progresso já está guardado na sua conta Google. No celular novo, é só entrar com a mesma conta.':'Salve um arquivo com o seu progresso e abra esse arquivo no celular novo.')+'</p><div class="row2"><button class="big alt" data-exp>Salvar arquivo</button><label class="big alt imp">Abrir arquivo<input type="file" accept=".json,application/json" id="impf" hidden></label></div></div>'
  +'<div class="opt2"><h4>Outra tradução</h4><p class="sub">O texto do app é da Bíblia Livre. Na tela de leitura, embaixo, há links para abrir a mesma passagem na NVI ou na NTLH, no site Bible Gateway.</p></div>'
  +'<div class="opt2"><h4>Marcações</h4>'+(ti>0?'<button class="big alt" data-ask="ate">Marcar todos os dias antes de hoje</button>':'')+'<button class="big alt dang" data-ask="zero">Apagar todas as marcações</button></div>'
  +'<div class="opt2"><button class="big alt" data-intro>Ver a tela de boas-vindas</button></div>'
  +(acct==='off'?'':'<div class="opt2"><h4>Privacidade</h4><p class="sub">Quem entra com Google tem o nome, o e-mail e as marcações guardados no Firebase, do Google, só para salvar o progresso. Quem não entra fica com tudo só neste celular.</p>'+(who?'<button class="big alt dang" data-ask="apagar">Apagar meus dados da nuvem</button>':'')+'</div>')
  +'<div class="opt2"><p class="sub">Plano cronológico do Projeto Timóteo (projetotimoteo.org.br). Texto bíblico e versículos da arte: Bíblia Livre (BLIVRE), © Diego Santos, Mario Sérgio e Marco Teles, licença Creative Commons Atribuição 3.0 Brasil.</p><a class="big alt" href="https://www.instagram.com/lar.sede/" target="_blank" rel="noopener">'+IG+'Instagram da LAR</a></div></div></section>'}
 const sign='<div class="wrap sign2">LAR · Lugar de Adoração no Reino</div>';
 document.getElementById('app').innerHTML=(seen?'':intro)+bar+card+prog+year+more+sign;
