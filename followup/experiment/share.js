function offer(data,finish){
 const root=document.getElementById('return'),button=document.createElement('button');
 const note=document.createElement('p'),code=document.createElement('code'),status=document.createElement('p');
 code.textContent=data.session;note.append('Keep this private withdrawal code if you contribute. ',code);
 status.setAttribute('role','status');
 button.id='submitStudy';button.type='button';button.textContent='Contribute my answers';
 const skip=document.createElement('button');skip.id='keep';skip.type='button';skip.className='alt';
 skip.textContent='Keep private';
 const label=document.createElement('label');label.className='agree';
 const opt=document.createElement('input');opt.type='checkbox';opt.id='shareOK';opt.autocomplete='off';
 label.append(opt,'I choose to share this response with ScienceToStartup for the study described above.');
 button.disabled=true;opt.onchange=()=>button.disabled=!opt.checked;
 let attempted=false;
 const end=()=>{button.remove();label.remove();skip.remove();finish()};
 skip.onclick=()=>{status.textContent=attempted?'No further data sent. Keep the code if an earlier attempt was interrupted.': 'You chose to keep your answers private.';end()};
 button.onclick=async()=>{
  if(!opt.checked||button.disabled)return;
  attempted=button.disabled=skip.disabled=opt.disabled=true;
  status.textContent='Waiting for confirmation…';
  try{
   const result=await fetch('/research/tools/review-study/return',{method:'POST',credentials:'omit',redirect:'error',headers:{'Content-Type':'application/json'},body:JSON.stringify(data),signal:AbortSignal.timeout(15000)});
   const reply=await result.json();
   if(typeof reply.message!=='string')throw new Error();
   status.textContent=reply.message;
   if([201,409,410].includes(result.status)){end();return}
  }catch{status.textContent='Confirmation unavailable. Keep the code and try again in two minutes.'}
  button.disabled=skip.disabled=opt.disabled=false;
 };
 const link=document.createElement('a');link.href='/research/tools/review-study/withdraw/';link.textContent='Withdraw by 7 February 2027 UTC';
 root.append(note,label,button,' ',skip,status,link);
}
