const group=STUDY,science=group==='science',main=document.getElementById('screen');
const allowed=document.getElementById('agree'),start=document.getElementById('start');
const closed=Date.now()>=Date.parse('2027-02-01T00:00:00Z');
const session=Array.from(crypto.getRandomValues(new Uint8Array(16)),x=>x.toString(16).padStart(2,'0')).join('');
const guided=(parseInt(session.slice(0,2),16)&1)===1, form='AB'[parseInt(session.slice(2,4),16)%2];
const cases=CASES.filter(t=>t.form===form).sort((a,b)=>a.pair-b.pair);
const answers=[],details=[];
const text=(s)=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const move=()=>{const h=main.querySelector('h1');h.tabIndex=-1;h.focus({preventScroll:true});window.scrollTo(0,0)};
function task(){
 const item=cases[answers.length],names=science?item.models.map(text):[];
 const opts=science?[['left',names[0]],['right',names[1]],['tie','Tie']]:[['pair','Yes, at least two'],['none','No, fewer than two']];
 const options=Object.fromEntries(opts);
 const pair=p=>names[0]+' +'+p[0]+' · '+names[1]+' +'+p[1];
 const total=mask=>{
   const points=[...item.base];
   item.rows.forEach((row,i)=>{if(mask&(1<<i)){const v=item.truth[i]?row.j:row.m;points[0]+=v[0];points[1]+=v[1]}});
   return names[0]+' '+points[0]+' · '+names[1]+' '+points[1]
 };
 const opened=[];let mask=0;
 const desc=science?'Open a checkpoint to see which scoring sheet counts for both models. Add its points to the starting scores. You can stop when the unopened checkpoints cannot change the result.':'Each row is a different recording. An automatic grade can be wrong. Only a confirmed pass counts. Decide whether the whole list contains at least two confirmed passes.';
 const instruction=science?'Which model finishes with the higher score?':'Are there at least two passes?';
 main.innerHTML='<p class="k">Fictional case '+(answers.length+1)+' of 3</p><h1>'+text(item.title)+'</h1><p>'+desc+'</p>'+
 (science?'<p class="start">Starting scores &nbsp; '+total(0)+'</p>':'')+
 '<div id="status" role="status" aria-live="polite"></div><div id="cards"></div>'+
 '<fieldset><legend>'+instruction+'</legend><div class="choice">'+opts.map(([id,n])=>'<label><input type="radio" name="decision" value="'+id+'" autocomplete="off">'+n+'</label>').join('')+
 '</div></fieldset><button id="lock" disabled>'+(answers.length<2?'Save decision and continue':'Finish the cases')+'</button><p class="small">Your choices stay in this tab until you decide whether to share them.</p>';
 const status=main.querySelector('#status'),cards=main.querySelector('#cards'),lock=main.querySelector('#lock');
 const update=()=>{
  const [proof,suggest]=item.states[mask];
  const message=guided?(proof!==null?'You have enough evidence to decide.':suggest!==null?'Suggested next check · '+text(item.rows[suggest].name):''):'';
  const facts=science?'Scores with opened checkpoints · '+total(mask):'Checked '+opened.length+' of '+item.rows.length+' · '+opened.filter(i=>item.truth[i]).length+' confirmed passes';
  status.innerHTML='<strong>'+facts+'</strong>'+(message?'<div class="advice">'+message+'</div>':'');
  cards.innerHTML=item.rows.map((row,i)=>{
   const chosen=!!(mask&(1<<i)),next=guided&&!chosen&&suggest===i&&proof===null;
   const pre=science?'<span>J &nbsp; '+pair(row.j)+'</span><span>M &nbsp; '+pair(row.m)+'</span>':'<span>Automatic grade · '+(row.auto?'Pass':'Fail')+'</span>';
   let label=chosen?(science?'Use '+(item.truth[i]?'J':'M'):(item.truth[i]?'Pass':'Fail')+' confirmed'):(next?'Suggested':'Open');
   return '<button aria-disabled="'+chosen+'" type="button" data-at="'+i+'" class="card '+(chosen?'checked':next?'next':'')+'"><span><strong>'+text(row.name)+'</strong>'+pre+'</span><span class="tag">'+label+'</span></button>'
  }).join('');
 };
 cards.addEventListener('click',ev=>{
  const btn=ev.target.closest('[data-at]');if(!btn||btn.getAttribute('aria-disabled')==='true')return;
  const i=Number(btn.dataset.at);if(mask&(1<<i))return;
  opened.push(i);mask|=1<<i;update();
  cards.querySelector('[data-at="'+i+'"]').focus({preventScroll:true});
 });
 main.querySelector('fieldset').onchange=()=>{lock.disabled=false};
 lock.onclick=()=>{
  const selected=main.querySelector('input:checked');if(!selected||lock.disabled)return;lock.disabled=true;
  const answer=selected.value;
  answers.push({case:item.id,opened:[...opened],answer});
  const full=item.states.at(-1)[0],proof=item.states[mask][0];
  const support=answer===proof;
  const comment=support?'The records you opened support your decision.':answer===full?'Your answer matches the full record, but another outcome was still possible with the records open.':'The full record gives a different answer.';
  const explanation=science?'Final scores · '+total(item.states.length-1):'Confirmed passes · '+item.truth.filter(Boolean).length+' of '+item.rows.length;
  details.push('<section><h2>'+text(item.title)+'</h2><p>You chose '+options[answer]+'. '+comment+'</p><p>'+explanation+'. You opened '+opened.length+' of '+item.rows.length+'. Cost · '+(support?opened.length:item.rows.length+1)+'.</p></section>');
  if(answers.length<3)task();else complete()
 };
 update();move();
}
function complete(){
 main.innerHTML='<p class="k">Three cases complete</p><h1>Keep your decisions private or contribute them</h1><p>Both choices give you the same feedback. Your responses have stayed on this device.</p><p>If you contribute, ScienceToStartup receives a random code, the study and version, form, comparison group, cases, checks in order and answers. The server records your consent and receipt time. No name or contact details are requested.</p><div id="return"></div><div id="feedback"></div>';
 offer({protocol:'Review-1.0',study:group,session,consent:true,arm:guided?'guided':'unaided',form,responses:answers},()=>{
  const out=main.querySelector('#feedback');
  out.innerHTML='<h2 tabindex="-1">How the evidence adds up</h2><p>A supported answer costs the number of checks you made. An unsupported or mistaken answer costs one more than the number of available checks.</p>'+details.join('')+'<p>'+ (science?'When the two scores can still change, compare the closest possible finishes. If a tie is possible, a strict lead is not settled.':'Once two passes are confirmed, you can stop. You can also stop if the confirmed passes plus every unopened run add up to less than two.')+'</p><a href="/research/tools/decisions/#'+(science?'scientific-discovery':'computer-use')+'">Compare the research results</a>';
  out.querySelector('h2').focus({preventScroll:true});
 });
 move();
}
allowed.checked=false;
allowed.onchange=()=>start.disabled=!allowed.checked;
start.onclick=()=>{if(!start.disabled&&allowed.checked){start.disabled=true;task()}};
if(closed){allowed.disabled=true;start.disabled=true;start.textContent='This study has closed'}
