// Saves an email address once, with the date and the page it came from.
const {redis,allowed,send,post,series}=require('./_lib');
const EMAIL=/^[a-z0-9][a-z0-9._%+'-]*@[a-z0-9-]+(\.[a-z0-9-]+)+$/;
module.exports=post(async(body,req,res)=>{
  const email=typeof body.email==='string'?body.email.trim().toLowerCase():'';
  if(email.length>254||!EMAIL.test(email))return send(res,400,{error:'bad_email'});
  if(!await allowed(req,'signup',20))return send(res,429,{error:'slow_down'});
  const from=series.some(s=>s.id===body.from)?body.from:'home';
  await redis(['HSETNX','signups',email,JSON.stringify({at:new Date().toISOString(),from})]);
  send(res,200,{ok:true});
});
