// Team copy only. Read the fixed files, hash their bytes, never build an index.
import {readFileSync,lstatSync,readdirSync,realpathSync} from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const root=realpathSync(path.resolve(import.meta.dirname,'..'));
const prefix='data/raw/gu-zhen-ren-main/';
const sha=buf=>createHash('sha256').update(buf).digest('hex');
const read=n=>{
  const file=path.resolve(root,n);
  assert(file.startsWith(root+path.sep) && realpathSync(file)===file && lstatSync(file).isFile(),'文件不在预期目录中');
  return readFileSync(file);
};
const pins=JSON.parse(read('docs/source_files.json'));
const expected=Object.keys(pins.files).sort();
const actual=readdirSync(path.join(root,prefix),{recursive:true,withFileTypes:true})
 .filter(e=>!e.isDirectory()).map(e=>path.relative(root,path.join(e.parentPath,e.name)).split(path.sep).join('/')).sort();
assert.equal(actual.length,2336,'请核对原著文件总数');
assert(actual.every((x,i)=>x===expected[i]),'底本文件清单有差异');
for(const [name,hash] of Object.entries(pins.metadata)){
  assert(['docs/chapter_index.json','docs/chapter_index.csv','docs/source_manifest.json'].includes(name));
  assert.equal(sha(read(name)),hash,'元数据字节变化 '+name);
}
assert.equal(Object.keys(pins.metadata).length,3);
const index=JSON.parse(read('docs/chapter_index.json'));
assert.equal(index.dataset,'gu-zhen-ren-main');
assert.equal(index.chapters.length,2334);
const entries=new Map(index.chapters.map(c=>[c.path,c]));
assert.equal(entries.size,2334);
const ids=new Map();
let bytes=0;
for(const n of actual){
  const data=read(n);
  const digest=sha(data);
  assert.equal(digest,pins.files[n],'原件字节或换行不一致 '+n);
  if(n===prefix+'README.md')continue;
  const c=entries.get(n);
  let id=index.dataset+'/preface';
  if(n!==prefix+'·序/序.txt'){
    assert(c && c.bytes===data.length && c.sha256===digest,'章节与目录不符 '+n);
    id=index.dataset+'/v'+Number(c.volume.match(/\d+/)[0])+'/c'+c.file_chapter_number;
  }
  assert(!ids.has(id),'章节标识重复');
  ids.set(id,digest);
  bytes+=data.length;
}
assert.equal(ids.size,2335);
const corpusHash=sha(JSON.stringify([...ids.keys()].sort().map(id=>({id,hash:ids.get(id)}))));
assert.equal(corpusHash,pins.corpusHash);
console.log(JSON.stringify({ok:true,files:actual.length,chapters:entries.size,preface:1,bytes,metadata:3,corpusHash},null,2));
