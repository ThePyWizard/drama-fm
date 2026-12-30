// node --test test/api.test.js
const {test,before,after}=require('node:test'),assert=require('node:assert/strict');
require('../src/series.json').push({id:'demo',title:'Demo <b>',episodes:[{title:'One'},{title:'Two'}]});
const {start}=require('./server');let s;
before(async()=>{process.env.REPORT_PASSWORD='secret';s=await start('docs')});after(()=>s.stop());
const post=(name,data,headers={})=>fetch(`${s.url}/api/${name}`,{method:'POST',headers:{'Content-Type':'application/json',...headers},body:JSON.stringify(data)});
const report=(q='',pass='secret')=>fetch(`${s.url}/api/report${q}`,{headers:pass?{Authorization:'Basic '+btoa('me:'+pass)}:{}});
const viewer='0123456789abcdef01234567';

test('saves an address once and lists it in the download',async()=>{
  assert.equal((await post('signup',{email:' Ana@Example.com ',from:'demo'})).status,200);
  assert.equal((await post('signup',{email:'ana@example.com'})).status,200);
  const csv=(await (await report('?emails=1')).text()).trim().split('\n');
  assert.equal(csv.length,2);assert.match(csv[1],/^ana@example\.com,\d{4}-.*,demo$/);
});
test('refuses bad addresses, other sites and GET',async()=>{
  for(const email of ['','nope','a@b','=cmd@x.com','a,b@x.com',{a:1},'x'.repeat(250)+'@x.com'])assert.equal((await post('signup',{email})).status,400,String(email));
  assert.equal((await post('signup',{email:'b@x.com'},{'Sec-Fetch-Site':'cross-site'})).status,403);
  assert.equal((await fetch(s.url+'/api/signup')).status,405);
});
test('counts a viewer once per step and refuses unknown steps',async()=>{
  for(let i=0;i<3;i++)assert.equal((await post('event',{series:'demo',episode:1,step:'start',viewer})).status,200);
  for(const bad of [{series:'other'},{episode:3},{episode:0},{step:'nonsense'},{viewer:'x'}])assert.equal((await post('event',{series:'demo',episode:1,step:'start',viewer,...bad})).status,400);
  const html=await (await report()).text();
  assert.match(html,/1\. One<\/th><td>1<\/td><td>0<\/td>/);assert.match(html,/Demo &lt;b&gt;/);
});
test('the report needs the password',async()=>{
  assert.equal((await report('',null)).status,401);assert.equal((await report('?emails=1','wrong')).status,401);
});
test('limits sign-ups from one address',async()=>{
  let last;for(let i=0;i<25;i++)last=await post('signup',{email:`p${i}@x.com`},{'X-Real-IP':'9.9.9.9'});
  assert.equal(last.status,429);
});
test('says so when no store is connected',async()=>{
  const url=process.env.KV_REST_API_URL;delete process.env.KV_REST_API_URL;
  assert.equal((await post('signup',{email:'c@x.com'})).status,503);process.env.KV_REST_API_URL=url;
});
