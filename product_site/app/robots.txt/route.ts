import {origin} from "../publication";

export function GET(){
  const rules=origin ? "User-agent: *\nAllow: /\nSitemap: "+origin+"/sitemap.xml\n"
    : "User-agent: *\nDisallow: /\n";
  return new Response(rules,{headers:{"Content-Type":"text/plain; charset=utf-8","Cache-Control":"no-cache"}});
}
