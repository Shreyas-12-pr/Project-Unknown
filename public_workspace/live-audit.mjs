// Browser QA of the public workspace only. Use existing website review dependencies.
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const require=createRequire(new URL('../product_site/package.json',import.meta.url));
const puppeteer=require('puppeteer-core');
const {default:lighthouse}=await import(pathToFileURL(require.resolve('lighthouse')));
const axePath=require.resolve('axe-core/axe.min.js');
const url='https://signaltrial-workspace.sagepony4096.chatgpt.site/';
const browser=await puppeteer.launch({executablePath:process.env.CHROME_PATH,headless:true});
const issues=[];
try{
  const page=await browser.newPage();
  page.on('pageerror',()=>issues.push('Unexpected page error'));
  await page.goto(url,{waitUntil:'networkidle0'});
  assert.equal(page.url(),url);
  await page.waitForSelector('#field-0');
  await page.evaluate(await (await import('node:fs/promises')).readFile(axePath,'utf8'));
  async function scan(view){
    const findings=await page.evaluate(async()=>{
      const {violations,incomplete,passes}=await window.axe.run(document,{
        runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}});
      return {violations:violations.map(x=>[x.id,x.nodes.length,x.nodes[0].target,x.nodes[0].failureSummary]),manual:incomplete.map(x=>x.id),passes:passes.length};
    });
    console.log('AXE',view,JSON.stringify(findings));
    issues.push(...findings.violations);
    for(const width of [320,375,768,820,1024,1440]){
      await page.setViewport({width,height:960});
      const extra=await page.evaluate(()=>document.documentElement.scrollWidth-document.documentElement.clientWidth);
      if(extra>0)issues.push(view+' overflow '+width+' +'+extra);
    }
  }
  await scan('replay');
  const queries=[];
  page.on('request',r=>{if(['fetch','xhr','websocket','eventsource','ping'].includes(r.resourceType()))queries.push(r.resourceType())});
  await page.click('#presets button:nth-child(2)');await page.click('#fit');
  await page.click('#import');await scan('dialog');await page.keyboard.press('Escape');
  await page.click('nav a[href="#billing"]');await page.waitForSelector('#billing',{visible:true});await scan('billing');
  await page.click('nav a[href="#guide"]');await page.waitForSelector('#guide',{visible:true});await scan('guide');
  assert.deepEqual(queries,[],'Unexpected network requests during replay and navigation');
  console.log('PASS No browser fetch, XHR, ping or event source during the tested interactions');
  await page.close();
  console.log('LAYOUT / AXE',JSON.stringify(issues));
  const port=Number(new URL(browser.wsEndpoint()).port);
  for(let i=1;i<=3;i++){
    const {lhr}=await lighthouse(url,{port,logLevel:'error',onlyCategories:['performance','accessibility','best-practices','seo']});
    if(lhr.runtimeError)throw Error(lhr.runtimeError.message);
    const scores=Object.fromEntries(Object.entries(lhr.categories).map(([k,v])=>[k,Math.round(v.score*100)]));
    const metrics=Object.fromEntries(['largest-contentful-paint','cumulative-layout-shift','total-blocking-time','first-contentful-paint','total-byte-weight'].map(k=>[k,lhr.audits[k]?.numericValue]));
    const attention=Object.values(lhr.audits).filter(v=>v.score!==null&&v.score<1).map(v=>v.id);
    if(i===1)for(const key of ['errors-in-console','robots-txt','inspector-issues','layout-shifts']){
      if(attention.includes(key))console.log('REVIEW',key,JSON.stringify(lhr.audits[key].details)?.slice(0,700));
    }
    console.log('LIGHTHOUSE',i,JSON.stringify({scores,metrics,attention}));
  }
}finally{await browser.close()}
assert.deepEqual(issues,[]);
