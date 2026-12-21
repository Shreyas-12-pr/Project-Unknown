import {canonical} from "../publication";

export function GET(){
  if(!canonical)return new Response(null,{status:404,headers:{"Cache-Control":"no-store"}});
  const xml=`<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>${canonical}</loc></url></urlset>`;
  return new Response(xml,{headers:{"Content-Type":"application/xml; charset=utf-8","Cache-Control":"no-cache"}});
}
