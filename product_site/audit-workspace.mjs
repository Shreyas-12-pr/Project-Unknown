// Exercise the actual local application with an empty temporary ledger and synthetic records.
import {spawn} from "node:child_process";
import {mkdtempSync,rmSync,readFileSync,mkdirSync} from "node:fs";
import {tmpdir} from "node:os";
import {createRequire} from "node:module";
import {join,resolve} from "node:path";
import {pathToFileURL} from "node:url";
import {createInterface} from "node:readline";
import {once} from "node:events";
import assert from "node:assert/strict";
import puppeteer from "puppeteer-core";

const directory=mkdtempSync(join(tmpdir(),"signaltrial-ui-"));
const child=spawn("python3",["-m","workspace_ui","--no-browser","--directory",directory],{cwd:"..",stdio:["ignore","pipe","inherit"]});
const issues=[];
let browser;
try{
  const output=createInterface({input:child.stdout});
  const timer=setTimeout(()=>child.kill(),30000);
  let url="";
  for await (const line of output) {
    if(line.includes("http://127.0.0.1:")){url=line.slice(line.indexOf("http://"));break;}
  }
  clearTimeout(timer);
  assert.ok(url,"Workspace startup failed");
  browser=await puppeteer.launch({executablePath:process.env.CHROME_PATH,headless:true});
  const page=await browser.newPage();
  await page.evaluateOnNewDocument(readFileSync(createRequire(import.meta.url).resolve("axe-core/axe.min.js"),"utf8"));
  page.setDefaultTimeout(10000);
  mkdirSync("evidence",{recursive:true});
  async function capture(name){
    await page.setViewport({width:1280,height:900});
    await page.screenshot({path:"evidence/"+name+".png",fullPage:true});
  }
  async function scan(name,selector){
    await page.waitForSelector(selector);
    if(!["form-errors","research-review"].includes(name))await capture(name);
    const results=await page.evaluate(async()=>{
      const tags=["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa","best-practice"];
      const {violations,incomplete}=await window.axe.run(document,{runOnly:{type:"tag",values:tags}});
      return {violations:violations.map(({id,nodes})=>[id,nodes.length,nodes[0].target,nodes[0].failureSummary]),
              incomplete:incomplete.map(i=>[i.id,i.nodes[0]?.target,i.nodes[0]?.failureSummary])};
    });
    console.log("WORKSPACE",name,JSON.stringify(results).slice(0,1300));
    if(results.violations.length)issues.push(name);
    for(const width of [320,768,1280]){
      await page.setViewport({width,height:880});
      const extra=await page.evaluate(()=>document.documentElement.scrollWidth-window.innerWidth);
      if(extra>0)issues.push(name+" width "+width+" extra "+extra);
    }
  }
  await page.goto(url);
  await scan("workspace","[data-do=sample]");
  await page.click("[data-do=sample]");
  await scan("mapping","#confirm");
  await page.click("#confirm");
  await page.click("#mapping .primary");
  await scan("policy","#run");
  await page.click("#run");
  await scan("results","[data-id=repair]");
  await page.click("[data-id=repair]");
  await scan("conflicts","#detailHeading");
  await page.click("#pairs [data-index='2']");
  await page.waitForFunction(()=>document.querySelector("#detail").innerText.includes("Lost source · gateway"));
  await capture("conflicts");
  await page.click("[data-do=results]");
  await page.click("[data-do=exercise]");
  for(let arm=0;arm<2;arm++){
    await page.waitForSelector("[data-do=startRound]");
    await page.click("[data-do=startRound]");
    for(let i=0;i<4;i++){
      await page.waitForSelector("#diagnose");
      if(!arm&&!i)await capture("exercise");
      await page.select("#diagnose select","-1");
      await page.click("#diagnose .primary");
    }
  }
  await page.click("#attested");
  await page.click("#score .primary");
  await page.waitForSelector("[aria-label='Diagnosis outcomes']");
  assert.match(await page.$eval("main",n=>n.innerText),/Hold/);
  await capture("score");
  await page.click("[data-do=export]");
  await scan("export","dialog[open]");
  await page.keyboard.press("Escape");
  await page.waitForSelector("dialog[open]",{hidden:true});
  assert.equal(await page.evaluate(()=>document.activeElement.dataset.do),"export");
  await page.click("[data-do=billing]");
  await scan("billing","#billForm");
  await page.click("#mapped");
  await page.click("#billForm .primary");
  await page.waitForSelector("#latestBill");
  assert.match(await page.$eval("#latestBill",n=>n.innerText),/1,90,000/);
  await capture("invoice");
  await page.click("#history");
  await scan("history","[data-do=open]");
  await page.click("#commercial");
  await scan("commercial","#forecast");
  await page.click("#new");
  await page.click("[data-do=local]");
  await page.click("#scope .primary");
  await scan("form-errors","[aria-invalid=true]");
  await page.goto(pathToFileURL(resolve("../UNKNOWN-Review.html")).href);
  await scan("research-review","#review");
  assert.deepEqual(issues,[]);
} finally{
  if(browser)await browser.close();
  if(child.exitCode===null&&child.signalCode===null){const done=once(child,"exit");child.kill();await done;}
  rmSync(directory,{recursive:true,force:true});
}
