// A private page: /api/report shows where viewers stop, /api/report?emails=1 downloads the sign-ups.
// The browser asks for a password: any user name, and REPORT_PASSWORD from the Vercel settings.
const {timingSafeEqual}=require('node:crypto');
const {redis,hash,allowed,series,NoStore}=require('./_lib');
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const STEPS=['start','25','50','75','finish'];
const text=(res,status,body,type='text/plain')=>{res.statusCode=status;res.setHeader('Content-Type',type+'; charset=utf-8');res.setHeader('Cache-Control','no-store');res.setHeader('X-Robots-Tag','noindex');res.end(body)};
module.exports=async(req,res)=>{
  const want=process.env.REPORT_PASSWORD;
  if(!want)return text(res,503,'Set REPORT_PASSWORD in the Vercel project settings to open this page.');
  try{
    const m=/^Basic (.+)$/.exec(req.headers.authorization||''),given=m?Buffer.from(m[1],'base64').toString().replace(/^[^:]*:/,''):null;
    const right=given!==null&&timingSafeEqual(Buffer.from(hash(given)),Buffer.from(hash(want)));
    if(given!==null&&!right&&!await allowed(req,'password',20))return text(res,429,'Too many tries. Wait an hour.');
    if(!right){res.setHeader('WWW-Authenticate','Basic realm="Drama FM report"');return text(res,401,'Password needed.')}
    if(new URL(req.url,'http://x').searchParams.get('emails')){
      const [flat]=await redis(['HGETALL','signups']),rows=[];
      for(let i=0;i<flat.length;i+=2){const v=JSON.parse(flat[i+1]);rows.push([flat[i],v.at,v.from])}
      rows.sort((a,b)=>a[1]<b[1]?-1:1);
      res.setHeader('Content-Disposition','attachment; filename="signups.csv"');
      return text(res,200,'email,signed_up,from\n'+rows.map(r=>r.join(',')).join('\n')+'\n','text/csv');
    }
    const count=(id,e,step)=>['PFCOUNT',`seen:${id}:${e}:${step}`];
    const ask=[['HLEN','signups']];
    for(const s of series){for(const k of ['visit','nextday','nextweek','end'])ask.push(count(s.id,0,k));s.episodes.forEach((_,i)=>STEPS.forEach(k=>ask.push(count(s.id,i+1,k))))}
    const got=await redis(...ask),emails=got.shift();
    const body=series.map(s=>{
      const [visit,day,week,end]=got.splice(0,4);
      const rows=s.episodes.map((e,i)=>`<tr><th scope="row">${i+1}. ${esc(e.title)}</th>${got.splice(0,5).map(n=>`<td>${n}</td>`).join('')}</tr>`).join('');
      return `<h2>${esc(s.title)}</h2><p>${visit} opened the page. ${end} reached the last available episode's end or a locked episode. ${day} came back the next day, ${week} a week later.</p><table><tr><th>Episode</th><th>Started</th><th>25%</th><th>50%</th><th>75%</th><th>Finished</th></tr>${rows}</table>`;
    }).join('')||'<p>No video series is published yet.</p>';
    text(res,200,`<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Drama FM report</title><style>:root{color-scheme:dark}body{font:16px/1.5 system-ui;margin:32px auto;max-width:860px;padding:0 20px;background:#0c0a09;color:#f6f1e7}div{overflow-x:auto}table{border-collapse:collapse;width:100%}td,th{padding:10px 12px;border-bottom:1px solid #ffffff26;text-align:right;white-space:nowrap}th:first-child{text-align:left}a{color:#ffc928}</style><h1>Drama FM report</h1><p>${emails} email sign-ups. <a href="?emails=1">Download them</a></p><div>${body}</div><p>Each number is an estimate of different viewers, within about 1%. People whose browser asks sites not to track them are not counted.</p></html>`,'text/html');
  }catch(e){
    if(e instanceof NoStore)return text(res,503,'Connect a Redis store to the Vercel project first. The README has the steps.');
    console.error(e);text(res,500,'The report could not load. Try again.');
  }
};
