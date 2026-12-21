// Reproduce the existing curves as smooth cubic segments. Bound drift against
// every original 3-unit sample, then ship the assets without client-side trig.
import {writeFileSync,readFileSync} from "node:fs";
import assert from "node:assert/strict";
function curve(x,k,side,down){
  const amp=Math.sin(x/570*Math.PI);
  const pulse=(center,width)=>Math.exp(-(((x-center)/width)**2));
  return 176+(k-.5)*62*(.28+amp)+
    (Math.sin(x*.035+k*3.8)*12 + Math.sin(x*.02-k*2)*8)*amp+
    side*(down?0:1)*(15+102*pulse(315+(k-.5)*84,44+k*8)+37*pulse(141-k*37,28)-
    34*pulse(216+k*24,34)+24*pulse(472,29))*amp+
    (down?1:0)*amp*32*Math.sin(x*.042-k*5);
}
let drift=0;
function contour(i,side,down){
  const at=x=>curve(x,i/32,side,down);
  const slope=x=>(at(x+0.1)-at(x-0.1))/0.2;
  const round=n=>Math.round(n*10)/10;
  let y=round(at(0)), a=round(y+5*slope(0)), path=`M0 ${y}C5 ${a}`;
  for(let x=15;x<=570;x+=15){
    const z=round(at(x)),b=round(z-5*slope(x));
    path+=`${x===15?' ':'S'}${x-5} ${b} ${x} ${z}`;
    for(let j=0;j<=5;j++){
      const t=j/5, u=1-t;
      const approx=u**3*y+3*u*u*t*a+3*u*t*t*b+t**3*z;
      drift=Math.max(drift,Math.abs(approx-at(x-15+j*3)));
    }
    y=z;a=2*z-b;
  }
  return `<path d="${path}" stroke-width="${i%8===0?1.6:.83}" stroke-opacity="${i%8===0?.98:roundOpacity(i)}"/>`;
}
const roundOpacity=i=>Math.round(38+i)/100;
for(const down of [false,true]){
  const group=side=>Array.from({length:33},(_,i)=>contour(i,side,down)).join("");
  const xml=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 570 350">
<defs>
<pattern id="grid" width="31" height="31" patternUnits="userSpaceOnUse"><path d="M31 0H0V31" fill="none" stroke="#74c49e" stroke-width=".65" opacity=".38"/><circle r="1.5" fill="#8ad8b2" opacity=".45"/></pattern>
<linearGradient id="fade"><stop stop-color="white" stop-opacity="0"/><stop offset=".11" stop-color="white"/><stop offset=".9" stop-color="white"/><stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient>
<mask id="edge"><rect width="570" height="350" fill="url(#fade)"/></mask>
<g id="first" fill="none">${group(-1)}</g>
</defs>
<g mask="url(#edge)">
<rect width="570" height="350" fill="url(#grid)"/>
<path stroke="#afdfc7" opacity=".4" d="M0 176H570M310 0V350" stroke-dasharray="4 6"/>
<use href="#first" stroke="#89f5bc"/>
${down?'<use href="#first" stroke="#ffac84" stroke-dasharray="5 5"/>':'<g fill="none" stroke="#ffac84">'+group(1)+'</g>'}
</g></svg>
`;
  const name=`public/trace-${down?'offline':'online'}.svg`;
  if(process.argv.includes("--check"))assert.equal(readFileSync(name,"utf8"),xml);
  else writeFileSync(name,xml);
}
console.log("Maximum trace deviation in viewBox units",drift.toFixed(3));
assert.ok(drift<0.5);
