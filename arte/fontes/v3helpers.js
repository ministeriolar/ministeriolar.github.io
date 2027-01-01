/* Versão simples: tamanho da letra, leitura dentro do app (Bíblia Livre) e leitura em voz alta. */
const ZOOMS=[1,1.12,1.25,1.4];let zi=parseInt(ls.get('lardiario.zoom')||'0',10);if(!(zi>=0&&zi<ZOOMS.length))zi=0;
function applyZoom(){document.documentElement.style.setProperty('--zoom',ZOOMS[zi]);document.body.style.zoom=ZOOMS[zi]}
let showYear=false,showMore=false;
const SPK='<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 5 6 9H3v6h3l5 4z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M18.5 5.5a9 9 0 0 1 0 13"/></svg>';
const BK=__BK__;
const bookCache={};
const loadBook=b=>bookCache[b]||(bookCache[b]=fetch('biblia/'+BK[b]+'.json').then(r=>{if(!r.ok)throw 0;return r.json()}).catch(e=>{delete bookCache[b];throw e}));
const parseRef=ref=>ref.split(';').map(x=>{const m=x.trim().match(/^(.+?)\s+(\d.*)$/),chs=[];m[2].split(',').forEach(g=>{const [a,z]=g.trim().split('-').map(Number);for(let c=a;c<=(z||a);c++)chs.push(c)});return {b:m[1],chs}});
let rdState=null,spk=false;
function ptVoice(){const vs=speechSynthesis.getVoices();return vs.find(v=>/^pt[-_]BR/i.test(v.lang))||vs.find(v=>/^pt/i.test(v.lang))||null}
function setSpk(t){const s=document.querySelector('[data-speak] span');if(s)s.textContent=t}
function stopSpeak(){spk=false;try{if('speechSynthesis' in window)speechSynthesis.cancel()}catch(e){}setSpk('Ouvir a leitura')}
function speak(){const note=t=>{const e=document.getElementById('rmsg');if(e)e.textContent=t};
 if(!('speechSynthesis' in window)){note('Este celular não tem leitura em voz alta.');return}
 if(spk){stopSpeak();return}
 if(!rdState||!rdState.plain){note('Espere o texto carregar e toque de novo.');return}
 spk=true;setSpk('Parar de ouvir');let k=0;
 const next=()=>{if(!spk||!rdState||k>=rdState.plain.length){spk=false;setSpk('Ouvir de novo');return}
  const u=new SpeechSynthesisUtterance(rdState.plain[k++]);u.lang='pt-BR';const v=ptVoice();if(v)u.voice=v;u.rate=.92;u.onend=next;u.onerror=()=>{spk=false;setSpk('Ouvir a leitura')};speechSynthesis.speak(u)};
 next()}
function onboard(){openSheet('<p class="sk">Bem-vindo ao LAR Diário</p><h3>É simples assim</h3><ol class="ob"><li><b>1</b><span>Toque em <strong>Ler agora</strong> para abrir a leitura do dia. Se preferir, toque em <strong>Ouvir</strong>.</span></li><li><b>2</b><span>Quando terminar, toque em <strong>Já li hoje</strong>.</span></li><li><b>3</b><span>Se quiser, poste nos seus status do WhatsApp para animar os irmãos.</span></li></ol><button class="main2" data-close>Entendi, vamos ler</button>')}
