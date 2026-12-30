const button=document.getElementById('withdraw'),feedback=document.getElementById('status'),code=document.getElementById('code');
button.onclick=async()=>{
 const withdraw=code.value.trim().toLowerCase();
 if(!/^[0-9a-f]{32}$/.test(withdraw)){feedback.textContent='Enter the 32 characters of your withdrawal code.';return}
 button.disabled=true;
 try{
  const result=await fetch('/research/tools/review-study/return',{method:'POST',credentials:'omit',redirect:'error',headers:{'Content-Type':'application/json'},body:JSON.stringify({withdraw}),signal:AbortSignal.timeout(15000)});
  const r=await result.json();if(!r.message)throw new Error();feedback.textContent=r.message;
  if(result.ok)code.value='';
 }catch{feedback.textContent='Withdrawal could not be confirmed. Please try again.'}
 button.disabled=false;
};
