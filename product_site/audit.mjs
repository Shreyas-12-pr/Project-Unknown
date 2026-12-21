// Run against the static copies prepared by render-review.mjs, never a live URL.
import assert from "node:assert/strict";
import {createServer} from "node:http";
import {once} from "node:events";
import {readFileSync,existsSync,writeFileSync,mkdirSync} from "node:fs";
import {extname} from "node:path";
import {gzipSync} from "node:zlib";
import {createRequire} from "node:module";
import puppeteer from "puppeteer-core";
import lighthouse from "lighthouse";

const axePath=createRequire(import.meta.url).resolve("axe-core/axe.min.js");
const chrome=process.env.CHROME_PATH;
assert.ok(chrome,"Set CHROME_PATH to Chrome or Chromium");
const types={".html":"text/html;charset=utf-8",".css":"text/css",".svg":"image/svg+xml",
  ".js":"text/javascript",".xml":"application/xml",".txt":"text/plain"};
const out="quality-results";
mkdirSync(out,{recursive:true});
const failures=[];
function serve(root) {
  return createServer((req,res)=>{
    const url=new URL(req.url,"http://localhost");
    const path=url.pathname==="/"?"/index.html":url.pathname;
    if(!/^\/[a-z0-9.-]+$/i.test(path)||!types[extname(path)]||!existsSync(root+path)){
      res.writeHead(404);res.end();return;
    }
    const content=readFileSync(root+path);
    res.writeHead(200,{"Content-Type":types[extname(path)],"Content-Encoding":"gzip",
      "Cache-Control":path==="/index.html"?"no-cache":"public, max-age=3600"});
    res.end(gzipSync(content));
  });
}
async function audit(root,label,baseline=false){
  const server=serve(root).listen(0,"127.0.0.1");
  await once(server,"listening");
  const url="http://127.0.0.1:"+server.address().port+"/";
  const browser=await puppeteer.launch({executablePath:chrome,headless:true});
  try{
    const page=await browser.newPage();
    page.setDefaultTimeout(6000);
    page.on("pageerror",err=>failures.push(label+" script "+err.message.slice(0,130)));
    page.on("console",msg=>{if(msg.type()==="error")console.log("Browser",label,msg.text().slice(0,135))});
    await page.goto(url,{waitUntil:"networkidle0"});
    await page.addScriptTag({path:axePath});
    async function scan(state){
      const results=await page.evaluate(async()=>{
        const {violations,incomplete,passes}=await window.axe.run(document,{
          runOnly:{type:"tag",values:["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa","best-practice"]}});
        return {violations:violations.map(({id,nodes})=>[id,nodes.length,nodes[0].target,nodes[0].failureSummary]),
          incomplete:incomplete.map(v=>[v.id,v.nodes.length,v.nodes.slice(0,5).map(n=>n.target),v.nodes[0]?.failureSummary]),passedRules:passes.length};
      });
      console.log("AXE",label,state,JSON.stringify(results).slice(0,2000));
      if(!baseline&&results.violations.length)failures.push("axe "+state);
    }
    async function reflow(state){
      for(const width of [320,375,768,820,1024,1440]){
        await page.setViewport({width,height:900});
        const extra=await page.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);
        if(extra>0){console.log("OVERFLOW",label,state,width,extra);if(!baseline)failures.push("overflow "+state+" "+width);}
      }
    }
    await reflow("initial");
    await scan("initial");
    if(!baseline){
      await page.keyboard.press("Tab");
      assert.equal(await page.evaluate(()=>document.activeElement.hash),"#content");
      await page.keyboard.press("Enter");
      await page.waitForFunction(()=>document.activeElement.id==="content");
      await page.keyboard.press("Tab");
      assert.equal(await page.evaluate(()=>document.activeElement.hash),"#demo");
      await page.focus("button.switch");
      await page.keyboard.press("Space");
      await page.waitForSelector('[aria-checked="false"]');
      await page.click(".presets button:first-child");
      await page.waitForSelector(".clear");
      await page.click(".field input");
      await page.waitForFunction(()=>document.querySelector("#result-title").textContent==="Custom selection");
      await page.click(".fields button");
      await page.waitForSelector(".clue-label");
      await page.select('select[name="pair"]',"1");
      await page.select('select[name="topic"]',"Product support");
      await page.click(".scope summary");
      assert.ok((await page.$eval(".scope pre",n=>n.textContent)).includes("Product support"));
      await page.click("#questions summary");
      await page.setViewport({width:320,height:800});
      await scan("interactive-mobile");
      await reflow("interactive");
      await page.addStyleTag({content:"*{line-height:1.5!important;letter-spacing:.12em!important;word-spacing:.16em!important}p{margin-bottom:2em!important}"});
      await reflow("text-spacing");
      await page.addStyleTag({content:"html{font-size:200%!important}"});
      await reflow("text-zoom");
      console.log("Keyboard, reflow, controls and draft checks completed");
    }
    await page.close();
    const port=Number(new URL(browser.wsEndpoint()).port);
    for(let attempt=1;attempt<=3;attempt++){
    const {lhr,report}=await lighthouse(url,{port,logLevel:"error",output:"html",
      onlyCategories:["performance","accessibility","best-practices","seo"]});
    if(lhr.runtimeError)throw Error(lhr.runtimeError.message);
    writeFileSync(out+"/"+label+"-"+attempt+".html",report);
    const metrics=Object.fromEntries(["largest-contentful-paint","cumulative-layout-shift","total-blocking-time","first-contentful-paint","total-byte-weight"].map(k=>[k,lhr.audits[k]?.numericValue]));
    const scores=Object.fromEntries(Object.entries(lhr.categories).map(([k,v])=>[k,Math.round(v.score*100)]));
    const issues=Object.values(lhr.audits).filter(v=>v.score!==null&&v.score<1).map(v=>v.id);
    console.log("LIGHTHOUSE",label,lhr.lighthouseVersion,JSON.stringify({scores,metrics,issues}));
    }
  } finally {await browser.close();server.close();}
}
if(existsSync("baseline/audit-private/index.html"))await audit("baseline/audit-private","before",true);
await audit("audit-public","after");
assert.deepEqual(failures,[]);
