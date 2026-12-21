// Explicit operator configuration only. Never derive canonical URLs from a request header.
export function launchOrigin(raw?:string){
  if(!raw?.trim())return null;
  const site=new URL(raw.trim());
  if(site.protocol!=="https:"||site.username||site.password||site.port||
     site.href!==site.origin+"/"||site.hostname==="localhost"||!site.hostname.includes("."))
    throw new Error("Use a bare HTTPS origin for SIGNALTRIAL_PUBLIC_ORIGIN.");
  return site.origin;
}
export const origin=launchOrigin(process.env.SIGNALTRIAL_PUBLIC_ORIGIN);
export const canonical=origin?origin+"/":undefined;
export const title="SignalTrial | Test telemetry cuts with incident replay";
export const description="Compare monitoring signals before reducing observability costs. Replay a checkout outage and see which incidents look alike when a collector fails.";
