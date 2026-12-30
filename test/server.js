// node test/server.js [folder]: the site and its /api on http://localhost:8000, with a throwaway in-memory store.
const http=require('node:http'),fs=require('node:fs'),path=require('node:path');
const hashes={},sets={},counts={};
const run=([c,k,a,b])=>c==='INCR'?counts[k]=(counts[k]||0)+1:c==='EXPIRE'?1:c==='HSETNX'?(hashes[k]??={},a in hashes[k]?0:(hashes[k][a]=b,1)):
  c==='HLEN'?Object.keys(hashes[k]||{}).length:c==='HGETALL'?Object.entries(hashes[k]||{}).flat():c==='PFADD'?((sets[k]??=new Set()).add(a),1):c==='PFCOUNT'?(sets[k]?.size||0):null;
const body=req=>new Promise(r=>{let s='';req.on('data',d=>s+=d).on('end',()=>r(s))});
const store=http.createServer(async(req,res)=>{res.end(JSON.stringify(JSON.parse(await body(req)).map(c=>({result:run(c)}))))});
const TYPES={html:'text/html; charset=utf-8',jpg:'image/jpeg',png:'image/png',mp3:'audio/mpeg',mp4:'video/mp4',vtt:'text/vtt'};
const site=root=>http.createServer(async(req,res)=>{
  const url=new URL(req.url,'http://x'),name=/^\/api\/(signup|event|report)$/.exec(url.pathname)?.[1];
  if(name){try{req.body=JSON.parse(await body(req))}catch{req.body=undefined}return require('../api/'+name)(req,res)}
  let file=path.join(root,path.normalize(decodeURIComponent(url.pathname)));if(file.endsWith(path.sep))file+='index.html';
  fs.stat(file,(e,st)=>{
    if(e||!st.isFile()){res.statusCode=404;return res.end('Not found')}
    const m=/^bytes=(\d+)-(\d*)$/.exec(req.headers.range||''),from=m?+m[1]:0,to=m&&m[2]?Math.min(+m[2],st.size-1):st.size-1;
    res.writeHead(m?206:200,{'Content-Type':TYPES[file.split('.').pop()]||'application/octet-stream','Accept-Ranges':'bytes','Content-Length':to-from+1,...(m&&{'Content-Range':`bytes ${from}-${to}/${st.size}`})});
    fs.createReadStream(file,{start:from,end:to}).on('error',()=>res.destroy()).pipe(res);
  });
});
const start=(root,port=0)=>new Promise(done=>store.listen(0,'127.0.0.1',()=>{
  process.env.KV_REST_API_URL='http://127.0.0.1:'+store.address().port;process.env.KV_REST_API_TOKEN='local';
  const s=site(path.resolve(root)).listen(port,'127.0.0.1',()=>done({url:'http://127.0.0.1:'+s.address().port,stop:()=>{for(const x of [s,store]){x.close();x.closeAllConnections()}}}));
}));
module.exports={start};
if(require.main===module){
  const root=process.argv[2]||'docs';process.env.REPORT_PASSWORD??='local';
  // a preview folder has its own series list, which the api should accept
  const list=path.resolve(root,'../series.json');if(fs.existsSync(list))require('../src/series.json').push(...JSON.parse(fs.readFileSync(list,'utf8')));
  start(root,8000).then(s=>console.log(`${s.url}  (report password: ${process.env.REPORT_PASSWORD})`));
}
