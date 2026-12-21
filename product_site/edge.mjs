// A fixed response table is sufficient for this read-only, synthetic replay.
// All access decisions remain with the managed site's authentication layer.
const types={html:"text/html",js:"text/javascript",css:"text/css",svg:"image/svg+xml",txt:"text/plain",xml:"application/xml",json:"application/json"};
const security={
  "X-Content-Type-Options":"nosniff",
  "Referrer-Policy":"no-referrer",
  "Permissions-Policy":"camera=(), microphone=(), geolocation=(), payment=()",
  "Content-Security-Policy":"default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
  "X-Frame-Options":"DENY"
};
export function createWorker(files){
  const page=files["/"];
  const ready=Boolean(page?.includes("id=\"demo\"") && page.includes('id="pilot"') &&
    page.includes("mailto:") && files["/app.js"] && files["/site.css"] &&
    files["/trace-online.svg"] && files["/trace-offline.svg"] && files["/robots.txt"] && files["/favicon.svg"] &&
    (page.includes("noindex") || files["/sitemap.xml"]));
  const privatePage=page?.includes("noindex");
  return {
    fetch(request){
      const path=new URL(request.url).pathname;
      const headers=new Headers({...security,"Cache-Control":"private, no-store"});
      if(privatePage)headers.set("X-Robots-Tag","noindex, nofollow");
      const reply=(status,body,type="txt")=>{
        headers.set("Content-Type",types[type]+"; charset=utf-8");
        return new Response(request.method==="HEAD"?null:body,{status,headers});
      };
      if(!["GET","HEAD"].includes(request.method)){
        headers.set("Allow","GET, HEAD");
        return reply(405,"Read-only site");
      }
      if(!ready){
        console.error("signaltrial.bundle_unavailable");
        return reply(503,"Temporarily unavailable");
      }
      if(path==="/healthz")return reply(200,'{"status":"ok"}',"json");
      if(path==="/favicon.ico")return reply(200,files["/favicon.svg"],"svg");
      if(!Object.hasOwn(files,path))return reply(404,"Page unavailable");
      // Revalidate named assets on the next session, never serve a stale HTML shell.
      if(path==="/")console.info("signaltrial.page_served");
      else if(/\.(svg|css|js)$/.test(path))headers.set("Cache-Control","private, max-age=0, must-revalidate");
      return reply(200,files[path],path==="/"?"html":path.split(".").at(-1));
    }
  };
}
