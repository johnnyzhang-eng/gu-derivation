'use strict';
// This preview has no authority to publish facts. It projects pending records only.
// The browser, machine example, static chapter tables and export tests use this projection.
const Reader = (() => {
  const limits = [199,206,244,372,945,368];
  const volumes = ['魔性不改','魔子出山','魔头乱世','魔君纵横','魔王雄霸','魔尊永生'];
  const key = (v,f) => v * 10000 + f;
  const cutoff = at => {
    if(at==='all')return Infinity;
    if(!/^[1-6]-[1-9]\d{0,2}$/.test(at))return 0;
    const [v,f]=at.split('-').map(Number);
    return f<=limits[v-1] ? key(v,f) : 0;
  };
  const norm = s=>String(s).normalize('NFKC').toLowerCase().replace(/\s+/g,'');
  const find = (items,term) => {
    const query=norm(term);
    return query ? items.filter(e=>e.search.some(t=>norm(t).includes(query))) : items;
  };
  function project(data,e,end){
    const all=new Map(e.claims.map(c=>[c.id,c]));
    const active=new Map(),visiting=new Set();
    function keep(id){
      if(active.has(id))return active.get(id);
      if(visiting.has(id))throw new Error('循环依赖 '+id);
      const c=all.get(id);
      if(!c || c.review!=='pending' || !c.refs.length)return false;
      visiting.add(id);
      const ok=c.refs.every(k=>{
        const s=data.sources[k];
        return s && key(s.volume,s.file)<=end;
      }) && c.parents.every(k=>all.get(k)?.verdict==='支持' && keep(k))
        && !(c.fallbackFor || []).some(keep);
      visiting.delete(id);
      active.set(id,ok);
      return ok;
    }
    const visible=e.claims.filter(c=>keep(c.id));
    const pending=visible.filter(c=>c.verdict==='支持');
    if(!pending.length)return null;
    const allowed=new Set(pending.map(c=>c.id)),has=k=>allowed.has(k);
    const select=ids=>ids.filter(has).map(id=>all.get(id));
    const name=e.nameNeeds&&!has(e.nameNeeds)?e.early:e.name;
    const terms=e.aliases.filter(a=>has(a.claim)).flatMap(a=>a.terms);
    const category=data.topics.find(t=>t.id===e.category).label;
    const aliases=Array.from(new Set([category,...terms]));
    const question=e.questionNeeds&&!has(e.questionNeeds)?'读到这里，书中交代了什么？':e.question;
    // When reading at one of the case-study cutoffs, surface that chapter's event.
    const here=(e.spotlight||[]).filter(id=>has(id)&&
      Math.max(...all.get(id).refs.map(k=>key(data.sources[k].volume,data.sources[k].file)))===end);
    const intro=select([...new Set([...e.lead,...here])]);
    const lead=intro.length?intro:[pending[0]];
    const withoutLead=rows=>rows.filter(c=>!lead.includes(c));
    const simulation=e.simulation?.parents.every(has)?e.simulation:null;
    return {
      id:e.id,name,category,aliases,question,pending,
      issues:visible.filter(c=>c.verdict!=='支持'),simulation,
      lead,details:withoutLead(select(e.details)),more:withoutLead(select(e.more)),
      search:[name,...aliases,...pending.flatMap(c=>[c.id,c.relation,c.statement])]
    };
  }
  function list(data,at){
    const end=cutoff(at);
    return end?data.entries.map(e=>project(data,e,end)).filter(Boolean):[];
  }
  function locationText(s,full=false){
    return '卷'+s.volume+' · 文件'+s.file+((full||s.heading!==s.file)?' · 题'+s.heading:'')+
      ' · 行'+s.first+(s.first===s.last?'':'–'+s.last);
  }
  function machine(data,e,at,options={}){
    if(!e)return null;
    const result={entry:e.name,as_of:at==='all'?'全书':at,answer:null,verified_claims:[]};
    if(options.draft){
      const draft={pending:e.pending.map(({fallbackFor,...row})=>row)};
      if(options.issues&&e.issues.length)draft.issues=e.issues;
      const shown=[...draft.pending,...(draft.issues||[])];
      draft.sources=Object.fromEntries([...new Set(shown.flatMap(c=>c.refs))].map(k=>[k,data.sources[k]]));
      result.editor_preview=draft;
      if(options.simulation&&e.simulation)result.simulation_example=e.simulation;
    }
    return result;
  }
  return {limits,volumes,cutoff,list,find,machine,locationText};
})();
if(typeof module!=='undefined')module.exports=Reader;
