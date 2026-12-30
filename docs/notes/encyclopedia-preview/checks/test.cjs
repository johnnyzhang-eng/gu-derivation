'use strict';
// No dependencies. From the checks folder run node test.cjs ../gu-reader.html.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const R=require('./engine.cjs');
const html=fs.readFileSync(process.argv[2]||path.join(__dirname,'../gu-reader.html'),'utf8').replace(/\r\n/g,'\n');
assert(html.includes(fs.readFileSync(path.join(__dirname,'engine.cjs'),'utf8').trim().replace(/\r\n/g,'\n')));
const data=JSON.parse(html.split('id="source-data">')[1].split('</script>')[0]);
const show={evidence:true,draft:true,issues:true,simulation:true},ids=items=>items.map(e=>e.id);
const full=R.list(data,'all'),claims=data.entries.flatMap(e=>e.claims),by=new Map(claims.map(c=>[c.id,c]));
const get=(id,at='all',d=data)=>R.list(d,at).find(e=>e.id===id);
const has=(q,at,id,d=data)=>ids(R.find(R.list(d,at),q)).includes(id);
const getids=(id,at,d=data)=>ids(get(id,at,d)?.pending||[]);
const turns=(at)=>ids(get('twins',at).issues);
const preview=(d,e,at)=>R.machine(d,e,at,show);
assert.equal(full.length,16);assert.equal(data.topics.length,12);
assert.equal(claims.length,81);assert.equal(by.size,claims.length);
assert.equal(Object.keys(data.sources).length,95);
assert.equal(full.flatMap(e=>e.pending).length,56);
assert.equal(full.flatMap(e=>e.locators).length,17);
assert.doesNotMatch(html,/方源|方圆|扛猪|扛起野猪|三天前|练足|先用了一只|又得到八只|这次怎样疗伤|e\.spotlight/);
assert.equal(data.previewVersion,3);
assert.deepEqual(full.filter(e=>e.category==='蛊虫').map(e=>e.id),['boar','wine','soul']);
for(const e of full){
  assert(!e.search.some(t=>/本命关系的确认|原有炼化关系|停止增力的时间|增力进度的判断/.test(t)));
  assert(!R.machine(data,e,'all',{draft:true}).editor_preview.source_locators);
}
assert.equal(full.flatMap(e=>e.issues).length,6);
assert.equal(claims.filter(c=>c.fallbackFor).length,2);
assert(claims.every(c=>c.review==='pending'));
for(const e of data.entries){
  const keys=ids(e.claims);
  for(const dep of [...e.lead,...e.details,...e.aliases.map(a=>a.claim),...(e.simulation?.parents||[]),e.nameNeeds,e.questionNeeds].filter(Boolean))assert(keys.includes(dep),dep);
  for(const c of e.claims){
    assert(c.refs.length>0&&c.refs.every(k=>data.sources[k]));
    for(const k of [...c.parents,...(c.fallbackFor||[])])assert(keys.includes(k));
    assert.equal([...e.lead,...e.details].filter(x=>x===c.id).length,c.role==='fact'?1:0);
    if(c.role==='locator')assert.equal(c.statement,null);
    else assert(c.statement&&c.condition&&c.limit);
  }
}
for(const val of ['1-0','2-207','1-200','0-1','4-373','6-369','5-946','3-245','1-01','1-1e2','1-NaN','','-'])assert.equal(R.list(data,val).length,0);
assert.equal(R.list(data,'1-16').length,0);
assert(!has('方正','1-20','notice'));assert(has('方正','1-21','notice'));
assert.equal(get('notice','1-20').name,'头名奖励');
assert(!has('贾富','1-110','bid'));assert(has('贾富','1-113','bid'));
for(const q of ['黑菟','黑莬'])assert(has(q,'5-331','atlas'));
assert(!has('523','5-519','atlas'));assert(has('５２３','5-520','atlas'));
assert(!has('肉体改造','1-61','boar'));assert(has('肉体改造','1-62','boar'));
assert(!has('瓢虫','1-62','boar'));assert(has('长啥样','1-63','boar'));
assert(!getids('boar','1-63').includes('boar.rank'));assert(getids('boar','1-64').includes('boar.feed'));
assert(!getids('boar','1-70').includes('boar.cap'));
assert(getids('boar','1-71').includes('boar.cap'));
assert(!getids('boar','1-71').includes('boar.test'));assert(ids(get('boar','1-71').locators).includes('boar.test'));
assert(!has('三天前','1-78','boar'));
assert.deepEqual(ids(get('boar','1-71').lead),['boar.body']);
assert.deepEqual(getids('boar','1-79'),getids('boar','1-71'));
assert(ids(get('boar','1-79').locators).includes('boar.recall'));
assert(ids(get('boar','1-79').locators).includes('boar.confirmed'));
assert(!ids(get('boar','1-78').locators).includes('boar.recall'));
assert.equal(get('treasure').name,'花酒行者的力量传承');
assert(has('花酒遗藏','1-60','treasure'));assert(data.topics[10].question.includes(get('treasure').name));
assert(!JSON.stringify({...get('treasure'),aliases:[],search:[]}).includes('遗藏'));
assert(!getids('treasure','1-62').includes('treasure.got'));
assert(ids(get('treasure','1-63').details).includes('treasure.got'));
assert.deepEqual(by.get('treasure.got').refs,['1.63.84-92']);
assert(!getids('treasure','1-63').includes('treasure.infer'));
assert(ids(get('treasure','1-64').locators).includes('treasure.infer'));
assert.deepEqual(by.get('treasure.infer').refs,['1.64.5-8','1.64.33-35']);
assert(!getids('treasure','1-64').includes('treasure.infer'));
for(const q of ['百花','百生','兄妹']){assert(!has(q,'2-26','twins'));assert(has(q,'2-27','twins'))}
assert.deepEqual(turns('2-27'),['twins.clash']);
assert.deepEqual(getids('twins','2-27'),['twins.vanish']);
assert.deepEqual(getids('twins','2-29'),['twins.vanish','twins.speech']);
assert.deepEqual(getids('twins','2-32'),['twins.vanish','twins.speech','twins.memory','twins.foresee']);
assert.deepEqual(turns('2-33'),['twins.clash']);assert.deepEqual(turns('2-34'),['twins.clash','twins.later']);
assert.deepEqual(getids('report','4-348'),['report.speech','report.arrival','report.fight']);
assert.equal(data.sources['4.348.83'].heading,349);
assert.equal(by.get('report.variant').note.line,21);
assert(!JSON.stringify(get('wine','1-17')).includes('春秋蝉'));
assert.deepEqual(by.get('wine.bond').refs,['1.19.51-58']);
const wrong=by.get('wine.reject');assert.equal(wrong.verdict,'排除');
assert.match(wrong.statement,/意向足以证明/);assert.match(wrong.correction,/不能证明/);
assert(!getids('wine').includes('wine.plan'));assert(!getids('wine').includes('wine.bond'));
assert.equal(get('wine','1-17').issues.length,0);assert.equal(get('wine','1-19').issues.length,1);
assert(!has('酒虫已经成为','all','wine'));
assert.equal(by.get('soul.heal').role,'locator');assert.equal(by.get('soul.heal').statement,null);
assert(!getids('soul','4-347').includes('soul.treat'));
assert(getids('soul','4-348').includes('soul.treat'));assert.equal(by.get('soul.treat').classification,'凡蛊');
assert.deepEqual(by.get('soul.treat').refs,['4.348.31-32']);assert.match(by.get('soul.treat').statement,/治疗魂魄/);
assert.match(by.get('soul.risk').statement,/不够凝练.*大量/);
assert(!get('soul').pending.some(c=>c.rank));assert(!has('气囊蛊','4-51','soul'));
assert(has('气囊蛊','4-52','soul'));assert(!has('气囊蛊','3-5','soul'));
for(const mode of ['remove','withdrawn','unknown']){
  const d=structuredClone(data),p=d.entries.find(e=>e.id==='price');
  const drop=(entry,id)=>{
    if(mode==='remove')entry.claims=entry.claims.filter(c=>c.id!==id);
    else entry.claims.find(c=>c.id===id).review=mode;
  };
  const current=at=>get('price',at,d),api=at=>preview(d,current(at),at);
  assert(api('1-23').simulation_example);
  drop(p,'price.trade');
  assert(!has('柜台','all','price',d));assert(!has('成交','1-23','price',d));
  assert(!api('1-23').simulation_example);assert(!getids('price','1-23',d).includes('price.five'));
  assert(!JSON.stringify(api('1-23')).includes('price.five'));
  assert(!JSON.stringify(api('1-23')).includes('price.trade'));
  assert.deepEqual(ids(api('1-23').editor_preview.source_locators),['price.calc']);
  assert(getids('price','1-23',d).includes('price.by_calc'));assert(getids('price','1-23',d).includes('price.meal'));
  drop(p,'price.calc');
  assert(!JSON.stringify(current('1-23')).includes('五顿'));assert(has('五天','1-23','price',d));
  assert.deepEqual(getids('price','1-23',d),['price.meal','price.keep']);
  assert(getids('price','1-39',d).includes('price.by_compare'));assert(!api('1-39').simulation_example);
  drop(p,'price.meal');assert(!getids('price','1-39',d).includes('price.by_compare'));
  for(const c of [...p.claims])if(mode==='remove'||c.review==='pending')drop(p,c.id);
  assert.equal(current('all'),undefined);assert(!has('月兰花瓣','all','price',d));
  const wine=d.entries.find(e=>e.id==='wine');
  drop(wine,'wine.result');assert.equal(get('wine','all',d).issues.length,0);
  const boar=d.entries.find(e=>e.id==='boar');drop(boar,'boar.body');
  assert(!has('肉体改造','all','boar',d));
}
let cutoffs=0,projections=0;
const earliest=c=>Math.max(...c.refs.map(k=>{
  const [v,f]=k.split('.').map(Number);return v*10000+f;
}));
for(const [v,limit] of R.limits.entries()){
  for(let n=1;n<=limit;n++){
    const at=(v+1)+'-'+n,x=R.list(data,at),end=(v+1)*10000+n;
    cutoffs++;
    const eligible=claims.filter(c=>!c.fallbackFor&&earliest(c)<=end);
    assert.deepEqual(ids(x.flatMap(e=>[...e.pending,...e.locators,...e.issues])).sort(),ids(eligible).sort(),at);
    for(const e of x){
      projections++;
      assert.deepEqual(ids([...e.lead,...e.details]).sort(),ids(e.pending).sort());
      const answer=R.machine(data,e,at);
      assert.equal(answer.answer,null);assert.deepEqual(answer.verified_claims,[]);
      assert(!answer.editor_preview&&!answer.simulation_example);
      const draft=R.machine(data,e,at,{draft:true});
      assert(!draft.editor_preview.issues&&!draft.simulation_example&&!draft.editor_preview.source_locators);
      assert(e.pending.every(c=>c.role==='fact'&&c.statement));
      assert(e.locators.every(c=>c.role==='locator'&&!c.statement));
      const api=preview(data,e,at);
      assert.equal(api.answer,null);assert.deepEqual(api.verified_claims,[]);
      assert.deepEqual(ids(api.editor_preview.issues||[]),ids(e.issues));
      assert.deepEqual(ids(api.editor_preview.source_locators||[]),ids(e.locators));
      assert.deepEqual(ids(api.editor_preview.pending),ids(e.pending));
      for(const s of Object.values(api.editor_preview.sources))assert(s.volume*10000+s.file<=end);
    }
  }
}
assert.equal(cutoffs,2334);
console.log(JSON.stringify({cutoffs,projections,records:by.size,withdrawal:['remove','withdrawn','unknown'],passed:true}));
