// Package exactly the authored document, generated assets and crawler responses.
import "./render-review.mjs";
import {readFileSync,writeFileSync} from "node:fs";
import {createWorker} from "./edge.mjs";
import assert from "node:assert/strict";
const release=process.argv.includes("--release");
const dir=release?".release":process.argv.includes("--public-test")?"audit-public":"audit-private";
const files={"/":readFileSync(dir+"/index.html","utf8")};
const published=files["/"].includes('rel="canonical"');
for(const key of ["app.js","site.css","trace-online.svg","trace-offline.svg","favicon.svg","robots.txt",...(published?["sitemap.xml"]:[])])
  files["/"+key]=readFileSync(dir+"/"+key,"utf8");
const worker=createWorker(files);
for(const key of Object.keys(files)){
  const r=worker.fetch(new Request("https://localhost"+key));
  assert.equal(r.status,200);
  assert.equal(await r.text(),files[key]);
}
writeFileSync(".edge-assets.json",JSON.stringify(files));
