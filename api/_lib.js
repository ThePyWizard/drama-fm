// Shared by the three endpoints. Files that start with _ are not served.
const {createHash}=require('node:crypto');
const series=require('../src/series.json');

class NoStore extends Error{}
// Upstash Redis over its REST API. Vercel adds one of these pairs when the store is connected.
async function redis(...commands){
  const url=process.env.KV_REST_API_URL||process.env.UPSTASH_REDIS_REST_URL,token=process.env.KV_REST_API_TOKEN||process.env.UPSTASH_REDIS_REST_TOKEN;
  if(!url||!token)throw new NoStore('No Redis store is connected');
  const r=await fetch(url.replace(/\/$/,'')+'/pipeline',{method:'POST',headers:{Authorization:`Bearer ${token}`,'Content-Type':'application/json'},body:JSON.stringify(commands)});
  if(!r.ok)throw new Error(`Redis answered ${r.status}`);
  return (await r.json()).map(x=>{if(x.error)throw new Error(x.error);return x.result});
}
const hash=s=>createHash('sha256').update(s).digest('hex');
// true while this visitor is under the hourly limit. The address is hashed and forgotten after an hour.
async function allowed(req,what,max){
  const ip=req.headers['x-real-ip']||String(req.headers['x-forwarded-for']||'').split(',')[0].trim()||'unknown';
  const key=`limit:${what}:${hash(ip).slice(0,24)}`;
  const [n]=await redis(['INCR',key],['EXPIRE',key,3600,'NX']);
  return n<=max;
}
const send=(res,status,body)=>{res.statusCode=status;res.setHeader('Content-Type','application/json');res.setHeader('Cache-Control','no-store');res.end(JSON.stringify(body))};
// for endpoints that a page on this site posts JSON to
const post=handler=>async(req,res)=>{
  if(req.method!=='POST'){res.setHeader('Allow','POST');return send(res,405,{error:'post_only'})}
  const from=req.headers['sec-fetch-site'];
  if(from&&from!=='same-origin')return send(res,403,{error:'other_site'});
  try{
    const b=req.body;
    await handler(b&&typeof b==='object'&&!Array.isArray(b)?b:{},req,res);
  }catch(e){
    if(e instanceof NoStore)return send(res,503,{error:'not_set_up'});
    console.error(e);send(res,500,{error:'failed'});
  }
};
module.exports={redis,hash,allowed,send,post,series,NoStore};
