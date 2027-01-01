 else if(d.read){openReader(sel,+d.read)}
 else if(d.listen){try{if('speechSynthesis' in window)speechSynthesis.speak(new SpeechSynthesisUtterance(''))}catch(e){}openReader(sel,+d.listen,true)}
 else if('speak' in d){speak()}
 else if(d.finish){const [i,j]=d.finish.split(':').map(Number),k=PLAN[i][0],mm=((state.p[k]|0)&full(i))|(1<<j);state.p[k]=mm;if(mm===full(i)&&i===sel)offerArt=i;closeSheet();render();save(k);if(mm!==full(i))msg('Leitura marcada ✓ Falta '+(nTot(i)-nParts(i))+(nTot(i)-nParts(i)===1?' leitura':' leituras')+' para completar o dia.')}
 else if(d.zoom){zi=Math.min(ZOOMS.length-1,Math.max(0,zi+ +d.zoom));ls.set('lardiario.zoom',String(zi));applyZoom();render();document.querySelectorAll('.sheet [data-zoom]').forEach(x=>{x.disabled=+x.dataset.zoom<0?zi===0:zi===ZOOMS.length-1})}
 else if('year' in d){showYear=!showYear;if(!showYear)mon=-1;render();if(showYear)document.getElementById('ano').scrollIntoView({block:'start'})}
 else if('more' in d){showMore=!showMore;render();if(showMore)document.getElementById('opcoes').scrollIntoView({block:'start'})}
 else if('intro' in d){ls.set('lardiario.seen','0');showMore=false;render();scrollTo(0,0)}
