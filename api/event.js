// Counts how many different viewers reached each step. Stores counts only, never the viewer's id.
const {redis,allowed,send,post,series}=require('./_lib');
const PAGE=['visit','nextday','nextweek','end'],EPISODE=['start','25','50','75','finish'];
module.exports=post(async(body,req,res)=>{
  const {series:id,episode,step,viewer}=body,s=series.find(x=>x.id===id);
  const ok=s&&typeof viewer==='string'&&/^[a-z0-9-]{16,40}$/.test(viewer)&&
    (episode===0?PAGE.includes(step):Number.isInteger(episode)&&episode>=1&&episode<=s.episodes.length&&EPISODE.includes(step));
  if(!ok)return send(res,400,{error:'bad_event'});
  if(!await allowed(req,'event',600))return send(res,429,{error:'slow_down'});
  await redis(['PFADD',`seen:${id}:${episode}:${step}`,viewer]);
  send(res,200,{ok:true});
});
