// Drive the production request handler using the reserved, synthetic contact.
import {createServer} from "node:http";
import {once} from "node:events";
import {readFileSync,mkdirSync} from "node:fs";
import assert from "node:assert/strict";
import puppeteer from "puppeteer-core";
import {createWorker} from "./edge.mjs";
const files=JSON.parse(readFileSync(".edge-assets.json","utf8"));
const worker=createWorker(files);
assert.ok(files["/"].includes("@example.invalid") && files["/"].includes("noindex"));
const server=createServer(async(req,res)=>{
  const result=worker.fetch(new Request(new URL(req.url,"http://localhost"),{method:req.method}));
  res.writeHead(result.status,Object.fromEntries(result.headers));
  res.end(await result.text());
});
let browser;
const problems=[];
try {
  server.listen(0,"127.0.0.1");
  await once(server,"listening");
  const url="http://127.0.0.1:"+server.address().port;
  browser=await puppeteer.launch({executablePath:process.env.CHROME_PATH,headless:true});
  const p=await browser.newPage();
  p.setDefaultTimeout(8000);
  p.on("pageerror",e=>problems.push(e.message));
  p.on("console",e=>{if(e.type()==="error")problems.push(e.text())});
  p.on("request",r=>{if(!r.url().startsWith(url+"/")&&!r.url().startsWith("data:"))problems.push("external request")});
  await p.setViewport({width:1360,height:900});
  const response=await p.goto(url,{waitUntil:"networkidle0"});
  assert.equal(response.status(),200);
  assert.equal(response.headers()["x-robots-tag"],"noindex, nofollow");
  const capture=async(name,selector)=>{
    const element=await p.waitForSelector(selector);
    await element.screenshot({path:"evidence/"+name+".png"});
  };
  mkdirSync("evidence",{recursive:true});
  await p.screenshot({path:"evidence/01-website.png"});
  await p.focus("button.switch");
  await p.keyboard.press("Space");
  await p.waitForSelector('button[aria-checked="false"]');
  await p.waitForFunction(()=>document.querySelector(".traces").complete && document.querySelector(".traces").naturalWidth>0);
  assert.match(await p.$eval("#trace-result",e=>e.textContent),/look alike/);
  await capture("02-gateway",".instrument");
  await capture("03-conflicts","#demo");
  const report=async()=>{
    const link=await p.$eval("a[download]",a=>[a.download,a.href]);
    assert.match(link[0],/\.txt$/);
    return decodeURIComponent(link[1].slice(link[1].indexOf(",")+1));
  };
  assert.match(await report(),/Later challenge: 3 of 33/);
  await p.click(".presets button:nth-child(4)");
  await p.waitForSelector(".clear");
  assert.match(await report(),/Weight: 73 of 100/);
  await capture("04-grid","#demo");
  await p.select('[name="topic"]',"Product support");
  await p.select('[name="count"]',"Over 100");
  await p.click(".scope summary");
  assert.match(await p.$eval(".scope pre",n=>n.textContent),/Product support/);
  await capture("05-draft",".scope");
  await p.setViewport({width:390,height:844,isMobile:true});
  await p.goto(url,{waitUntil:"networkidle0"});
  await p.screenshot({path:"evidence/06-mobile.png"});
  assert.deepEqual(problems,[]);
  console.log("PASS: private worker hydration, switch, replay, report, support draft, mobile and resource isolation");
} finally {
  if(browser)await browser.close();
  server.close();
}
