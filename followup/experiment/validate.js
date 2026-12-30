const REVIEWPATH='/research/tools/review-study/return';
function eligibleReview(v){
 if(!keysMatch(v,'arm consent form protocol responses session study')||!isCode(v.session)||v.protocol!=='Review-1.0'||v.consent!==true)return false;
 if(!['browser','science'].includes(v.study)||v.arm!==(parseInt(v.session.slice(0,2),16)%2?'guided':'unaided')||v.form!=='AB'[parseInt(v.session.slice(2,4),16)%2])return false;
 const answers=v.study==='science'?['left','right','tie']:['pair','none'];
 const expected=FORMIDS[v.study][v.form];
 return Array.isArray(v.responses)&&v.responses.length===expected.length&&v.responses.every((r,i)=>
  keysMatch(r,'answer case opened')&&r.case===expected[i][0]&&answers.includes(r.answer)&&Array.isArray(r.opened)&&
  new Set(r.opened).size===r.opened.length&&r.opened.every(t=>Number.isInteger(t)&&t>=0&&t<expected[i][1]));
}
