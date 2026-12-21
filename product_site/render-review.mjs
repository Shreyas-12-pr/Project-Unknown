// Shared static React render. Only an explicit release build may use hosted settings.
import {build} from "esbuild";
import {readFileSync,writeFileSync,mkdirSync,cpSync,existsSync} from "node:fs";
import {gzipSync} from "node:zlib";
import {pathToFileURL} from "node:url";
import {resolve} from "node:path";
import assert from "node:assert/strict";

const release=process.argv.includes("--release");
const origin = release ? (process.env.SIGNALTRIAL_PUBLIC_ORIGIN || "").trim().replace(/\/$/,"")
  : process.argv.includes("--public-test") ? "https://signaltrial.example" : "";
const dir = release ? ".release" : origin ? "audit-public" : "audit-private";
mkdirSync(dir,{recursive:true});
cpSync("public",dir,{recursive:true});
const config = {
  bundle:true, minify:true, jsx:"automatic", target:"es2022", logLevel:"error",
  define:{"process.env.NODE_ENV":'"production"', "process.env.SIGNALTRIAL_PUBLIC_ORIGIN":JSON.stringify(origin)},
};
const input=contents=>({contents,resolveDir:process.cwd(),loader:"tsx"});
const shared='import Home from "./app/page";';
await build({...config,platform:"node",packages:"external",format:"esm",loader:{".css":"empty"},
  stdin:input(shared+'import {renderToString} from "react-dom/server"; export {metadata} from "./app/layout"; export const html=renderToString(<Home/>);'),
  outfile:".review.mjs"});
const {metadata,html}=await import(pathToFileURL(resolve(".review.mjs")));
await build({...config,stdin:input(shared+'import {hydrateRoot} from "react-dom/client";hydrateRoot(document.getElementById("app"),<Home/>);'),outfile:dir+"/app.js"});
await build({...config,entryPoints:["app/globals.css"],outfile:dir+"/site.css"});
const canonical=metadata.alternates?.canonical;
const esc=s=>String(s).replaceAll("&","&amp;").replaceAll('"',"&quot;").replaceAll("<","&lt;");
const meta=metadata.robots?.index===false ? '<meta name="robots" content="noindex,nofollow">' : '';
const social=metadata.openGraph ? Object.entries({type:"website",site_name:"SignalTrial",title:metadata.title,
  description:metadata.description,...(canonical?{url:canonical}:{})}).map(([key,val])=>'<meta property="og:'+key+'" content="'+esc(val)+'">').join("")+
  '<meta name="twitter:card" content="summary"><meta name="twitter:title" content="'+esc(metadata.title)+'"><meta name="twitter:description" content="'+esc(metadata.description)+'">' : "";
const file='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+
  '<title>'+esc(metadata.title)+'</title><meta name="description" content="'+esc(metadata.description)+'">'+meta+social+
  (canonical?'<link rel="canonical" href="'+esc(canonical)+'">':'')+
  '<link rel="icon" href="/favicon.svg"><link rel="stylesheet" href="/site.css"><script defer src="/app.js"></script></head><body><div id="app">'+html+'</div></body></html>';
if(release){
  assert.ok(!html.includes("@example.invalid") && html.includes("mailto:"),"Set the approved hosted recipient first");
  assert.ok(!origin.includes(".example"),"Never publish the reserved review origin");
}
writeFileSync(dir+"/index.html",file);
if(existsSync("app/robots.txt/route.ts")){
  assert.equal(canonical,origin ? origin+"/" : undefined);
  assert.equal(Boolean(meta),!origin);
  for(const path of ["robots.txt","sitemap.xml"]){
    await build({...config,platform:"node",format:"esm",entryPoints:["app/"+path+"/route.ts"],outfile:".review-"+path+".mjs"});
    const {GET}=await import(pathToFileURL(resolve(".review-"+path+".mjs")));
    const response=await GET(), text=await response.text();
    if(path==="sitemap.xml" && !origin){assert.equal(response.status,404); continue;}
    assert.equal(response.status,200);
    if(origin)assert.ok(text.includes(origin+"/"));
    else assert.ok(!text.includes("Sitemap:"));
    writeFileSync(dir+"/"+path,text);
  }
  const ld=JSON.parse(file.match(/<script type="application\/ld\+json">([^<]+)<\/script>/)[1]);
  assert.equal(ld.name,"SignalTrial");
  assert.equal(ld.url,canonical);
  assert.equal((html.match(/<main\b/g)||[]).length,1);
  assert.equal((html.match(/<h1\b/g)||[]).length,1);
  const ids=Array.from(html.matchAll(/ id="([^"]+)"/g),m=>m[1]);
  assert.equal(new Set(ids).size,ids.length);
  for(const [,anchor] of html.matchAll(/ href="#([^"]+)"/g))assert.ok(ids.includes(anchor),anchor);
}
for (const name of ["index.html","app.js","site.css"]){
  const data=readFileSync(dir+"/"+name);
  console.log(dir,name,data.length,"bytes",gzipSync(data).length,"gzip");
}
