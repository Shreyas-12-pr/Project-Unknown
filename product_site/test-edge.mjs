import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {createWorker} from "./edge.mjs";
const files=JSON.parse(readFileSync(".edge-assets.json","utf8"));
const worker=process.argv.includes("--built") ? (await import("./dist/server/index.js")).default : createWorker(files);
const get=(path,method="GET")=>worker.fetch(new Request("https://localhost"+path,{method}));
const home=await get("/");
assert.equal(home.status,200);
assert.equal(await home.text(),files["/"]);
assert.match(home.headers.get("content-security-policy"),/script-src 'self'/);
assert.equal(home.headers.get("x-content-type-options"),"nosniff");
assert.match(home.headers.get("cache-control"),/no-store/);
assert.match(files["/"],/property="og:title"/);
for(const path of Object.keys(files)){
  const r=await get(path);
  assert.equal(await r.text(),files[path]);
}
const isPrivate=files["/"].includes("noindex");
assert.equal(home.headers.has("x-robots-tag"),isPrivate);
assert.equal((await get("/sitemap.xml")).status,isPrivate?404:200);
const legacy=await get("/favicon.ico");
assert.equal(legacy.status,200);
assert.match(legacy.headers.get("Content-Type"),/^image\/svg\+xml/);
assert.equal(await legacy.text(),files["/favicon.svg"]);
for(const key of ["/favicon.svg",...(isPrivate?[]:["/sitemap.xml"])]){
  const partial={...files};
  delete partial[key];
  assert.equal(createWorker(partial).fetch(new Request("https://localhost/healthz")).status,503);
}
assert.equal((await get("/not-found")).status,404);
assert.equal((await get("/","POST")).status,405);
assert.equal(await (await get("/","HEAD")).text(),"");
assert.deepEqual(await (await get("/healthz")).json(),{status:"ok"});
assert.equal(createWorker({}).fetch(new Request("https://localhost/healthz")).status,503);
console.log("PASS: routes, status, security headers, body parity, private settings and failure state");
