/*! visi (54a88aa) https://github.com/joshkim456/visi
MIT License

Copyright (c) 2026 joshkim456

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
*/
var VISI=(()=>{var Pt=Object.defineProperty;var xr=Object.getOwnPropertyDescriptor;var vr=Object.getOwnPropertyNames;var Sr=Object.prototype.hasOwnProperty;var Mr=(e,t)=>{for(var o in t)Pt(e,o,{get:t[o],enumerable:!0})},Ar=(e,t,o,n)=>{if(t&&typeof t=="object"||typeof t=="function")for(let a of vr(t))!Sr.call(e,a)&&a!==o&&Pt(e,a,{get:()=>t[a],enumerable:!(n=xr(t,a))||n.enumerable});return e};var kr=e=>Ar(Pt({},"__esModule",{value:!0}),e);var qs={};Mr(qs,{createVisi:()=>va,mount:()=>lr});var Zo={fur:.4,flow:.2,ballSize:.7,spikeSize:1.3,waveLength:.6,spins:2,chin:.45,glow:.7,soft:.5},Lt=.45,Qo=.3,en=.3,tn=.1,Nt={height:.92,width:1.15},pe=[[.74,.6,.8],[.74,.4,.62],[.94,.36,.5],[.96,.4,.4],[.97,.55,.22],[1,.9,.12]],Ko=[.97,.5,.13],Jo=[1,.86,.25],me=[{x:0,depth:.03,radius:.05,color:Ko},{x:-.25,depth:.03,radius:.035,color:Jo},{x:.25,depth:.03,radius:.035,color:Jo},{x:0,depth:.11,radius:.085,color:Ko},{x:-.62,depth:.21,radius:.12,color:[.64,.55,.84]},{x:.77,depth:.22,radius:.11,color:[.72,.64,.88]},{x:.3,depth:.25,radius:.085,color:[.8,.76,.42]},{x:-.53,depth:.33,radius:.13,color:[.5,.62,.86]},{x:.3,depth:.35,radius:.12,color:[.56,.82,.62]},{x:0,depth:.47,radius:.16,color:[.5,.82,.86]}],on=.34,A={centre:{x:0,y:0},radius:.125,spikeGap:.045,spikeHeight:.2,pace:.78,ease:7,landing:6,spinPace:.6,spinLanding:5,wobbleHz:2.3,wobbleDamping:.17,wobblePush:.55,stirPush:.07,waveKnock:2.2,wavePace:[.8,1.5],waveGap:.2,eyeReach:.64,eyeRise:.2},Bt=.11,We={shut:30,open:12},Ht={x:.108,y:.048},nn=.035,an=.06,Ot={x:.03,y:.022},Ae={swing:24,slide:.2,wander:.1},at={hz:3.1,damping:.3,kick:9},rn=.5,sn=.35,ln=6,un=1.15,hn=.022,cn=.5,dn=.6,rt=.155;var Y=["calm","warm","curious","unsure","delighted","startled","angry","deflated","docile","disdainful","neutral"];function It(e,t){let[o,n,a]=e,r=.299*o+.587*n+.114*a,l=.596*o-.274*n-.322*a,s=.211*o-.523*n+.312*a,i=t*Math.PI/180,h=Math.cos(i)*l-Math.sin(i)*s,u=Math.sin(i)*l+Math.cos(i)*s,f=m=>Math.min(1,Math.max(0,m));return[f(r+.956*h+.621*u),f(r-.272*h-.647*u),f(r-1.106*h+1.703*u)]}var Er=[0,0,0,0,1,1,1,2,2,2],Tr=[0,.12,.12,-.04,0,.1,-.08,.06,-.06,0];function j(e,t,o){let n=[e,t,o];return Er.flatMap((a,r)=>n[a].map(l=>Math.min(1,Math.max(0,l+Tr[r]))))}var J={eyeWide:1,eyeTall:1,eyeTilt:0,eyeSize:1,uneven:0,lidTop:2,lidTopLean:0,lidBottom:2,lidBottomLean:0,glow:1,gazeX:0,gazeY:0},Z={headWide:1,headTall:1,shoulders:1,chin:0,sag:0,lift:0,nod:0,roll:0,lean:0,sprout:0,sproutAt:0,sproutSpread:.3,sproutTall:.08,sproutFat:.02,sproutBud:0,sproutBeat:4,sproutDroop:0,sproutCount:7,sproutUp:0,sproutJolt:0,fur:.5,furPace:.6,furLength:.6,furUp:0,furRag:1,furFine:1,furOften:.8,flowX:.5,flowY:.5,swirl:.2,flowPace:1,hue:0,hueTake:1,bounce:0,dart:0,tremble:0,pop:0},le={calm:{...J,...Z,ramp:[.2,.3,.78,.22,.42,.9,.26,.55,.96,.36,.68,.98,.5,.8,.99,.68,.9,1],body:j([.55,.8,.98],[.36,.56,.94],[.34,.4,.86]),fur:.5,furPace:.6,furLength:.6},warm:{...J,...Z,ramp:pe.flat(),body:me.flatMap(e=>[...e.color]),eyeWide:1.18,eyeTilt:-19,eyeSize:1.12,lidBottom:.3,lidBottomLean:.2,headWide:1.05,headTall:.98,chin:.25,shoulders:1.02,sag:.012,nod:.04,roll:.06,lean:.02,pop:-.5,fur:.4,furPace:.4,furRag:.6,furFine:1.1,furOften:.5,furLength:.9,flowX:.2,flowY:.7,swirl:.3},curious:{...J,...Z,ramp:[.72,.55,.96,.55,.55,.98,.4,.7,.98,.34,.86,.9,.46,.92,.7,.76,.96,.45],body:j([.6,.94,.58],[.4,.78,.94],[.62,.56,.96]),eyeWide:1.05,eyeTall:1.14,eyeTilt:-13,eyeSize:1.1,uneven:.32,headTall:1.04,shoulders:.97,sag:-.008,lift:.01,nod:.03,roll:.24,lean:.04,pop:.5,fur:.9,furPace:1.1,furFine:.9,furOften:.7,furLength:.35,flowX:1.6,flowY:.3,swirl:.3},unsure:{...J,...Z,ramp:[.74,.73,.8,.69,.66,.82,.66,.7,.78,.68,.77,.71,.74,.81,.64,.82,.83,.6],body:j([.76,.8,.64],[.68,.7,.8],[.64,.66,.84]),eyeTall:.96,eyeTilt:-21,uneven:.12,lidTop:.7,lidTopLean:-.3,headWide:.98,headTall:.98,chin:.1,shoulders:.94,sag:.02,lift:-.01,nod:.03,roll:-.09,lean:-.02,dart:1,pop:-.3,fur:.8,furPace:.9,furRag:3,furFine:.9,furOften:.9,furLength:.22,flowX:-.6,flowY:.2,swirl:.9},delighted:{...J,...Z,ramp:[1,.56,.76,1,.45,.6,1,.5,.4,1,.66,.25,1,.83,.2,1,.95,.36],body:j([1,.86,.26],[1,.58,.36],[1,.48,.66]),eyeWide:1.25,eyeTall:1.1,eyeTilt:-25,eyeSize:1.28,lidBottom:.05,lidBottomLean:.3,headWide:1.1,headTall:1.02,chin:.4,shoulders:1.04,sag:-.03,lift:.02,nod:-.04,lean:.05,bounce:1,pop:1,fur:1.2,furPace:1.4,furRag:1.2,furFine:1.1,furOften:1,furLength:.7,furUp:1,flowX:.8,flowY:1.4,swirl:1.2},startled:{...J,...Z,ramp:[.96,.98,1,.8,.93,1,.7,.9,.98,.8,.95,.86,.95,.97,.7,1,.95,.56],body:j([.96,.96,.7],[.76,.92,.96],[.86,.9,1]),eyeWide:1.08,eyeTall:1.24,eyeTilt:-25,eyeSize:1.5,headWide:.93,headTall:1.15,shoulders:.9,sag:-.05,lift:.03,nod:-.06,lean:-.03,sprout:1,sproutSpread:.2,sproutTall:.07,sproutFat:.024,sproutBeat:26,pop:1.6,sproutJolt:1,fur:1.7,furPace:2.6,furRag:2.6,furFine:.8,furOften:1,furLength:.3,furUp:1,flowX:0,flowY:3,swirl:.2},angry:{...J,...Z,ramp:[1,.8,.26,1,.5,.15,.98,.28,.12,.9,.14,.14,.79,.08,.2,.62,.05,.22],body:j([.8,.1,.16],[.93,.24,.12],[.6,.06,.24]),eyeWide:1.15,eyeTall:1.05,eyeTilt:-25,eyeSize:1.3,lidTop:.42,lidTopLean:.42,lidBottom:2,headWide:1.14,headTall:.94,chin:.55,shoulders:1.06,sag:-.045,lift:-.02,nod:.1,lean:.05,tremble:.5,pop:-1,sprout:1,sproutSpread:.8,sproutTall:.03,sproutFat:.009,sproutCount:13,sproutBud:0,sproutBeat:9,sproutUp:1,fur:1.8,furPace:2.2,furRag:1.6,furFine:1.5,furOften:1,furLength:.5,furUp:1,flowX:0,flowY:2.4,swirl:.15,hueTake:.38},deflated:{...J,...Z,ramp:[.5,.56,.7,.46,.52,.68,.42,.5,.66,.42,.52,.62,.46,.56,.6,.52,.6,.6],body:j([.5,.58,.6],[.44,.5,.64],[.4,.44,.6]),eyeWide:1.1,eyeTall:.8,eyeTilt:5,eyeSize:.95,lidTop:.3,lidTopLean:-.4,gazeY:-.9,headWide:.97,headTall:.94,chin:.5,shoulders:.88,sag:.06,lift:-.045,nod:.2,roll:.1,lean:-.04,sproutCount:3,sprout:1,sproutAt:3.1416,sproutSpread:.34,sproutTall:.008,sproutFat:.012,sproutBud:.016,sproutBeat:1.3,pop:-.8,fur:.25,furPace:.3,furRag:.5,furFine:1.3,furOften:.1,furLength:.8,furUp:-1,flowX:0,flowY:-.5,swirl:0},docile:{...J,...Z,ramp:[.3,.68,.52,.36,.74,.54,.45,.8,.56,.56,.86,.6,.68,.9,.66,.8,.95,.74],body:j([.72,.92,.68],[.44,.78,.58],[.34,.66,.56]),eyeTall:.84,eyeSize:.85,gazeY:.45,headWide:.99,headTall:.98,chin:.2,shoulders:.95,sag:.018,lift:-.012,nod:.12,lean:-.03,pop:-.3,fur:.35,furPace:.35,furRag:.4,furFine:1.1,furOften:.4,furLength:1.1,flowX:.15,flowY:.3,swirl:.1},disdainful:{...J,...Z,ramp:[.36,.22,.58,.44,.23,.6,.53,.25,.62,.62,.3,.64,.7,.4,.7,.78,.54,.8],body:j([.72,.46,.74],[.5,.26,.62],[.36,.22,.52]),eyeWide:1.2,eyeTilt:-15,eyeSize:1.05,lidTop:.15,gazeY:-.3,headTall:1.02,chin:.1,shoulders:1.03,lift:.012,nod:-.1,lean:-.02,pop:.3,fur:.6,furPace:.35,furRag:.3,furFine:1.2,furOften:.2,furLength:.5,furUp:-1,flowX:0,flowY:-.25,swirl:.05},neutral:{...J,...Z,ramp:[.72,.64,.46,.76,.68,.5,.8,.73,.54,.84,.78,.59,.88,.83,.65,.92,.88,.72],body:j([.9,.85,.66],[.82,.75,.56],[.74,.66,.5]),eyeWide:1.19,eyeSize:1.05,fur:.5,furPace:.7,furRag:.8,furOften:.6,furLength:.6,flowX:.4,flowY:.4,swirl:.15,hueTake:1.4}};function De(e){return{...e,ramp:[...e.ramp],body:[...e.body]}}function qe(e,t){for(let o of Object.keys(e)){let n=e[o];if(typeof n=="number")t[o]=n;else{let a=t[o];for(let r=0;r<n.length;r++)a[r]=n[r]}}return t}var Fr=["eyeWide","eyeTall","eyeTilt","eyeSize","uneven","lidTopLean","lidBottomLean","gazeX","gazeY","headWide","headTall","shoulders","chin","sag","lift","nod","roll","lean","bounce","dart","tremble"],_t=1.5;function pn(e,t,o){if(o===1)return e;for(let n of Fr)e[n]=t[n]+(e[n]-t[n])*o;for(let n of["lidTop","lidBottom"])e[n]<_t&&(e[n]=_t+(e[n]-_t)*o);return e}var zr=["headWide","headTall","shoulders","chin","sag","lift","nod","roll","lean","eyeWide","eyeTall","eyeTilt","eyeSize","uneven","lidTop","lidTopLean","lidBottom","lidBottomLean"],st=new WeakMap,Rr=["ramp","body"],fn=new Set(["eyeWide","eyeTall","eyeTilt","eyeSize","uneven","lidTop","lidTopLean","lidBottom","lidBottomLean","gazeX","gazeY"]),Ct=new WeakMap,D={settle:4.74,eyes:1.5,shapes:1.15,colours:.8,shapeDamping:.7,over:.7,least:.2,most:2};function mn(e,t,o,n,a,r,l){let s=r/l;for(let i=0;i<l;i++)t=(t+n*n*(o-e)*s)/(1+2*a*n*s),e+=t*s;return[e,t]}function Wt(e,t,o,n){if(o<=0)return;let a=D.settle/Math.max(.05,n),r=st.get(e);r||st.set(e,r={});let l=Math.max(1,Math.ceil(o*240));for(let s of Object.keys(t)){let i=t[s],h=e[s];if(typeof i!="number"||h===void 0||h===i&&!r[s])continue;let u=zr.includes(s)&&!fn.has(s),f=a*(fn.has(s)?D.eyes:u?D.shapes:1),[m,b]=mn(h,r[s]??0,i,f,u?D.shapeDamping:1,o,l);e[s]=m,r[s]=b}}function bn(e,t,o,n){if(o<=0)return;Wt(e,t,o,n);let a=D.settle/Math.max(.05,n),r=Math.max(1,Math.ceil(o*240)),l=Ct.get(e);l||Ct.set(e,l={ramp:[],body:[]});for(let s of Rr){let i=e[s],h=t[s];for(let u=0;u<h.length;u++){let[f,m]=mn(i[u],l[s][u]??0,h[u],a*D.colours,1,o,r);i[u]=f,l[s][u]=m}}}function yn(e,t){qe(t,e),st.delete(e),Ct.delete(e)}function wn(e,t){Object.assign(e,t),st.delete(e)}function Dt(e,t,o,n,a=0){for(let r=0;r<e.length;r+=3){let l=r/3,s=a+o*(Math.sin(t*.47+l*1.3)+.6*Math.sin(t*.83+l*2.9)),[i,h,u]=It([e[r],e[r+1],e[r+2]],s);n[r]=i,n[r+1]=h,n[r+2]=u}return n}var Ee=["up-nod","hard-nod","soft-nod","small-beat","eye-lead","body-lift","reverse","gap","hold","take","shake","tilt","look-away","glance","lean-in"],Pr=["soft-nod","tilt","shake","glance"];function vn(e,t){return e==="speaking"||e==="listening"&&t!==void 0&&Pr.includes(t)}var ke=["nod","lift","roll","turn","gazeX","gazeY","wide","squint","sag","lean","sway","pause","push"],gn=new Set(["roll","turn","gazeX","sway"]),Lr={nod:"head",lift:"head",roll:"head",turn:"head",gazeX:"eyes",gazeY:"eyes",wide:"eyes",squint:"eyes",sag:"body",lean:"body",sway:"body",pause:null,push:null},ue={nod:.065,lift:.01,roll:.05,turn:.3,gazeX:1,gazeY:1,wide:1,squint:1,sag:.014,lean:.012,sway:.012,pause:1,push:1},v={fps:24,hz:4.5,settle:2.2,fastest:20,sizeHigh:.8,sizeSad:.4,fasterHigh:1,slowerLow:.4,sizeSpread:.12,lengthSpread:.1,wideSize:.2,wideTall:.08,wideLids:.5,squint:.5,squintTall:.12,squintSize:.06,squintAhead:.06,squintHold:2,squintHz:5,squintDamping:1.25,squintBack:3,blinkAfter:6,flowPush:3,pushHz:7,pushBack:1.8,pushFrames:3,gazeMost:[1.2,2],wideMost:[1,1.6],squintMost:[1,1.5],turnMost:[.6,1],rest:1e-4,step:1/240},N={hz:2,damping:.5,nod:.5,lift:.5,sag:.25,roll:.5,turn:.5,sway:.5,colour:.12,swirl:.6,colourMost:[.25,.5],fur:.2,furMost:[.5,1],furLeast:[.25,.5],front:.08,frontMost:[.2,.35],rest:1e-4},_={hz:6,headHz:2.2,headDamping:.6,phraseHz:.9,breath:.5,fur:.14,push:.7,nod:.012,drop:.0015,rise:.004,shoulders:.004,lean:.006,roll:.02,babble:{syllables:4.6,phrases:[2.3,1.4,3.1],breaths:[.6,.55,.8]}},be=2.6,X=v.settle,Ye={"up-nod":{evokes:"Lift, openness, a bright or asking tone.",why:"Richard Williams's up accent. Graf 2002 found a small dip then a rise at the start of most sentences (one speaker). The asking tone is an inference.",when:"The first stress of a sentence. Questions.",lag:{eyes:0,head:2,body:4},stroke:{at:4,way:-1},beat:8.5,weight:2,rest:1,moves:{gazeY:[{at:0,to:.5},{at:11,to:0}],nod:[{at:0,to:.35,hz:3},{at:4,to:-1},{at:8.5,to:0,hz:be}],lift:[{at:0,to:-.3,hz:3},{at:4,to:1},{at:8.5,to:0,hz:be}],roll:[{at:4,to:.35},{at:8.5,to:0,hz:be}],sag:[{at:4,to:-.4},{at:8.5,to:0,hz:X}]}},"hard-nod":{evokes:"Force and certainty.",why:"Williams's hard accent. Kelly: the biggest move of a line lands on its operative word.",when:"Once a line at most, on the word that matters most. High-arousal lines.",lag:{eyes:0,head:2,body:3},stroke:{at:4,way:1},beat:8,weight:1.5,rest:1,blink:.5,moves:{gazeY:[{at:0,to:-.5},{at:10,to:0}],nod:[{at:0,to:-.15,hz:3},{at:4,to:1,hz:3.4,damping:.5},{at:9,to:0,hz:3}],lift:[{at:0,to:.15,hz:3},{at:4,to:-.8,hz:3.4,damping:.5},{at:9,to:0,hz:3}],sag:[{at:4,to:.5},{at:9,to:0,hz:X}]}},"soft-nod":{evokes:"Gentleness, agreement, thought.",why:"Williams's soft accent. Thomas and Johnston: the same head move played slowly reads as thoughtful.",when:"Mid-phrase, where the line keeps flowing. Calm, warm and deflated lines.",lag:{eyes:0,head:3,body:5},stroke:{at:4,way:1},beat:9.15,turns:!0,weight:2,rest:1,moves:{gazeY:[{at:0,to:-.3,hz:3},{at:12,to:0,hz:1.5}],nod:[{at:0,to:-.1,hz:2.5},{at:4,to:.7,hz:3.2},{at:9.1,to:0,hz:2.5}],lift:[{at:0,to:.1,hz:2.5},{at:4,to:-.5,hz:3.2},{at:9.1,to:0,hz:2.5}],roll:[{at:4,to:.4,hz:3.2},{at:9.1,to:0,hz:2.5}],turn:[{at:4,to:.25,hz:3.2},{at:9.1,to:0,hz:2.5}],sag:[{at:4,to:.3,hz:2},{at:9.1,to:0,hz:1.6}]}},"small-beat":{evokes:"Rhythm, keeping time, no emphasis.",why:"Kelly: lesser stresses get a small head move. Graf 2002: about 40% of accents carry a clear nod.",when:"The other stressed words in a line.",lag:{eyes:0,head:1.5,body:3},stroke:{at:0,way:1},beat:3,weight:3,rest:1,moves:{nod:[{at:0,to:.4,hz:5},{at:3,to:0,hz:3.6}],lift:[{at:0,to:-.3,hz:5},{at:3,to:0,hz:3.6}],turn:[{at:0,to:.3,hz:5},{at:3,to:0,hz:3.6}]}},"eye-lead":{evokes:"Thought. It decided before it moved.",why:"Lasseter 1994: lead with the eyes. The Disney gaze robot.",when:"The start of a line or a change of thought.",lag:{eyes:0,head:3,body:5},stroke:{at:0,way:1},beat:4.5,weight:1.5,rest:1,moves:{gazeY:[{at:0,to:-1},{at:9,to:0,hz:3}],gazeX:[{at:0,to:.5},{at:9,to:0,hz:3}],turn:[{at:0,to:.45},{at:4.5,to:0,hz:be}],nod:[{at:0,to:.7},{at:4.5,to:0,hz:be}],lift:[{at:0,to:-.5},{at:4.5,to:0,hz:be}],sag:[{at:0,to:.3},{at:4.5,to:0,hz:X}]}},"body-lift":{evokes:"A breath in, energy gathering.",why:"Johnston note 7: the body lifts four frames before the word. Takayama 2011: showing forethought raised readability and appeal.",when:"Just before the main word of an excited line.",lag:{body:0,eyes:2,head:4},stroke:{at:0,way:-1},beat:5,weight:1.5,rest:1,moves:{sag:[{at:0,to:-1},{at:9,to:0,hz:X}],lean:[{at:0,to:1},{at:9,to:0,hz:X}],gazeY:[{at:0,to:.4},{at:7,to:0}],nod:[{at:0,to:-.6},{at:5,to:0,hz:X}],lift:[{at:0,to:.8},{at:5,to:0,hz:X}]}},reverse:{evokes:"A change of mind or attitude.",why:"Larson and Kelly: the strongest tool for a big emotional turn.",when:"The turn in a line. Once in a passage.",lag:{body:0,eyes:1,head:3},stroke:{at:5,way:0},beat:8.5,weight:.7,rest:3,blink:.4,moves:{sway:[{at:0,to:-.5},{at:5,to:1},{at:24,to:0,hz:1}],gazeX:[{at:0,to:-.3},{at:5,to:.6},{at:14,to:0,hz:2}],roll:[{at:0,to:-.5},{at:5,to:1},{at:24,to:0,hz:1}],turn:[{at:0,to:-.4},{at:5,to:.8},{at:24,to:0,hz:1}]}},gap:{evokes:"Suspense, weight on the next word.",why:"Kelly: a pause just before the climax.",when:"Right before the single most important word.",lag:{eyes:5,head:7,body:9},stroke:{at:0,way:-1},beat:4,weight:1,rest:2,moves:{pause:[{at:0,to:1,hz:8},{at:6,to:0,hz:5}],gazeY:[{at:0,to:.3},{at:5,to:0}],nod:[{at:0,to:-.35},{at:4,to:0,hz:X}],lift:[{at:0,to:.4},{at:4,to:0,hz:X}],sag:[{at:0,to:-.25},{at:4,to:0,hz:X}]}},hold:{evokes:"Sincerity. It lets the line land.",why:"Kelly on pause. Lasseter 1994: a full stop looks dead, so one part keeps drifting.",when:"After the line that matters most.",lag:{eyes:0,head:0,body:0},stroke:null,beat:null,weight:.6,rest:3,moves:{pause:[{at:0,to:.85,hz:3},{at:20,to:0,hz:1.5}]}},take:{evokes:"Surprise.",why:"A. Williams 2020: dip, snap to a wide extreme for two frames, settle.",when:"A reaction to something unexpected. Rare.",lag:{eyes:0,head:2,body:4},stroke:{at:4,way:-1},beat:8,weight:.4,rest:3,blink:.6,moves:{gazeY:[{at:0,to:-.5},{at:5,to:.4},{at:10,to:0}],wide:[{at:7,to:1,hz:8},{at:11,to:0,hz:2.5}],nod:[{at:0,to:.8},{at:4,to:-1,hz:8},{at:8,to:0,hz:2}],lift:[{at:0,to:-.7},{at:4,to:1.2,hz:8},{at:8,to:0,hz:2}],sag:[{at:0,to:.6},{at:3,to:-.8,hz:8},{at:7,to:0,hz:X}]}},shake:{evokes:"No. Also very, or not sure.",why:"McClave 2000: speakers' head movements carry meaning, with patterns for intensification and for uncertain statements (abstract read). Kendon 2002 on the head shake, not read.",when:"On the word that refuses or denies. On an intensifier.",lag:{eyes:0,head:0,body:2},stroke:{at:0,way:0},beat:2.5,weight:.8,rest:2,moves:{turn:[{at:0,to:.7,hz:6},{at:2.5,to:-.7,hz:6},{at:5.5,to:.4,hz:6},{at:8.5,to:0,hz:3}],gazeX:[{at:0,to:-.25,hz:6},{at:2.5,to:.25,hz:6},{at:5.5,to:-.15,hz:6},{at:8.5,to:0,hz:3}],sway:[{at:0,to:-.2,hz:4},{at:2.5,to:.2,hz:4},{at:8.5,to:0,hz:X}]}},tilt:{evokes:"A question, doubt, or fondness.",why:"Head tilts are reported to convey interest, uncertainty and questioning (a 2025 review of conversational head gestures, arXiv 2512.03636, snippet read). McClave 2000 links head movement to uncertain statements.",when:"A question. A line it is not sure of. A fond line.",lag:{eyes:0,head:1,body:3},stroke:{at:0,way:0},beat:6,weight:1,rest:2,moves:{roll:[{at:0,to:1,hz:3},{at:14,to:0,hz:1.6}],lift:[{at:0,to:.3,hz:3},{at:14,to:0,hz:1.6}],gazeY:[{at:0,to:.2},{at:12,to:0}],sway:[{at:0,to:-.35,hz:2.5},{at:14,to:0,hz:1.4}]}},"look-away":{evokes:"Thinking. Searching for the word.",why:"Andrist 2013: speakers look away while they think, for about 3.5 seconds, starting before they speak. Lasseter 1994: the eyes lead the head.",when:"Just before an answer. Mid-line, at a word it has to find.",lag:{eyes:0,head:3,body:6},stroke:{at:0,way:0},beat:6,weight:.8,rest:3,moves:{gazeX:[{at:0,to:1},{at:16,to:0,hz:3}],gazeY:[{at:0,to:.6},{at:16,to:0,hz:3}],turn:[{at:0,to:.8,hz:2.6},{at:16,to:0,hz:2.2}],nod:[{at:0,to:-.3,hz:2.6},{at:16,to:0,hz:2.2}],roll:[{at:0,to:.3,hz:2.6},{at:16,to:0,hz:2}]}},glance:{evokes:"This one. That one. A place for each thing it names.",why:"McClave, Kim, Tamer and Mileff 2007: the head takes a new position for each item of a list, in four languages (abstract read). McClave 2000: the head points to what is talked about.",when:"Each item of a list. Each of two alternatives. A thing on the screen.",lag:{eyes:0,head:2,body:4},stroke:{at:0,way:0},beat:4.5,weight:1,rest:0,moves:{gazeX:[{at:0,to:.8},{at:9,to:0,hz:3}],turn:[{at:0,to:.7},{at:10,to:0,hz:2.4}],nod:[{at:0,to:.25},{at:4.5,to:0,hz:be}],sway:[{at:0,to:.4,hz:3},{at:10,to:0,hz:1.8}]}},"lean-in":{evokes:"Interest, closeness, this matters.",why:"Mehrabian's work on immediacy lists a forward lean as a cue of liking and interest (not read). Larson: the body commits before the word.",when:"The word that matters in a warm or earnest line.",lag:{head:0,eyes:1,body:2},stroke:{at:0,way:1},beat:6,weight:.8,rest:2,moves:{wide:[{at:0,to:.25,hz:4},{at:15,to:0,hz:1.6}],lean:[{at:0,to:1,hz:4},{at:16,to:0,hz:1.5}],sag:[{at:0,to:-.3,hz:4},{at:16,to:0,hz:1.5}],nod:[{at:0,to:.35,hz:4},{at:16,to:0,hz:1.6}],lift:[{at:0,to:-.2,hz:4},{at:16,to:0,hz:1.6}]}}},it=()=>({value:0,speed:0});function Sn(){let e={};for(let o of ke)e[o]={value:0,speed:0,to:0,hz:v.settle,damping:1,due:[]};let t={};for(let o of Ee)t[o]=0;return{since:0,springs:e,way:{},side:-1,waits:t,trail:{x:0,y:0,vx:0,vy:0},swell:{value:0,speed:0},ripple:null,blink:null,voice:{level:0,amount:0,clock:0,quiet:_.breath,side:-1,quick:it(),head:it(),phrase:it(),tilt:it()}}}function Mn(e,t=Math.random,o=Ee){let n=o.filter(r=>e.waits[r]===0),a=t()*n.reduce((r,l)=>r+Ye[l].weight,0);for(let r of n)if(a-=Ye[r].weight,a<0)return r;return n[n.length-1]}function ut({pleasure:e,arousal:t}){let o=l=>Math.min(1,Math.max(-1,l)),n=Math.max(0,o(t)),a=Math.max(0,-o(t)),r=a*Math.max(0,-o(e));return{size:1+v.sizeHigh*n+v.sizeSad*r,speed:(1+v.fasterHigh*n)/(1+v.slowerLow*a)}}var An=(e,t=1)=>ut(e).speed*Math.min(4,Math.max(.25,t));function kn(e,t,o=1){let n=Ye[e];return n.stroke?n.stroke.at/An(t,o)/v.fps:0}function Nr(e,t,o=1){return Ye[e].lag.head/v.fps+kn(e,t,o)}function qt(e,t,o,n=Math.random,a=1,r=0,l={}){let s=Math.max(0,l.size??1);if(!(a>0)||!(s>0))return!1;let i=Ye[t],h=x=>n?1+x*(2*n()-1):1,f=ut(o).size*s*h(v.sizeSpread),m=h(v.lengthSpread)/An(o,l.speed),b=r==="preparation"?(i.stroke?.at??0)*m/v.fps:r,p=1;Object.keys(i.moves).some(x=>gn.has(x))&&(p=e.side=l.side??-e.side);let c=1;i.turns&&(c=-(e.way[t]??-1),e.way[t]=c),e.since=0;let d=(x,y)=>x/v.fps+Math.max(0,y*m/v.fps-b),w=i.beat===null?null:d(i.lag.head,i.beat);e.ripple=w===null||!i.stroke?null:{from:d(i.lag.head,i.stroke.at),at:w,up:-i.stroke.way*c,across:i.stroke.way===0?p:0,speed:1/m},e.blink=w!==null&&i.blink&&n&&n()<i.blink?w+v.blinkAfter*m/v.fps:null;for(let x of ke){let y=e.springs[x];if(x==="squint"){let k=i.stroke,B=k?Math.abs(i.moves.nod?.find(U=>U.at===k.at)?.to??0):0;if(!k||w===null||k.way===0||i.moves.wide||B===0){y.due=[{time:0,to:0,hz:v.settle,damping:1}];continue}y.due=[{time:Math.max(0,d(i.lag.head,k.at)-v.squintAhead),to:-k.way*c*B*v.squint*f*Math.sqrt(a),hz:v.squintHz/m,damping:v.squintDamping},{time:d(i.lag.head,(i.beat??0)+v.squintHold),to:0,hz:v.squintBack/m,damping:1}];continue}if(x==="push"){let k=w;y.due=k===null?[{time:0,to:0,hz:v.pushBack,damping:1}]:[{time:k,to:f,hz:v.pushHz,damping:1},{time:k+v.pushFrames*m/v.fps,to:0,hz:v.pushBack,damping:1}];continue}let S=i.moves[x];if(!S){y.due=[{time:0,to:0,hz:v.settle,damping:1}];continue}let g=Lr[x],E=g?i.lag[g]:0,L=g==="eyes"?Math.sqrt(a):a,T=ue[x]*(x==="pause"?1:f*(gn.has(x)?p:c)*L),ee=S.filter((k,B)=>B===S.length-1||S[B+1].at*m/v.fps>b);y.due=ee.map(k=>({time:d(E,k.at),to:k.to*T,hz:Math.min(v.fastest,(k.hz??v.hz)/m),damping:k.damping??1}))}for(let x of Ee)e.waits[x]=Math.max(0,e.waits[x]-1);return e.waits[t]=i.rest,!0}function En(e,t,o,n,a,r={},l=Math.random){if(!a||!(a>0))return void qt(e,o,n,l,1,"preparation",r);let s=Nr(o,n,r.speed);if(a>=s)return void t.push({name:o,options:r,wait:a-s});qt(e,o,n,l,1,Math.min(kn(o,n,r.speed),s-a),r)}function Tn(e,t,o,n,a=Math.random){for(let r=0;r<t.length;r++){let l=t[r];l.wait-=n,!(l.wait>0)&&(t.splice(r--,1),qt(e,l.name,o,a,1,-l.wait,l.options))}}function Fn(e){let t=e.ripple;return t?{wait:t.at-e.since,begun:e.since>=t.from,up:t.up,across:t.across,speed:t.speed}:null}function zn(e){e.ripple=null}function Rn(e){return e.blink===null||e.since<e.blink?!1:(e.blink=null,!0)}function Pn(e,t,o){e.voice.level=t===null?null:Math.min(1,Math.max(0,t)),e.voice.amount=Math.max(0,o)}function Br(e){let{syllables:t,phrases:o,breaths:n}=_.babble,a=e%(o.reduce((s,i)=>s+i,0)+n.reduce((s,i)=>s+i,0)),r=0;for(;a>=o[r]+n[r];)a-=o[r]+n[r++];if(a>=o[r])return 0;let l=.5-.5*Math.cos(2*Math.PI*t*a);return(.75+.25*Math.sin(1.7*e))*(.4+.6*l)}function lt(e,t,o,n,a){let r=2*Math.PI*o;e.speed=(e.speed+r*r*(t-e.value)*a)/(1+2*n*r*a),e.value+=e.speed*a}function Ln(e){let{head:t,phrase:o,tilt:n}=e.voice;return{nod:_.nod*t.value,lift:_.rise*o.value-_.drop*t.value,roll:_.roll*n.value}}function ht(e){e.ripple=null,e.blink=null,e.voice.level=0;for(let t of ke){let o=e.springs[t];!o.due.length&&o.to===0||(o.due=[],o.to=0,o.hz=v.settle,o.damping=1)}}function Nn(e){ht(e);for(let o of ke)e.springs[o].value=e.springs[o].speed=0;e.trail.x=e.trail.y=e.trail.vx=e.trail.vy=0,e.swell.value=e.swell.speed=0;let t=e.voice;for(let o of[t.quick,t.head,t.phrase,t.tilt])o.value=o.speed=0;t.quiet=_.breath}function xn(e){let t=e.springs,o=Ln(e);return{down:N.nod*(t.nod.value+o.nod)/ue.nod-N.lift*(t.lift.value+o.lift)/ue.lift+N.sag*t.sag.value/ue.sag,across:N.roll*(t.roll.value+o.roll)/ue.roll+N.turn*t.turn.value/ue.turn+N.sway*t.sway.value/ue.sway}}function Yt(e,t){if(t<=0)return;let o=Math.ceil(t/v.step),n=t/o;for(let h=0;h<o;h++){e.since+=n;for(let x of ke){let y=e.springs[x];for(;y.due.length&&y.due[0].time<=e.since;){let g=y.due.shift();y.to=g.to,y.hz=g.hz,y.damping=g.damping}let S=2*Math.PI*y.hz;y.speed=(y.speed+S*S*(y.to-y.value)*n)/(1+2*y.damping*S*n),y.value+=y.speed*n}let u=e.voice;u.clock+=n;let f=u.level===null?Br(u.clock):u.level;f>0?(u.quiet>=_.breath&&(u.side=-u.side),u.quiet=0):u.quiet+=n;let m=u.quiet<_.breath?u.amount:0;lt(u.quick,f*u.amount,_.hz,1,n),lt(u.head,f*u.amount,_.headHz,_.headDamping,n),lt(u.phrase,m,_.phraseHz,1,n),lt(u.tilt,m*u.side,_.phraseHz,1,n);let{down:b,across:p}=xn(e),c=e.trail,d=2*Math.PI*N.hz;c.vx=(c.vx+d*d*(p-c.x)*n)/(1+2*N.damping*d*n),c.vy=(c.vy+d*d*(b-c.y)*n)/(1+2*N.damping*d*n),c.x+=c.vx*n,c.y+=c.vy*n;let w=e.swell;w.speed=(w.speed+d*d*(Math.sqrt(b*b+p*p)-w.value)*n)/(1+2*N.damping*d*n),w.value+=w.speed*n}for(let h of ke){let u=e.springs[h],f=v.rest*ue[h];!u.due.length&&u.to===0&&Math.abs(u.value)<f&&Math.abs(u.speed)<10*f&&(u.value=u.speed=0)}let a=e.voice;if(a.level===0&&a.quiet>=_.breath)for(let h of[a.quick,a.head,a.phrase,a.tilt])Math.abs(h.value)<v.rest&&Math.abs(h.speed)<10*v.rest&&(h.value=h.speed=0);let{down:r,across:l}=xn(e),s=e.trail;r===0&&l===0&&Math.max(Math.abs(s.x),Math.abs(s.y))<N.rest&&Math.max(Math.abs(s.vx),Math.abs(s.vy))<10*N.rest&&(s.x=s.y=s.vx=s.vy=0);let i=e.swell;r===0&&l===0&&Math.abs(i.value)<N.rest&&Math.abs(i.speed)<10*N.rest&&(i.value=i.speed=0)}var Bn=()=>({flowX:0,flowY:0,swirl:0,fur:1,slideX:0,slideY:0});function Hn(e,t){let{x:o,y:n}=e.trail,a=Math.hypot(o,n),r=(h,u)=>a>0?he(h*a,u)/a:h,l=r(N.colour,N.colourMost),s=r(N.front,N.frontMost);t.flowX=l*o,t.flowY=-l*n,t.swirl=N.swirl*t.flowY;let i=N.fur*e.swell.value;return t.fur=(1+he(i,i<0?N.furLeast:N.furMost))*(1+_.fur*Math.max(0,e.voice.quick.value)),t.slideX=s*o,t.slideY=-s*n,t}var Gt=e=>Math.min(1,Math.max(0,e.springs.pause.value)),On=e=>v.flowPush*Math.max(0,e.springs.push.value)+_.push*Math.max(0,e.voice.quick.value);function _n(e,t){let o=Math.max(1,Math.abs(t));return he(t+he(e.springs.turn.value,v.turnMost),[o,o+.2])}var Cn=e=>e.springs.sway.value;function he(e,[t,o]){let n=Math.abs(e);return n<=t?e:Math.sign(e)*(t+(o-t)*Math.tanh((n-t)/(o-t)))}function In(e,t,o){qe(e,o);let n=t.springs,a=he(n.wide.value,v.wideMost),r=he(n.squint.value,v.squintMost),l=Ln(t);return o.nod+=n.nod.value+l.nod,o.lift+=n.lift.value+l.lift,o.roll+=n.roll.value+l.roll,o.gazeX+=he(n.gazeX.value,v.gazeMost),o.gazeY+=he(n.gazeY.value,v.gazeMost),o.eyeSize*=(1+v.wideSize*a)*(1+v.squintSize*r),o.eyeTall*=(1+v.wideTall*a)*(1+v.squintTall*r),o.lidTop+=v.wideLids*a,o.lidBottom+=v.wideLids*a,o.sag+=n.sag.value-_.shoulders*t.voice.phrase.value,o.lean+=n.lean.value+_.lean*t.voice.phrase.value,o}var Ut=["idle","listening","thinking","speaking","working"],Wn=["eyeTilt","gazeX","gazeY","nod","roll","lean","lift","sag","swirl"],Dn=["eyeWide","eyeTall","eyeSize","glow","shoulders"],qn=["fur","furPace","furRag","furFine","furLength"],Hr={idle:null,listening:{hue:40,flow:.4,add:{eyeTilt:-15,nod:.07,lean:.07,lift:.01,sag:-.008},times:{eyeWide:1.08,eyeTall:1.14,eyeSize:1.2,shoulders:.98},waves:{fur:1.35,furPace:.3}},thinking:{hue:-40,flow:1.5,add:{eyeTilt:-11,gazeX:.9,gazeY:1.3,nod:-.1,roll:.1,swirl:.5},times:{eyeSize:.96,shoulders:.98},waves:{fur:.8,furPace:1.6,furLength:.6}},speaking:{hue:-20,flow:2.5,add:{nod:.02,lean:.03,lift:.006},times:{eyeTall:1.05,eyeSize:1.1,glow:1.4},waves:{fur:1.05,furPace:1.1}},working:null};function Or(e){let t=Hr[e],o={hue:t?.hue??0,flowPace:t?.flow??1};for(let n of Wn)o[n]=t?.add[n]??0;for(let n of Dn)o[n]=t?.times[n]??1;for(let n of qn)o[n]=t?.waves[n]??1;return o}var ct=Object.fromEntries(Ut.map(e=>[e,Or(e)]));function Yn(e,t,o){qe(e,o);let n=typeof t=="string"?ct[t]:t;o.hue+=n.hue*o.hueTake,o.flowPace*=n.flowPace;for(let a of Wn)o[a]+=n[a];for(let a of Dn)o[a]*=n[a];for(let a of qn)o[a]*=n[a];return o}var _r=.35,$t=.5,Cr=["turn","tint","feelings"],Ir=/^#([0-9a-f]{3}|[0-9a-f]{6})$/i,z=e=>typeof e=="string"?`"${e}"`:String(e);function Te(e,t,o=n=>new Error(`visi: ${n}`)){if(typeof e!="string"||!Ir.test(e))throw o(`${t} is ${z(e)}. It must be a hex colour such as "#3b6cff"`);let n=e.length===4?[...e.slice(1)].map(r=>r+r).join(""):e.slice(1),a=r=>parseInt(n.slice(r,r+2),16)/255;return[a(0),a(2),a(4)]}var Gn=(e,t,o)=>[e[0]+(t[0]-e[0])*o,e[1]+(t[1]-e[1])*o,e[2]+(t[2]-e[2])*o];function dt(e,t){let o=Math.min(1,Math.max(0,t))*(e.length-1),n=Math.floor(o);return Gn(e[n],e[Math.min(e.length-1,n+1)],o-n)}function Un(e){if(e===void 0)return le;if(e===null||typeof e!="object"||Array.isArray(e))throw new Error("visi: colours must be an object with any of turn, tint and feelings");for(let i of Object.keys(e))if(!Cr.includes(i))throw new Error(`visi: colours has no part named "${i}". Its parts are turn, tint and feelings`);let{turn:t,tint:o,feelings:n}=e;if(t!==void 0&&!(typeof t=="number"&&Number.isFinite(t)))throw new Error(`visi: colours.turn is ${z(t)}. It must be a number of degrees`);let a=o===void 0?null:Te(o,"colours.tint");if(n!==void 0&&(n===null||typeof n!="object"||Array.isArray(n)))throw new Error("visi: colours.feelings must be an object of feelings, each with a list of hex colours");let r={};for(let[i,h]of Object.entries(n??{})){if(!Y.includes(i))throw new Error(`visi: colours.feelings has no feeling named "${i}". The feelings are ${Y.join(", ")}`);if(!Array.isArray(h))throw new Error(`visi: colours.feelings.${i} is ${z(h)}. It must be a list of two or more hex colours`);if(h.length<2)throw new Error(`visi: colours.feelings.${i} has ${h.length===1?"1 colour":"no colours"}. It needs two or more`);r[i]=h.map((u,f)=>Te(u,`colours.feelings.${i}[${f}]`))}let l=i=>{let h=[];for(let u=0;u<i.length;u+=3){let f=[i[u],i[u+1],i[u+2]];t!==void 0&&(f=It(f,t)),a&&(f=Gn(f,a,_r)),h.push(...f)}return h},s={};for(let i of Y){let h=r[i],u=le[i];if(!h&&t===void 0&&!a){s[i]=u;continue}let f=h?pe.flatMap((b,p)=>dt(h,$t*p/(pe.length-1))):u.ramp,m=h?j(dt(h,$t),dt(h,(1+$t)/2),dt(h,1)):u.body;s[i]={...u,ramp:l(f),body:l(m)}}return s}var Ge={calm:{pleasure:.7,arousal:-1,dominance:.4},warm:{pleasure:.5,arousal:0,dominance:.25},curious:{pleasure:1,arousal:1,dominance:-1},unsure:{pleasure:-.25,arousal:.25,dominance:-.5},delighted:{pleasure:1,arousal:1,dominance:1},startled:{pleasure:-1,arousal:1,dominance:-1},angry:{pleasure:-1,arousal:1,dominance:1},deflated:{pleasure:-1,arousal:-1,dominance:-1},docile:{pleasure:1,arousal:-1,dominance:-1},disdainful:{pleasure:-1,arousal:-1,dominance:1},neutral:{pleasure:0,arousal:0,dominance:0}},Wr=4,Dr=1e-4,$n=(e,t)=>Math.hypot(e.pleasure-t.pleasure,e.arousal-t.arousal,e.dominance-t.dominance),jt=e=>Math.min(1,Math.max(-1,e)),qr=e=>({pleasure:jt(e.pleasure),arousal:jt(e.arousal),dominance:jt(e.dominance)});function Yr(e){let t={},o=Y.find(a=>$n(e,Ge[a])<Dr),n=0;for(let a of Y)t[a]=o?a===o?1:0:1/Math.pow($n(e,Ge[a]),Wr),n+=t[a];for(let a of Y)t[a]/=n;return t}var Gr=["sproutAt","sproutSpread","sproutTall","sproutFat","sproutBud","sproutBeat","sproutDroop","sproutCount","sproutUp","sproutJolt"];function Xt(e,t){if(!t)return e;let o={...e};for(let n of Y)t[n]&&(o[n]={...e[n],...t[n]});return o}function ft(e,t,o=le){let n=Yr(e),a=o[Y[0]];for(let s of Object.keys(a)){let i=a[s];if(typeof i=="number"){let h=0;for(let u of Y)h+=n[u]*o[u][s];t[s]=h}else{let h=t[s];for(let u=0;u<i.length;u++){let f=0;for(let m of Y)f+=n[m]*o[m][s][u];h[u]=f}}}let r=0,l=null;for(let s of Y){let i=n[s]*o[s].sprout;i>r&&(r=i,l=o[s])}if(l)for(let s of Gr)t[s]=l[s];return t}function Ue(e){if(typeof e!="string")return qr(e);let t=Ge[e];if(!t)throw new Error(`visi: no feeling named "${e}"`);return{...t}}function jn(e,t,o,n,a){let r=a*a,l=r*a;return((1-3*a+3*r-l)*e+(4-6*r+3*l)*t+(1+3*a+3*r-3*l)*o+l*n)/6}function Xn(e){let t=e.length,o=[2*e[0][0]-e[1][0],e[1][1]],n=[2*e[t-1][0]-e[t-2][0],2*e[t-1][1]-e[t-2][1]],a=[o,...e,n],r=(u,f)=>jn(a[u][0],a[u+1][0],a[u+2][0],a[u+3][0],f),l=(u,f)=>jn(a[u][1],a[u+1][1],a[u+2][1],a[u+3][1],f),s=[];for(let u=0;u<t-1;u++)s.push(r(u,0));let i=s[0],h=r(t-2,1);return u=>{if(u<=i)return l(0,0);if(u>=h)return l(t-2,1);let f=0;for(;f<t-2&&u>s[f+1];)f++;let m=0,b=1;for(let p=0;p<32;p++){let c=(m+b)/2;r(f,c)<u?m=c:b=c}return l(f,(m+b)/2)}}function Vn(e){let t=[];for(let o=0;o<512;o++){let n=-1+2*o/511,a=n<e.mid,r=Math.min(1,a?(e.mid-n)/(e.mid+1):(n-e.mid)/(1-e.mid)),l=a?e.low:e.high;t.push(e.wide*Math.pow(Math.max(0,1-Math.pow(r,l)),1/l))}return t}var Kn=.35;function Jn(e,t){let o=2/e;return 2/(t<.5?Kn+(o-Kn)*2*t:o+(1-o)*(2*t-1))}var Ur=1.1;function Qn(e){return{name:e.name,half:e.half,widths:Vn(e),full:Vn({...e,low:e.low+Ur}),wide:e.wide,depth:e.depth,drift:0,pivot:e.pivot*e.half,widens:e.widens,eyes:{x:e.eyes.fx*e.wide,y:e.eyes.fy*e.half,halfWide:e.eyes.w/2,halfTall:e.eyes.h/2,tilt:e.eyes.tilt,pill:e.eyes.pill,swing:e.eyes.swing}}}var Zn={fy:.05,w:.03,h:.052,tilt:0,pill:1,swing:0},$r={fx:.58,fy:-.15,w:.022,h:.022,tilt:0,pill:1,swing:0},jr={fx:.49,fy:.15,w:.052,h:.036,tilt:0,pill:1,swing:.5},Xr={fx:.42,fy:-.05,w:.058,h:.062,tilt:0,pill:1,swing:0},Vr={fx:.5,fy:.15,w:.052,h:.1,tilt:0,pill:1,swing:0},Kr={fx:.45,fy:-.15,w:.08,h:.08,tilt:0,pill:1,swing:0},Jr={fx:.6,fy:0,w:.052,h:.06,tilt:0,pill:1,swing:0},ce=1.1,Fe={small:{name:"Small",half:.105,wide:.115,mid:-.1,low:2.1,high:2,depth:ce,pivot:-.24,eyes:$r},capsule:{name:"Capsule",half:.19,wide:.105,mid:0,low:3.2,high:3.2,depth:ce,pivot:-.42,eyes:Vr},big:{name:"Big",half:.17,wide:.16,mid:-.15,low:2.3,high:2.1,depth:ce,pivot:-.41,eyes:Xr},block:{name:"Block",half:.12,wide:.125,mid:.6,low:2.6,high:2.95,depth:ce,pivot:-.3,eyes:jr},pebble:{name:"Pebble",half:.115,wide:.16,mid:-.1,low:1.9,high:1.8,depth:ce,pivot:-.26,eyes:{...Zn,fx:.41}},drop:{name:"Drop",half:.17,wide:.12,mid:-.35,low:2.2,high:1.55,depth:ce,pivot:-.42,eyes:{...Zn,fx:.4}},dome:{name:"Dome",half:.13,wide:.135,mid:-.7,low:5,high:2,depth:ce,pivot:-.35,eyes:Kr},loaf:{name:"Loaf",half:.095,wide:.19,mid:0,low:3.2,high:3.2,depth:ce,pivot:-.16,widens:!0,eyes:Jr}},ze=Object.keys(Fe),Q=Object.fromEntries(ze.map(e=>[e,Qn(Fe[e])])),Re={size:1,spacing:1,colour:"#ffffff"},Vt={size:[.6,1.6],spacing:[.6,1.5]},$e={width:[.7,1.4],height:[.7,1.4],roundness:[0,1]},Zr=.24,ea=e=>Math.min($e.height[1],Zr/Fe[e].half),Qr=.4,ta=(e,t)=>Math.max($e.height[0],Qr*Fe[e].wide*t/Fe[e].half),Kt=e=>typeof e=="string"?e:e.from;function oa(e){if(typeof e=="string")return Q[e];let{width:t,height:o,roundness:n}=e,a=Fe[e.from];if(t===1&&o===1&&n===.5)return Q[e.from];let r=Math.sqrt(t*o);return Qn({...a,widens:!0,half:a.half*o,wide:a.wide*t,low:Jn(a.low,n),high:Jn(a.high,n),eyes:{...a.eyes,w:a.eyes.w*r,h:a.eyes.h*r}})}var na=.7;function Jt(e,t){let o=e[511],n=Math.max(...e);return e.map(a=>a+(t-o)*(1-Math.min(1,Math.max(0,(a-o)/(n-o)))))}function ye(e,t,o={}){let n=Xn(t),a=[];for(let s=0;s<512;s++)a.push(n(na*(1-s/511)));let r=o.neck??t[0][1],l=Jt(a,r).map(s=>r+(s-r)*(o.shoulders??1));return{name:e,widths:l,top:0,base:-na,neck:r,widest:Math.max(...l)}}var we={mountain:ye("Mountain",[[0,.058],[.025,.066],[.07,.24],[.14,.335],[.3,.385],[.7,.4]],{shoulders:.9}),column:ye("Column",[[0,.06],[.03,.13],[.08,.165],[.2,.175],[.7,.18]],{neck:.045}),square:ye("Square",[[0,.05],[.03,.05],[.05,.085],[.085,.29],[.125,.338],[.3,.35],[.7,.35]],{neck:.047}),longneck:ye("Long neck",[[0,.03],[.1,.032],[.16,.06],[.26,.16],[.45,.22],[.7,.25]]),slight:ye("Slight",[[0,.04],[.04,.1],[.12,.15],[.6,.19]]),shrug:ye("Shrug",[[0,.055],[.02,.062],[.05,.2],[.09,.238],[.16,.25],[.7,.26]]),taper:ye("Taper",[[0,.035],[.05,.045],[.1,.11],[.2,.14],[.45,.17],[.7,.2]])},aa=Object.keys(we);function Zt(e,t,o,n){if(e===null||typeof e!="object"||Array.isArray(e))throw n(`${t} is ${z(e)}. It must be an object with any of ${o.join(", ")}`);for(let a of Object.keys(e))if(!o.includes(a))throw n(`${t} has no part named "${a}". Its parts are ${o.join(", ")}`);return e}function de(e,t,[o,n],a,r){if(e===void 0)return a;if(!(typeof e=="number"&&Number.isFinite(e)))throw r(`${t} is ${z(e)}. It must be a number`);return Math.min(n,Math.max(o,e))}var ra=["width","height","roundness"];function pt(e,t,o,n){let{width:a,height:r,roundness:l}=Zt(t,o,ra,n),s=de(a,`${o}.width`,$e.width,1,n);return{width:s,height:de(r??1,`${o}.height`,[ta(e,s),ea(e)],1,n),roundness:de(l,`${o}.roundness`,$e.roundness,.5,n)}}function Qt(e,t){let{from:o,...n}=Zt(e,"head",["from",...ra],t);if(!ze.includes(o))throw t(`head.from is ${z(o)}. It must be one of ${ze.join(", ")}`);return{from:o,...pt(o,n,"head",t)}}function eo(e,t){let{size:o,spacing:n,colour:a}=Zt(e,"eyes",["size","spacing","colour"],t);return a!==void 0&&Te(a,"eyes.colour",t),{size:de(o,"eyes.size",Vt.size,1,t),spacing:de(n,"eyes.spacing",Vt.spacing,1,t),colour:a??Re.colour}}var es=.03,mt=.15,sa=38,ts=63,os=.8,ns=.004,G={deep:[.96,1.04],deepFrom:-.64,deepTo:.43,driftFrom:-.75,driftTo:.64},oo=(e,t,o)=>{let n=Math.min(1,Math.max(0,(o-e)/(t-e)));return n*n*(3-2*n)},P=(e,t,o)=>e+(t-e)*o;function ha(e){let t=1/0;for(let o=0;o<512;o++){let n=-e.half+2*e.half*o/511,a=n/e.half,r=e.depth*P(G.deep[0],G.deep[1],oo(G.deepFrom,G.deepTo,a)),l=e.drift*e.wide*P(1,-1,oo(G.driftFrom,G.driftTo,a));for(let s=0;s<32;s++){let i=2*Math.PI*s/32;t=Math.min(t,Math.hypot(e.widths[o]*Math.cos(i),n-e.pivot,l+e.widths[o]*r*Math.sin(i)))}}return t*os-ns}function bt(e,t){return we[t].neck<=ha(Q[e])}var fi=ze.flatMap(e=>aa.filter(t=>bt(e,t)).map(t=>({head:e,body:t}))),oe={keeper:{head:"small",body:"mountain",sink:.045},visitor:{head:"capsule",body:"slight",sink:.03},sprout:{head:"big",body:"slight",sink:.035},sentinel:{head:"block",body:"square",sink:.01},lantern:{head:"pebble",body:"column",sink:.03},flame:{head:"drop",body:"taper",sink:.03},warden:{head:"dome",body:"square",sink:.03}},as=Object.keys(oe);function rs(e){return as.find(t=>oe[t].head===e.head&&oe[t].body===e.body)??null}var no=.775,yt=.19,ss=.88,to=180,ca=(e,t)=>{let o=Math.min(1,Math.max(0,t))*(e.length-1),n=Math.min(e.length-2,Math.floor(o));return P(e[n],e[n+1],o-n)};function is(e,t,o){let n=no*o,a=t-yt*t,r=new Float32Array(to+1);for(let l=0;l<=to;l++){let s=Math.PI*l/to,i=Math.sin(s)*n,h=Math.cos(s)*a,u=0,f=4;for(let m=0;m<24;m++){let b=.5*(u+f);Math.abs(h*b)<=t&&i*b<=ca(e,(h*b+t)/(2*t))?u=b:f=b}r[l]=Math.min(1,ss*u)}return r}function ao(e,t){return ca(e.pulls,Math.abs(t-2*Math.PI*Math.round(t/(2*Math.PI)))/Math.PI)}var ls=.68,ia=55,us=.85,hs=.75,cs=.08,la=1.4;function ua(e,t,o){let n=.01*e.half,a=r=>e.depth*Math.sqrt(Math.max(0,je(e,r)**2-t*t));return Math.atan((a(o-n)-a(o+n))/(2*n))*180/Math.PI}function da(e,t,o){let n=.01*e.half,a=l=>Math.abs(o)+l<us*e.half&&ua(e,t,o+l)<ia&&ua(e,t,o-l)>-ia,r=0;for(;a(r+n);)r+=n;return r}function ds(e,t){let o=ls*je(e,t.y),n=Math.min(1,hs*da(e,Math.min(t.x,o),t.y)/t.halfTall),a=1/0;for(let i of[-1,0,1])a=Math.min(a,je(e,t.y+i*n*t.halfTall));let r=(1-cs)*a,l=Math.min(n,r/((1+la)*t.halfWide)),s=t.halfWide*l;return{...t,x:Math.min(r-s,o,Math.max(la*s,t.x)),halfWide:s,halfTall:t.halfTall*l}}var fs=[.35,.8],ps=e=>oo(...fs,.299*e[0]+.587*e[1]+.114*e[2]),ms=e=>mt+1.24*e.half+.71*Math.sqrt(e.wide*e.half)+.067,bs=.56;function ro(e){let t=oa(e.head),o=we[e.body],n=rs({head:Kt(e.head),body:e.body}),a=Math.min(o.neck,ha(t)),{size:r,spacing:l,colour:s}=e.eyes??Re,i=Te(s,"eyes.colour"),h={...t.eyes,x:t.eyes.x*l,halfWide:t.eyes.halfWide*r,halfTall:t.eyes.halfTall*r},u=Math.min(-t.half+(n?oe[n].sink:es),t.pivot),f=Float32Array.from(t.widths),m={head:f,half:t.half,depth:t.depth},b=ds(m,h),p=t===Q[Kt(e.head)],c={wide:t.wide,half:t.half,pivot:t.pivot,depth:t.depth,drift:t.drift,eyes:b,eyeColour:i,shine:ps(i),top:u,base:u+o.base-o.top,neck:a,widest:o.widest,head:f,full:Float32Array.from(t.full),body:Float32Array.from(a<o.neck?Jt(o.widths,a):o.widths),turn:sa,lift:mt-Math.max(0,ms(t)-bs),widens:t.widens?1:0,eyeMost:p&&r===1&&l===1?2:da(m,b.x,b.y),pulls:is(f,t.half,t.wide)},d=Math.asin(Math.min(1,c.eyes.x/je(c,c.eyes.y)))*180/Math.PI;return c.turn=Math.min(sa,ts-d),c}function fa(e,t,o){let n=(r,l)=>r.map((s,i)=>P(s,l[i],o)),a={};for(let r of Object.keys(e.eyes))a[r]=P(e.eyes[r],t.eyes[r],o);return{wide:P(e.wide,t.wide,o),half:P(e.half,t.half,o),pivot:P(e.pivot,t.pivot,o),depth:P(e.depth,t.depth,o),drift:P(e.drift,t.drift,o),eyes:a,eyeColour:[P(e.eyeColour[0],t.eyeColour[0],o),P(e.eyeColour[1],t.eyeColour[1],o),P(e.eyeColour[2],t.eyeColour[2],o)],shine:P(e.shine,t.shine,o),top:P(e.top,t.top,o),base:P(e.base,t.base,o),neck:P(e.neck,t.neck,o),widest:P(e.widest,t.widest,o),head:n(e.head,t.head),full:n(e.full,t.full),body:n(e.body,t.body),turn:P(e.turn,t.turn,o),lift:P(e.lift,t.lift,o),widens:P(e.widens,t.widens,o),eyeMost:P(e.eyeMost,t.eyeMost,o),pulls:n(e.pulls,t.pulls)}}function je(e,t){let o=Math.min(1,Math.max(0,(t+e.half)/(2*e.half)))*511,n=Math.min(510,Math.floor(o));return P(e.head[n],e.head[n+1],o-n)}function pa(e,t){for(let o=511;o>0;o--){if(e.head[o-1]>=t){let n=e.head[o-1]-e.head[o],a=n>1e-6?(e.head[o-1]-t)/n:0;return-e.half+2*e.half*(o-1+Math.min(1,Math.max(0,a)))/511}if(e.head[o-1]<e.head[o])return-e.half+2*e.half*o/511}return-e.half}function ma(e,t){let{x:o,y:n,halfWide:a,halfTall:r}=e.eyes,l=1/0;for(let h of[n-r,n,n+r])l=Math.min(l,je(e,h));let s=(l-.008-o-t)/a,i=(o-.004)/a;return Math.max(.3,Math.min(s,i))}function ba(e,t){return Math.max(.3,(e.eyeMost-t)/e.eyes.halfTall)}function so(e,t=new Uint8Array(512*3*4)){let o=1e-6,n=1e-6;for(let r=0;r<512;r++)o=Math.max(o,e.head[r]*e.head[r],e.full[r]*e.full[r]),n=Math.max(n,e.body[r]);return[{values:e.head,range:o,power:2},{values:e.full,range:o,power:2},{values:e.body,range:n,power:1}].forEach(({values:r,range:l,power:s},i)=>{for(let h=0;h<512;h++){let u=Math.round(Math.min(Math.max(r[h]**s/l,0),1)*65535),f=(i*512+h)*4;t[f]=u>>8,t[f+1]=u&255,t[f+3]=255}}),{width:512,height:3,bytes:t,headRange:o,bodyRange:n}}var ys=3,ws=2,gs=["size","speed","side","lead"],wa=new WeakMap,ga=e=>wa.get(e),Pe=e=>Math.min(1,Math.max(0,e));function io(e,t){if(e.figure!==void 0&&!(e.figure in oe))throw new Error(`visi: no figure named "${e.figure}"`);let o=e.figure===void 0?void 0:oe[e.figure],n=e.head??o?.head,a=n??t?.head,r=e.body??o?.body??t?.body;if(a===void 0||r===void 0)throw new Error("visi: createVisi needs a figure, or a head and a body");if(!(r in we))throw new Error(`visi: no body named "${r}"`);let l=h=>new Error(`visi: ${h}`),s=e.eyes===void 0?t?.eyes??{...Re}:eo(e.eyes,l);if(typeof a=="object"){let{from:h,...u}=Qt(a,l);return{head:h,headShape:u,body:r,eyes:s}}if(!(a in Q))throw new Error(`visi: no head named "${a}"`);let i=e.headShape===void 0&&n===void 0?t?.headShape:e.headShape;if(i!=null)return{head:a,headShape:pt(a,i,"headShape",l),body:r,eyes:s};if(!bt(a,r))throw new Error(`visi: ${xa(a,r)}`);return{head:a,headShape:null,body:r,eyes:s}}var xa=(e,t)=>`the ${e} head cannot sit on the ${t} body: its neck is too wide to end inside that head`,Xe=(e,t)=>typeof t=="string"&&Object.prototype.hasOwnProperty.call(e,t),xs=["feeling","hold","activity","spikiness","expressiveness","figure","head","headShape","body","eyes","restingMood","form"];function ya(e,t){if(e===null||typeof e!="object"||Array.isArray(e))throw new Error(`visi: ${t} must be an object`);let o=w=>new Error(`visi: in ${t}, ${w}`),n=e;for(let w of Object.keys(n))if(!xs.includes(w))throw o(`there is no part named "${w}"`);let a=(w,x)=>{if(typeof x=="string"){if(!Xe(Ge,x))throw o(`no feeling named "${x}"`);return}let y=x;if(!(y!==null&&typeof y=="object"&&[y.pleasure,y.arousal,y.dominance].every(g=>typeof g=="number"&&Number.isFinite(g))))throw o(`${w} must be a feeling's name or a point in pleasure, arousal and dominance`);if(y.until!==void 0&&y.until!==null&&!(typeof y.until=="number"&&Number.isFinite(y.until)))throw o(`${w}.until is ${z(y.until)}. It must be a time in milliseconds or null`)};n.feeling!==void 0&&n.feeling!==null&&a("feeling",n.feeling),n.restingMood!==void 0&&a("restingMood",n.restingMood);let{hold:r,activity:l,spikiness:s,expressiveness:i,form:h,figure:u,head:f,headShape:m,body:b,eyes:p}=n;if(r!==void 0){if(!(typeof r=="number"&&Number.isFinite(r)&&r>=0))throw o(`hold is ${z(r)}. It must be a number of seconds, 0 or more`);if(n.feeling===void 0||n.feeling===null)throw o("hold needs a feeling to hold")}if(l!==void 0&&!Ut.includes(l))throw o(`no activity named ${z(l)}`);if(s!==void 0&&!(typeof s=="number"&&Number.isFinite(s)))throw o(`spikiness is ${z(s)}. It must be a number`);if(de(i,"expressiveness",[0,1],1,o),h!==void 0&&h!=="figure"&&h!=="ball")throw o(`no form named ${z(h)}`);if(u!==void 0&&!Xe(oe,u))throw o(`no figure named ${z(u)}`);if(f!==null&&typeof f=="object")Qt(f,o);else if(f!==void 0&&!Xe(Q,f))throw o(`no head named ${z(f)}`);if(b!==void 0&&!Xe(we,b))throw o(`no body named ${z(b)}`);p!==void 0&&eo(p,o);let c=u===void 0?void 0:oe[u],d={head:f??c?.head,body:b??c?.body};if(m!=null){if(typeof d.head=="object")throw o("headShape needs head to be a name. An object for head has its own shape");pt(d.head??"small",m,"headShape",o)}else if(typeof d.head=="string"&&d.body!==void 0&&!bt(d.head,d.body))throw o(xa(d.head,d.body))}function vs(e){return Ue(e??"neutral")}function va(e){let t=io(e??{}),o=e.ballWhileWorking??!0,n=Un(e.colours),a={};if(e.presets!==void 0){if(e.presets===null||typeof e.presets!="object"||Array.isArray(e.presets))throw new Error("visi: presets must be an object of presets by name");for(let[c,d]of Object.entries(e.presets))ya(d,`preset "${c}"`),a[c]={...d}}let r={...t,restingMood:vs(e?.restingMood),feeling:null,activity:"idle",form:"figure",spikiness:Pe(e.spikiness??Qo),expressiveness:de(e.expressiveness,"expressiveness",[0,1],1,c=>new Error(`visi: ${c}`))},l=new Set,s=null,i={voice:null,over:D.over,settleAt:null,turn:0,asked:new Set},h=(c,d=D.over,w=!1)=>{c.activity!==void 0&&c.activity!==r.activity&&(i.voice=null,i.turn++),(c.feeling!==void 0||c.restingMood!==void 0&&r.feeling===null)&&(i.over=d,i.settleAt=w&&c.feeling?Date.now()+d*1e3:null),r={...r,...c};for(let x of l)x()},u=null,f=c=>(u&&clearTimeout(u),u=null,o?c==="working"?(r.form!=="ball"&&(u=setTimeout(()=>{u=null,h({form:"ball"})},dn*1e3)),{activity:c}):{activity:c,form:r.activity==="working"?"figure":r.form}:{activity:c}),m=c=>{c!==r.activity&&h(f(c))},b=(c,d)=>(s&&clearTimeout(s),s=null,c===null?{feeling:null}:(d!==null&&(s=setTimeout(()=>{s=null,h({feeling:null})},Math.max(0,d-Date.now()))),{feeling:{...Ue(c),until:d}})),p={get state(){return r},subscribe(c){return l.add(c),()=>{l.delete(c)}},feel(c,d){let{hold:w,over:x,settleMotion:y}=d??{};if(x!==void 0&&!(typeof x=="number"&&Number.isFinite(x)))throw new Error(`visi: in feel(), over is ${z(x)}. It must be a number of seconds`);if(y!==void 0&&typeof y!="boolean")throw new Error("visi: in feel(), settleMotion must be true or false");let S=x===void 0?D.over:Math.min(D.most,Math.max(D.least,x));h(b(c,w===void 0?null:Date.now()+w*1e3),S,y)},setRestingMood(c){h({restingMood:Ue(c)})},idle:()=>m("idle"),listen:()=>m("listening"),think:()=>m("thinking"),speak:()=>m("speaking"),work:()=>m("working"),accent(c,d){if(c!==void 0&&!Ee.includes(c))throw new Error(`visi: no accent named ${z(c)}. The accents are ${Ee.join(", ")}`);let w=T=>new Error(`visi: in accent(), ${T}`);if(d!==void 0&&(d===null||typeof d!="object"||Array.isArray(d)))throw w("the settings must be an object with any of size, speed, side and lead");let x=d??{};for(let T of Object.keys(x))if(!gs.includes(T))throw w(`there is no setting named "${T}". The settings are size, speed, side and lead`);let{size:y,speed:S,side:g,lead:E}=x;if(y!==void 0&&!(typeof y=="number"&&Number.isFinite(y)&&y>=0))throw w(`size is ${z(y)}. It must be a number, 0 or more`);if(S!==void 0&&!(typeof S=="number"&&Number.isFinite(S)&&S>0))throw w(`speed is ${z(S)}. It must be a number above 0`);if(g!==void 0&&g!=="left"&&g!=="right")throw w(`side is ${z(g)}. It must be "left" or "right"`);if(E!==void 0&&!(typeof E=="number"&&Number.isFinite(E)&&E>=0))throw w(`lead is ${z(E)}. It must be a number of seconds, 0 or more`);if(r.form!=="figure"||!vn(r.activity,c))return;let L={which:c??"any",options:{}};y!==void 0&&(L.options.size=Math.min(ys,y)),S!==void 0&&(L.options.speed=S),g!==void 0&&(L.options.side=g==="left"?-1:1),E!==void 0&&(L.lead=Math.min(ws,E));for(let T of i.asked)T(L)},voice(c){if(c!==null&&!(typeof c=="number"&&Number.isFinite(c)))throw new Error(`visi: voice() was given ${z(c)}. It takes a number from 0 to 1, or null`);i.voice=c===null?null:Pe(c)},form(c){u&&clearTimeout(u),u=null,h({form:c})},character(c){h(io(c,r))},setSpikiness(c){h({spikiness:Pe(c)})},setExpressiveness(c){if(!(typeof c=="number"&&Number.isFinite(c)))throw new Error(`visi: setExpressiveness() was given ${z(c)}. It takes a number from 0 to 1`);h({expressiveness:Pe(c)})},load(c){let d;if(typeof c=="string"){if(!Xe(a,c))throw new Error(`visi: no preset named "${c}"`);d=a[c]}else ya(c,"load()"),d=c;let w=io(d,r);if(d.restingMood!==void 0&&(w.restingMood=Ue(d.restingMood)),d.spikiness!==void 0&&(w.spikiness=Pe(d.spikiness)),d.expressiveness!==void 0&&(w.expressiveness=Pe(d.expressiveness)),d.feeling!==void 0){let x=d.feeling!==null&&typeof d.feeling=="object"&&"until"in d.feeling?d.feeling.until??null:null,y=d.hold!==void 0?Date.now()+d.hold*1e3:x;Object.assign(w,b(y!==null&&y<=Date.now()&&d.hold===void 0?null:d.feeling,y))}d.form!==void 0?(u&&clearTimeout(u),u=null,w.form=d.form,d.activity!==void 0&&(w.activity=d.activity)):d.activity!==void 0&&d.activity!==r.activity&&Object.assign(w,f(d.activity)),h(w)}};return wa.set(p,{followPointer:e.followPointer??!0,feelings:n,live:i}),p}var Ss=1/120,wt=-1.25,Ms=-1.05,lo=.02,Sa=8,As=.1,ge=(e,t=0)=>{let o=.35*Math.sin(e*1.7),n=Math.sqrt(1-o*o),a={x:Math.cos(e)*n,y:Math.sin(e)*n,z:o},r=Math.abs(t),l=a.x*(1-r)+.18*Math.sin(e)*r,s=a.y*(1-r)+Math.sign(t)*r,i=a.z*(1-r)+.1*r,h=Math.hypot(l,s,i)||1;return{x:l/h,y:s/h,z:i/h}};function Aa(){return{amount:0,speed:0,spin:0,spinSpeed:0,spun:!1,turned:0,wobble:0,wobbleSpeed:0,waves:[{...ge(.4),front:wt},{...ge(.4),front:99}],heading:.4,lead:wt}}function ks(e,t,o,n,a,r){let l=2*Math.PI*n,s=t+(l*l*(o-e)-2*a*l*t)*r;return[e+s*r,s]}var Es=(e,t,o)=>{let n=Math.min(Math.max((o-e)/(t-e),0),1);return n*n*(3-2*n)},uo=(e,t)=>e*(.11+1.2*t);function Ma(e,t,o,n){let a=uo(o,n)+lo;return e.front<=-1-a||e.front>=1+1.1*t+a}function ka(e,t,o,n){return Ma(e.waves[1],t,o,n)?1:Ma(e.waves[0],t,o,n)?0:-1}function Ea(e,t,o,n,a,r,l=1,s=A.spikeGap){for(let u of e.waves)u.front+=r*t*(u.fast??1);e.lead+=r*t;let i=Math.max(A.waveGap,.55*o+.02)+(1-a)*1.8,h=()=>(e.heading+=2.4,e.lead=wt,e.amount>=1&&(e.wobbleSpeed-=A.waveKnock),{...ge(e.heading,n),front:wt});if(e.waves[0].fast===void 0&&e.waves[1].fast===void 0)e.waves[0].front>=i&&(e.waves=[h(),e.waves[0]]);else if(e.lead>=i){let u=ka(e,o,l,s);u>=0&&(e.waves=[h(),e.waves[1-u]])}}function Ta(e,t,o,n,a,r){let l=ka(e,o,n,a);if(l>=0){if(t.wait>0)return!1;let h=t.across!==0?ge(t.across>0?0:Math.PI):ge(e.heading,t.up);return e.waves=[{...h,front:Math.min(Ms,-1-uo(n,a)-lo),fast:t.fast},e.waves[1-l]],!0}if(!t.begun)return!1;let s=e.waves[0].front>=e.waves[1].front?e.waves[0]:e.waves[1],i=1+1.1*o+uo(n,a)+lo-s.front;return i>Sa*(t.wait+As)||(s.front+=Math.min(t.wait>0?i*Math.min(1,r/t.wait):i,Sa*r),s.fast=s.fast??1),!1}function Fa(e,t,o,n,a,r,l,s,i,h,u,f=.5,m=1,b=A.spikeGap){let p=t?1:0;if(o!==null)e.amount=o,e.spin=o,e.wobble=0;else if(n)e.amount=p,e.spin=0,e.wobble=0,e.spun=t;else{!t&&e.spun&&(e.spun=!1,e.spin=Math.min(1,Math.max(0,f)),e.spinSpeed=0);let c=Math.max(1,Math.ceil(u/Ss));for(let d=0;d<c;d++){let w=Math.max(-A.pace,Math.min(A.pace,(p-e.amount)*A.landing));e.speed+=(w-e.speed)*Math.min(1,u/c*A.ease),e.amount+=e.speed*(u/c);let x=Math.max(-A.spinPace,Math.min(A.spinPace,((e.spun?0:p)-e.spin)*A.spinLanding));e.spinSpeed+=(x-e.spinSpeed)*Math.min(1,u/c*A.ease),e.spin+=e.spinSpeed*(u/c),!t&&e.spin<0&&(e.spin=0,e.spinSpeed=0),[e.wobble,e.wobbleSpeed]=ks(e.wobble,e.wobbleSpeed,A.wobblePush*e.speed-A.stirPush*Math.min(r,4),A.wobbleHz,A.wobbleDamping,u/c)}Math.abs(e.amount-p)<.0015&&Math.abs(e.speed)<.01&&(e.amount=p,e.speed=0),t&&!e.spun&&e.spin>.9985&&(e.spun=!0,e.spin=0,e.spinSpeed=0)}e.amount=Math.min(Math.max(e.amount,0),1),e.turned=e.spin*Es(.45,.9,e.amount),n?(e.waves=[{...ge(.4),front:.15},{...ge(.4),front:99}],e.lead=.15):Ea(e,l*(1+.6*a),s,i,h,u,m,b)}function za(e,t,o,n,a){let r=a*t.flowPace*o*(1+On(n));e.x+=r*t.flowX,e.y+=r*t.flowY,e.swirl+=r*(.4+t.swirl)}function Ra(e,t,o){return o.x=e.x+t.flowX,o.y=e.y+t.flowY,o.swirl=e.swirl+t.swirl,o}function co(e,t){return e.front+t.slideX*e.x+t.slideY*e.y}var ho={pace:4,slowest:.2,late:.12};function Pa(e,t,o){return{length:e.furLength*t/.6,rag:e.furRag,gap:A.spikeGap*o*e.furFine}}function La(e,t,o,n,a){let r=Fn(e);if(!r)return;let l=ho.pace*Math.sqrt(r.speed)/Math.max(o.furPace,ho.slowest);(Ta(t,{...r,fast:l},n.length,n.rag,n.gap,a)||r.wait<-ho.late)&&zn(e)}function fo(e,t,o){let n=Math.max(0,Math.min(1,(o-e)/(t-e)));return n*n*(3-2*n)}function Na(e,t,{amount:o,radius:n,feel:a,grow:r}){let l=Math.max(t.wide,t.half),s=fo(.48,.9,o),i=l/.73,h=i+(n/.66-i)*s,u=a.sproutTall*Math.sqrt(t.wide*t.half)/rt,f=t.half*a.headTall+2*u+(.2+.12*a.sproutUp)*l,m=fo(.2,.8,a.sprout)*r*(1-fo(0,.3,o)),b=Math.max(0,f-i)*m;return{unit:Math.min(e.width,e.height)/(2*(h+.6*b)),lift:-.4*b}}var Le=pe.length,Ne=me.length,Ba=`
uniform vec3 uRamp[${Le}];
uniform float uSlide;    // how far the head's bands are pushed by the flow, as a share of the ramp
uniform vec3 uFlowed;    // how far the colours have travelled across, up, and round
uniform vec3 uFlow;      // which way they travel, as a direction, and how hard they swirl
uniform vec4 uPatch[${Ne}];      // x, y, radius, unused
uniform vec3 uPatchColor[${Ne}];

// A point along the head's ramp, 0 at the crown and 1 at the chin.
vec3 rampAt(float along) {
  float t = clamp(along, 0.0, 1.0) * float(${Le-1});
  vec3 color = uRamp[0];
  for (int i = 1; i < ${Le}; i++) {
    color = mix(color, uRamp[i], clamp(t - float(i) + 1.0, 0.0, 1.0));
  }
  return color;
}

// Where on the ramp a point of the head sits. local.y runs from -1 at the chin
// to 1 at the crown. rim is 0 facing the viewer and 1 at the outline.
float rampPlace(vec3 local, float rim) {
  // The outline reads a little further up the ramp, so the bands curve with the head.
  // The colours never sit still. They are twisted round the middle of the head
  // by the feeling's swirl, and ripples of colour travel the way it flows.
  float twist = uFlow.z * 0.9 * sin(uFlowed.z * 1.7 - 2.4 * length(local.xy));
  float c = cos(twist), s = sin(twist);
  vec2 at = vec2(c * local.x - s * local.y, s * local.x + c * local.y);
  float slide = uSlide * (uFlow.x * sin(3.2 * at.x - 3.0 * uFlowed.x + 1.3 * at.y)
    + uFlow.y * sin(3.2 * at.y - 3.0 * uFlowed.y + 1.1 * at.x)
    + 0.35 * sin(uFlowed.z * 1.3 + 2.0 * at.x));
  return (1.0 - at.y) * 0.5 - 0.1 * rim * rim + slide;
}

vec3 headColour(vec3 local, float rim) {
  vec3 color = rampAt(rampPlace(local, rim));
  // The chin's colour runs up the jaw line.
  float jaw = 0.8 * rim * rim * rim * smoothstep(0.1, -0.8, local.y);
  return mix(color, uRamp[${Le-1}], jaw);
}

// p is in figure units, with the head's centre at the origin.
vec3 bodyColour(vec2 p) {
  vec3 sum = vec3(0.0);
  float total = 0.0;
  for (int i = 0; i < ${Ne}; i++) {
    vec2 d = p - uPatch[i].xy;
    float w = exp(-dot(d, d) / (uPatch[i].z * uPatch[i].z));
    sum += uPatchColor[i] * w;
    total += w;
  }
  return sum / max(total, 1e-5);
}
`;var Ha=e=>e.toFixed(5),Oa=72,_a=`
uniform float uBall;     // 0 the figure, 1 the ball
uniform float uSpin;     // how far the forming ball has turned, in radians
uniform float uBallR;    // the ball's radius, in units
uniform float uWobble;   // the ball's jiggle. Above 0 it stands taller, below 0 it sits wider
uniform vec4 uWaveA;     // the way a wave runs across the ball, and where its front is along that way
uniform vec4 uWaveB;     // the wave before it, still leaving
uniform float uRag;      // how ragged a wave's front is. 1 is the plain ball's
uniform vec3 uSpike;     // angle between spikes in radians, the tallest spike in units, the wave's length in radii

const vec2 BALL_AT = vec2(${Ha(A.centre.x)}, ${Ha(A.centre.y)});
const float SPIKE_FILL = 0.92;   // how much of its place in the lattice a spike's foot fills

float hash2(vec2 p) {
  vec3 q = fract(vec3(p.xyx) * 0.1031);
  q += dot(q, q.yzx + 33.33);
  return fract((q.x + q.y) * q.z);
}

// Set once a pixel in main(): how far the head has become the ball, the ball's
// turn, how far the spikes have come out, and where the eyes are on the ball.
float gShape;
mat3 gSpin;
float gGrow;
vec2 gEyeLeft;
vec2 gEyeRight;
float gEyeClear;

// A turn about an axis leaning a little off upright, so the ball's colours wobble as it spins.
mat3 spinMatrix(float angle) {
  const vec3 a = vec3(0.2873, 0.9578, 0.0);
  float c = cos(angle), s = sin(angle), k = 1.0 - c;
  return mat3(
    c + a.x * a.x * k, a.y * a.x * k + a.z * s, a.z * a.x * k - a.y * s,
    a.x * a.y * k - a.z * s, c + a.y * a.y * k, a.z * a.y * k + a.x * s,
    a.x * a.z * k + a.y * s, a.y * a.z * k - a.x * s, c + a.z * a.z * k);
}

float smax(float a, float b, float k) {
  float h = clamp(0.5 + 0.5 * (a - b) / k, 0.0, 1.0);
  return mix(b, a, h) + k * h * (1.0 - h);
}

float smin(float a, float b, float k) {
  return -smax(-a, -b, k);
}

// How unsettled the ball is. Most while it is half formed, none at either end.
float doughy() {
  return 4.0 * uBall * (1.0 - uBall);
}

// Multiplying a point by this brings the jiggling ball back to a round one.
// Taller means narrower, so it keeps its volume.
vec3 ballStretch() {
  float tall = exp(0.3 * uWobble);
  return vec3(sqrt(tall), 1.0 / tall, sqrt(tall));
}

// The most the surface swells in or out.
float swellMost() {
  return uBallR * (0.035 + 0.13 * doughy());
}

// How far the liquid's surface swells beyond the radius, in a direction. Slow
// rolling lobes. Large while the ball forms, and never quite gone.
float ballSwell(vec3 dir) {
  float roll = sin(dot(dir, vec3(2.1, 1.3, -1.7)) + 1.5 * uClock + 6.0 * uBall)
    + 0.7 * sin(dot(dir, vec3(-1.6, 2.4, 1.1)) * 1.6 - 2.2 * uClock + 2.0);
  return swellMost() * roll / 1.7;
}

// The ball without its spikes, about its own middle.
float ballDistance(vec3 q) {
  vec3 stretch = ballStretch();
  vec3 s = q * stretch;
  float r = length(s);
  return (r - uBallR - ballSwell(s / max(r, 1e-4))) / max(stretch.x, stretch.y);
}

// The middle of the spike nearest a direction, and a number of its own from 0
// to 1. The spikes sit in rows round the ball, each row shifted half a step
// from the one below.
vec4 spikeNear(vec3 dir) {
  float gap = uSpike.x;
  float row = floor(asin(clamp(dir.y, -1.0, 1.0)) / gap + 0.5);
  float lat = clamp(row * gap, -1.5708, 1.5708);
  float count = max(floor(6.2832 * cos(lat) / gap + 0.5), 1.0);
  float pace = 6.2832 / count;
  float shift = mod(row, 2.0) * 0.5 * pace;
  float col = floor((atan(dir.z, dir.x) - shift) / pace + 0.5);
  float lon = col * pace + shift;
  return vec4(cos(lat) * cos(lon), sin(lat), cos(lat) * sin(lon), hash2(vec2(row + 61.0, mod(col, count) + 17.0)));
}

// How far one wave has lifted a spike, 0 to 1. The front is not a straight
// line: it bends, and each spike answers a little early or late. Behind the
// front the spikes stay up for the wave's length, then drop.
float waveLift(vec3 middle, float own, vec4 wave) {
  float bend = 0.07 * sin(dot(middle, vec3(3.1, -2.3, 1.7)) * 2.0 + 1.3 * wave.w)
    + 0.04 * sin(dot(middle, vec3(-2.2, 4.1, 3.3)) * 2.6);
  float behind = wave.w - dot(middle, wave.xyz) + uRag * (bend + (own - 0.5) * 2.4 * uSpike.x);
  float len = uSpike.z * mix(0.7, 1.1, fract(own * 7.31));
  float up = smoothstep(0.0, 1.5 * uSpike.x + 0.02, behind);
  float down = 1.0 - smoothstep(0.5 * len, len, behind);
  // Tallest just behind the front.
  return up * down * (0.75 + 0.25 * exp(-behind / (0.3 * len + 0.02)));
}

// How far the waves have lifted a spike on the figure, 0 to 1, with the same floor as the ball's.
float furLift(vec3 middle, float own) {
  return 0.06 + 0.94 * max(waveLift(middle, own, uWaveA), waveLift(middle, own, uWaveB));
}

// How tall a spike stands, as a share of the tallest.
float spikeLift(vec4 near) {
  float lift = max(waveLift(near.xyz, near.w, uWaveA), waveLift(near.xyz, near.w, uWaveB));
  // Never quite flat, so the whole ball keeps its grain.
  lift = 0.06 + 0.94 * lift;
  // None over the eyes.
  if (near.z > 0.0) {
    vec2 at = near.xy * uBallR;
    lift *= smoothstep(1.0, 1.7, min(length(at - gEyeLeft), length(at - gEyeRight)) / gEyeClear);
  }
  return lift;
}

// How far a point is from the nearest spike or from the ball under it. Below 0
// it is inside. across: sideways from the spike's axis. above: height over the
// ball's surface. tall: the spike's height. A spike is a cone, so it ends in a point.
float spikeGap(float across, float above, float tall) {
  if (tall <= 1e-5) return above;
  float wide = 0.5 * SPIKE_FILL * uSpike.x * uBallR;
  float side = (across / wide + above / tall - 1.0) * wide * tall / sqrt(wide * wide + tall * tall);
  return min(above, side);
}

// One look at the ball along a ray, at one distance. Returns how far that
// point is from the surface, spikes included.
float ballGapAt(vec3 s, out vec4 near, out float tall, out float above) {
  float r = length(s);
  vec3 dir = s / max(r, 1e-4);
  above = r - uBallR - ballSwell(dir);
  tall = 0.0;
  near = vec4(0.0);
  float most = uSpike.y * gGrow;
  if (most <= 0.0 || above >= most) return above;
  near = spikeNear(dir);
  float across = length(dir - near.xyz) * uBallR;
  if (across >= 0.5 * SPIKE_FILL * uSpike.x * uBallR) return above;
  tall = most * spikeLift(near);
  return spikeGap(across, above, tall);
}

// Finds where a ray meets the ball, spikes and all. The spikes are too fine
// and too steep to be found by stepping on a distance, so the ray is walked
// through the layer they stand in, three looks to a spike, and the crossing is
// then narrowed down. o and d are the ray in the ball's own frame.
// Returns x: how solid the pixel is, 0 to 1. y: how high up a spike the point
// is, as a share of the tallest. z: how far the spike it struck has risen, 0
// to 1. foot is the point on the ball's surface under it.
vec3 ballWalk(vec3 o, vec3 d, float edge, out vec3 foot) {
  foot = vec3(0.0);
  vec3 stretch = ballStretch();
  vec3 so = o * stretch;
  vec3 sd = d * stretch;
  float aa = dot(sd, sd), bb = dot(so, sd), cc = dot(so, so);
  float most = uSpike.y * gGrow;
  float outer = uBallR + swellMost() + most + edge;
  float found = bb * bb - aa * (cc - outer * outer);
  if (found <= 0.0) return vec3(0.0);
  float from = (-bb - sqrt(found)) / aa;
  float to = (-bb + sqrt(found)) / aa;
  // Once inside this, the ray is under the surface whatever the swell.
  float inner = uBallR - swellMost() - 0.002;
  float under = bb * bb - aa * (cc - inner * inner);
  if (under > 0.0) to = (-bb - sqrt(under)) / aa;

  // How far the ray passes from the middle sets how fast it crosses spikes.
  float miss = sqrt(max(cc - bb * bb / aa, 0.0));
  float pace = min(uSpike.x / 3.0 * uBallR * uBallR / (max(miss, 1e-4) * sqrt(aa)), (to - from) / 5.0);
  pace = max(pace, (to - from) / ${Oa}.0);

  vec4 near;
  float tall;
  float above;
  float t = from;
  float before = from;
  float nearest = 1.0;
  float nearestAt = from;
  bool hit = false;
  float risen = 0.0;
  for (int i = 0; i <= ${Oa}; i++) {
    t = min(from + pace * float(i), to);
    float gap = ballGapAt(so + sd * t, near, tall, above);
    if (gap < 0.0) { hit = true; break; }
    if (gap < nearest) { nearest = gap; nearestAt = t; }
    before = t;
    if (t >= to) break;
  }
  if (hit) {
    // Narrowed down against the spike that was struck.
    vec4 struck = near;
    float struckTall = tall;
    float outside = before;
    risen = struckTall / max(most, 1e-5);
    for (int i = 0; i < 6; i++) {
      float mid = 0.5 * (outside + t);
      vec3 s = so + sd * mid;
      float r = length(s);
      vec3 dir = s / max(r, 1e-4);
      float over = r - uBallR - ballSwell(dir);
      float gap = spikeGap(length(dir - struck.xyz) * uBallR, over, struckTall);
      if (gap < 0.0) t = mid; else outside = mid;
    }
  } else {
    // A ray that skims the ball between two looks is measured where it passes closest.
    float middle = -bb / aa;
    if (middle > from && middle < to) {
      float gap = ballGapAt(so + sd * middle, near, tall, above);
      if (gap < nearest) { nearest = gap; nearestAt = middle; }
    }
    t = nearestAt;
  }
  vec3 s = so + sd * t;
  float r = length(s);
  vec3 dir = s / max(r, 1e-4);
  float ground = uBallR + ballSwell(dir);
  foot = dir * ground / stretch;
  float high = clamp((r - ground) / max(uSpike.y, 1e-4), 0.0, 1.0);
  return vec3(hit ? 1.0 : 1.0 - smoothstep(0.0, edge, nearest), high, risen);
}
`;var ne=13,Be={place:{hz:1.25,damping:.42},aim:{hz:3.4,damping:.35},length:{hz:3.8,damping:.32}},Ts=9,Fs=.13,zs=3,Rs=.01,Ps=.2,Ls=.8;function Ia(){return{blobs:Array.from({length:ne},()=>({place:0,placeSpeed:0,aim:0,aimSpeed:0,length:0,lengthSpeed:0,root:0,tip:0}))}}var Wa=e=>e-Math.floor(e),po=(e,t)=>Wa(Math.sin(e*127.1+t*311.7)*43758.5453),Da=(e,t,o)=>{let n=Math.min(1,Math.max(0,(o-e)/(t-e)));return n*n*(3-2*n)},gt=(e,t,o)=>e+(t-e)*o,Ca=e=>e-2*Math.PI*Math.round(e/(2*Math.PI));function qa(e,t,o){let n=e.pivot+(e.half-e.pivot)*o,a=e.pivot-(e.half+e.pivot)*o,r=yt*e.half;return{top:n,x:no*e.wide*t,y:.5*(n-a)-r,middle:.5*(n+a),inset:r}}var Ya=e=>Math.sqrt(e.wide*e.half)/rt;function xt(e,t,o){let n=ao(e,o);return{x:Math.sin(o)*t.x*n,y:t.middle+Math.cos(o)*t.y*n}}function Ns(e,t,o){let n=Math.sign(o),a=Math.asin(Math.max(-.99,Math.min(.99,o/t.x)));if(ao(e,a)>=1)return a;let r=0,l=Math.PI/2;for(let s=0;s<20;s++){let i=.5*(r+l);xt(e,t,i).x<Math.abs(o)?r=i:l=i}return n*.5*(r+l)}function Bs(e,t,o,n,a,r){let l=Math.max(1,Math.round(e.sproutCount)),s=qa(o,n,a),i=Ya(o),h=o.wide*n,f=2*Math.min(e.sproutSpread*h,.97*xt(o,s,Math.PI/2).x*l/Math.max(l-1,1))/l,m=t*e.sproutBeat,b=[];for(let p=0;p<l;p++){let c=p-.5*(l-1),d=c*f,w=Ns(o,s,d),x=xt(o,s,w).y,y=o.pivot+(pa(o,Math.abs(d)/n)-o.pivot)*a,S=.5+.5*Math.sin(m*.6-Math.abs(c)*.9),g=.5*S*S*S+.3*Math.sin(m*1.3+c*2.4)+.2*Math.sin(m*2.9+c*5.1),E=e.sproutTall*i*(1+g),L=y+Math.min(Math.max(s.top+E-y,0),zs*E)*r,T=Math.max(L-x,0),ee=Math.min(e.sproutFat*i,.48*f)*Math.min(T/Math.max(L-y,.004),4);b.push({place:w,aim:-w+.1*Math.sin(m*.5+c*1.7),length:T,root:ee,tip:0})}return b}function Hs(e,t,o,n){let a=Math.max(1,Math.min(ne,Math.round(e.sproutCount))),r=t*e.sproutBeat,l=Ya(o),s=Math.pow(n,.75),i=[];for(let h=0;h<a;h++){let u=h-.5*(a-1),f=r*.33+u*.37+.6*Math.sin(r*.11+u),m=gt(po(Math.floor(f),u+9),po(Math.floor(f)+1,u+9),Da(0,.18,Wa(f))),b=gt(Math.sin(r+u*2.1),2*m-1,e.sproutJolt),p=gt(.12*Math.sin(r*.5+u*1.9),.5*(po(Math.floor(f+.4),u+31)-.5),e.sproutJolt),c=e.sproutAt+u*e.sproutSpread,d=e.sproutAt+u*e.sproutSpread*1.25+p,w=Math.atan2(Math.sin(d)+.9*e.sproutDroop,Math.cos(d)-.7*e.sproutDroop),x=e.sproutTall*l*n*(.85+.25*Math.sin(u*4.1+1))*(1+gt(.1,.55,e.sproutJolt)*b)+yt*o.half;i.push({place:Ca(c),aim:Ca(w-c),length:x,root:e.sproutFat*l*s,tip:e.sproutBud*l*s})}return i}function Os(e,t,o,n,a,r){let l=(e.sproutUp>=.5?Bs(e,t,o,n,a,r):Hs(e,t,o,r)).sort((h,u)=>h.place-u.place),s=[],i=l.filter(h=>Math.abs(h.place)>Math.PI-.05);for(let h of i)s.push({...h,place:-Math.PI});for(let h of l)i.includes(h)||s.push(h);for(let h of i)s.push({...h,place:Math.PI});return Array.from({length:ne},(h,u)=>s[Math.min(s.length-1,Math.floor((u+.5)/ne*s.length))])}function mo(e,t,o,n,a,r){let l=2*Math.PI*n,s=t+(l*l*(o-e)-2*a*l*t)*r;return[e+s*r,s]}function Ga(e,t,o,n,a,r,l,s,i){let h=Da(Ps,Ls,t.sprout)*Math.min(1,Math.max(0,l)),u=h>Rs,f=u?Os(t,o,n,a,r,h):null,m=s?1:Math.max(1,Math.ceil(i*120)),b=i/m;e.blobs.forEach((p,c)=>{let d=f?f[c]:{place:p.place,aim:p.aim,length:0,root:p.root,tip:p.tip};if((s||p.length<.004&&p.lengthSpeed<=0&&u)&&(p.place=d.place,p.aim=d.aim,p.root=d.root,p.tip=d.tip,p.placeSpeed=p.aimSpeed=0,s)){p.length=d.length,p.lengthSpeed=0;return}let w=1+.22*Math.sin(c*2.4+1);for(let y=0;y<m;y++)[p.place,p.placeSpeed]=mo(p.place,p.placeSpeed,d.place,Be.place.hz*w,Be.place.damping,b),[p.aim,p.aimSpeed]=mo(p.aim,p.aimSpeed,d.aim,Be.aim.hz*w,Be.aim.damping,b),[p.length,p.lengthSpeed]=mo(p.length,p.lengthSpeed,d.length,Be.length.hz*w,Be.length.damping,b),p.length<0&&(p.length=0,p.lengthSpeed=0);let x=Math.exp(-i*Ts);p.root=d.root+(p.root-d.root)*x,p.tip=d.tip+(p.tip-d.tip)*x})}function Ua(e,t,o,n,a,r,l,s){let i=qa(t,n,a),h=Math.cos(o[0]),u=-Math.sin(o[0]),f=Math.cos(o[1]),m=-Math.sin(o[1]),b=Math.cos(o[2]),p=Math.sin(o[2]),c=b*h,d=-b*u*m-p*f,w=p*h,x=-p*u*m+b*f,y=(E,L,T)=>{l[T]=E*c+(L-t.pivot)*w,l[T+1]=E*d+(L-t.pivot)*x+t.pivot},S=0,g=0;return e.blobs.forEach((E,L)=>{let T=E.length*r,{x:ee,y:k}=xt(t,i,E.place),B=E.place+E.aim-Math.max(-1.1,Math.min(1.1,Fs*E.placeSpeed));y(ee,k,L*4),y(ee+Math.sin(B)*T,k+Math.cos(B)*T,L*4+2);let U=Math.min(1,Math.abs(E.placeSpeed)/4),xe=Math.min(1,T/i.inset);s[L*2]=E.root*xe,s[L*2+1]=(E.tip+.012*U*Math.min(1,Math.max(0,T-i.inset)/.03))*xe,S=Math.max(S,U),g=Math.max(g,T)}),g>.002?S:-1}var He=e=>e.toFixed(5),$a=`
attribute vec2 aPos;
void main() { gl_Position = vec4(aPos, 0.0, 1.0); }
`,ja=`
precision highp float;
const int BLOBS = ${ne};

uniform vec2 uRes;
uniform sampler2D uOutline;  // row 0: the head's half-widths squared, chin to crown. Row 1: the same head with its fullest jaw. Row 2: body half-widths, base to top
uniform vec2 uRange;     // what a stored 1 stands for: in the head's rows, in the body's row
uniform vec4 uHead;      // the head: widest half-width, half height, height of the point it turns about, depth as a share of width
uniform float uDrift;    // how far the head's slices drift back from jaw to crown, in units
uniform vec4 uEye;       // the right eye: its centre on the head, its half-width and half height. The left eye mirrors it
uniform float uPill;     // 0 oval eyes, 1 pills with round ends
uniform vec4 uBody;      // the body: heights of the top and base of its widths, half-width of the neck, widest half-width
uniform vec2 uBallEye;   // the eyes on the ball: how much smaller they are, and their height before that shrinking
uniform vec2 uShow;      // how strongly the fine spikes pale what they stand on: on the figure, on the ball
uniform float uUnit;     // pixels in one figure unit
uniform float uLift;     // head centre above the window centre, in units
uniform float uWidens;   // above 0 on a head that swells by widening its slices
uniform float uRaise;    // how much sooner the bust fades out, in units. A figure that sits lower fades sooner by as much
uniform float uFace;     // 0 for the bust, 1 for the face alone
uniform vec3 uTurn;      // yaw, pitch, roll in radians
uniform vec2 uOpen;      // left and right eye, 0 dash to 1 open
uniform float uEyeSize;  // eye size as a share of the head's own
uniform vec4 uEyeForm;   // width and height as shares of the head's own eye, radians the outer corner is raised by, how much larger the right eye is
uniform vec4 uLids;      // upper lid: height and its rise towards the outer corner. Lower lid: depth and rise
uniform float uSag;      // how far the shoulders drop, in units
uniform float uFur;      // how tall the fine spikes on the head and body stand, in units
uniform vec4 uBlob[BLOBS];    // what grows out of the head: each one's root and tip, in units from the head's place on screen
uniform vec2 uBlobFat[BLOBS]; // each one's half-width at its root and at its tip
uniform vec2 uBlobs;          // 1 while any of them is out, and how softly neighbours run together, in units
uniform float uGlow;
uniform vec3 uEyeColour; // the eyes' colour, and the colour of the light round them
uniform float uSoft;
uniform float uBreath;   // -1 to 1
uniform vec2 uGaze;      // how far the eyes have slid across the face, in units
uniform float uSway;     // sideways shift of the shoulders, in units
uniform float uZoom;     // 1 at rest, larger when it leans in
uniform vec2 uWide;      // how much wider than at rest: head, shoulders
uniform float uTall;     // how much taller than at rest the head is
uniform float uChin;     // 0 the head's own jaw, 1 its fullest
uniform vec2 uReach;     // how far the head pushes out towards what it looks at, in units

// Set once a pixel in main(): how full the jaw is. It is uChin at rest and fullest as the head becomes the ball.
float gChin;

uniform float uClock;    // seconds

${Ba}
${_a}

mat3 turnMatrix(vec3 turn) {
  float cy = cos(turn.x), sy = -sin(turn.x);
  float cp = cos(turn.y), sp = -sin(turn.y);
  float cr = cos(turn.z), sr = sin(turn.z);
  mat3 yaw = mat3(cy, 0.0, -sy, 0.0, 1.0, 0.0, sy, 0.0, cy);
  mat3 pitch = mat3(1.0, 0.0, 0.0, 0.0, cp, -sp, 0.0, sp, cp);
  mat3 roll = mat3(cr, sr, 0.0, -sr, cr, 0.0, 0.0, 0.0, 1.0);
  return roll * yaw * pitch;
}

// A 16-bit value read from two channels of one row, as a share of that row's
// range. Reading between samples still gives the right value, because the
// decoding is a plain weighted sum. v picks the row.
float tableAt(float along, float v) {
  float u = mix(0.5, ${511}.5, clamp(along, 0.0, 1.0)) / ${512}.0;
  vec4 texel = texture2D(uOutline, vec2(u, v));
  return (texel.r * 65280.0 + texel.g * 255.0) / 65535.0;
}

// The head's rows hold widths squared. Near the crown and the chin the width
// goes as a square root, so its square runs straight between samples and the
// ends come out round instead of pointed. Rows 0 and 1 are the head's own jaw
// and its fullest. A feeling fills the jaw out by reading between the two
// rows, which blends them.
float headWidth(float y) {
  return sqrt(tableAt((y + uHead.y) / (2.0 * uHead.y), (0.5 + gChin) / 3.0) * uRange.x);
}

// The shoulders widen from the neck out, so the neck keeps its own width.
// Above the top of its widths the body carries on at the width of its neck.
float bodyWidth(float y) {
  float own = tableAt((y - uBody.y) / (uBody.x - uBody.y), 5.0 / 6.0) * uRange.y;
  return uBody.z + (own - uBody.z) * uWide.y;
}

// How deep each level slice is for its width, and where its middle sits front
// to back. The slices are a little deeper towards the crown.
vec2 depthAt(float y) {
  float share = y / uHead.y;
  return vec2(
    uHead.w * mix(${He(G.deep[0])}, ${He(G.deep[1])}, smoothstep(${He(G.deepFrom)}, ${He(G.deepTo)}, share)),
    uDrift * mix(1.0, -1.0, smoothstep(${He(G.driftFrom)}, ${He(G.driftTo)}, share)));
}

// How fast the width squared changes with height. The width itself turns
// straight down at the crown and the chin, where its slope has no limit. Its
// square stays smooth there, so the distance and the facing are built on it.
float headSquareSlope(float y) {
  float reach = 0.032 * uHead.y;
  float low = max(y - reach, -uHead.y);
  float high = min(y + reach, uHead.y);
  float a = headWidth(low);
  float b = headWidth(high);
  return (b * b - a * a) / (high - low);
}

// A taller head is the resting head stretched up and down from the point it
// turns about, so it stays seated on the neck. This maps a point on the
// stretched head back to the resting one.
vec3 unstretch(vec3 p) {
  return vec3(p.x, uHead.z + (p.y - uHead.z) / uTall, p.z);
}

// The head seen from the front is exactly its outline. Each level slice is an
// oval of the outline's width.
float headDistance(vec3 p) {
  p = unstretch(p);
  float y = clamp(p.y, -uHead.y, uHead.y);
  float w = headWidth(y);
  float lean = headSquareSlope(y);
  vec2 depth = depthAt(y);
  // Widening stretches each slice sideways only. Its depth stays as it was.
  float r = length(vec2(p.x / uWide.x, (p.z - depth.y) / depth.x));
  float d = (r * r - w * w) / max(sqrt(4.0 * r * r + lean * lean), 1e-4) * min(min(depth.x, uWide.x), min(uTall, 1.0));
  float past = abs(p.y) - uHead.y;
  return past > 0.0 ? length(vec2(max(d, 0.0), past)) : d;
}

// Which way the surface faces, worked out from the slice's oval and the slope
// of the width. Differencing headDistance would difference that slope a second
// time and every bump in a drawn outline would show in the shading.
vec3 headNormal(vec3 p) {
  p = unstretch(p);
  float y = clamp(p.y, -uHead.y, uHead.y);
  vec2 depth = depthAt(y);
  vec2 q = vec2(p.x / uWide.x, (p.z - depth.y) / depth.x);
  float reach = 0.054 * uHead.y;
  vec2 above = depthAt(y + reach);
  vec2 below = depthAt(y - reach);
  float drift = ((p.z - above.y) / above.x - (p.z - below.y) / below.x) / (2.0 * reach);
  return normalize(vec3(2.0 * q.x / uWide.x, (2.0 * q.y * drift - headSquareSlope(y)) / uTall, 2.0 * q.y / depth.x));
}

// Set once a pixel in main(): a bulge that travels up through the head as the
// body arrives in it, and the height it has reached.
float gSwell;
float gSwellAt;

// What grows out of the head. Each is a tapered stroke from a root inside the
// head to a tip, drawn flat behind the head and measured once a pixel.
// sprouts.ts moves them. Returns the distance to the nearest in units, and how
// far along it the pixel is from root to tip.
vec2 sproutDistance(vec2 q, vec2 centre, vec2 frame) {
  float d = 1.0;
  float along = 0.0;
  float k = uBlobs.y;
  for (int i = 0; i < BLOBS; i++) {
    vec2 pa = q - uBlob[i].xy;
    vec2 ba = uBlob[i].zw - uBlob[i].xy;
    // When a spring overshoots, ease the tip into the last tenth of the portrait.
    if (uFace > 0.5) {
      vec2 tip = uBlob[i].zw + centre;
      vec2 past = max(abs(tip) + uBlobFat[i].y - 0.9 * frame, vec2(0.0));
      ba -= sign(tip) * past * past / (past + 0.05 * frame);
    }
    float h = clamp(dot(pa, ba) / max(dot(ba, ba), 1e-7), 0.0, 1.0);
    float one = length(pa - ba * h) - mix(uBlobFat[i].x, uBlobFat[i].y, h);
    // Neighbours run together like drops.
    float w = clamp(0.5 + 0.5 * (d - one) / k, 0.0, 1.0);
    along = mix(along, h, w);
    d = mix(d, one, w) - k * w * (1.0 - w);
  }
  return vec2(d, along);
}

// The head on its way to becoming the ball. Each is measured in its own frame and the two are blended.
float figureDistance(vec3 local) {
  // A flat or squared-off head has a wide chin, and pushing its whole surface out would grow a brim there.
  if (uWidens > 0.0 && gSwell > 0.0) {
    float from = (local.y - gSwellAt) / (0.48 * uHead.y);
    float wider = 1.0 + gSwell / uHead.x * exp(-from * from);
    float head = headDistance(vec3(local.x / wider, local.y, local.z / wider));
    return gShape <= 0.0 ? head : mix(head, ballDistance(gSpin * local), gShape);
  }
  float d = gShape <= 0.0 ? headDistance(local)
    : gShape >= 1.0 ? ballDistance(gSpin * local)
    : mix(headDistance(local), ballDistance(gSpin * local), gShape);
  if (gSwell <= 0.0) return d;
  float off = (local.y - gSwellAt) / (0.48 * uHead.y);
  return d - gSwell * exp(-off * off);
}

float roundBox(vec2 p, vec2 half_, float radius) {
  vec2 q = abs(p) - half_ + radius;
  return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - radius;
}

// The neck and shoulders, from the body's widths. The neck carries on up
// behind the head, so no gap opens under the jaw.
// The neck ends in a round cap centred at the height given, the point the head
// turns about. That point is deep inside the head, further from its surface
// than the cap is wide, so the head covers the neck's end at every turn.
float bodyDistance(vec2 p, float top) {
  float past = p.y - top;
  if (past > 0.0) return length(vec2(p.x, past)) - bodyWidth(top);
  float w = bodyWidth(p.y);
  float slope = (bodyWidth(p.y + 0.004) - bodyWidth(p.y - 0.004)) / 0.008;
  return (abs(p.x) - w) / sqrt(1.0 + slope * slope);
}

// Where a point of the figure is for the waves: the whole figure bent round as
// if it were part of a ball, so one wave runs through the body and the head.
vec3 waveAt(vec2 fig) {
  return normalize(vec3(fig.x * 1.7, (fig.y - uBody.x + 0.05) * 2.3, 0.5));
}

// One eye. Returns the solid core in x and the glow round it in y.
// side is -1 for the left eye and 1 for the right. An open eye is the head's
// own eye, an oval or a pill, turned about its middle and cut flat by
// a lid above and a lid below when the feeling brings them in. A shut one is a
// level dash.
vec2 eye(vec2 at, float side, float open, float aa) {
  // With an uneven pair the right eye grows and the left shrinks a little.
  vec2 own = uEye.zw * uEyeSize * (1.0 + uEyeForm.w * (side > 0.0 ? 1.0 : -0.4));
  // One length for the eye's size whatever its shape.
  float mean = sqrt(own.x * own.y);
  float lean = -side * uEyeForm.z * open;
  float c = cos(lean), s = sin(lean);
  at = mat2(c, s, -s, c) * at;
  vec2 half_ = vec2(mix(max(own.x, 1.2 * mean), own.x * uEyeForm.x, open), mix(0.16 * mean, own.y * uEyeForm.y, open));
  float box = roundBox(at, half_, min(half_.x, half_.y));
  float oval = (length(at / half_) - 1.0) * min(half_.x, half_.y);
  float awake = smoothstep(0.2, 0.8, open);
  float d = mix(box, mix(oval, box, uPill), awake);
  // The lids, measured on the eye's own size. out_ runs from -1 at the inner corner to 1 at the outer.
  float out_ = side * at.x / own.x;
  float rise = own.y / 1.22;
  float upper = at.y - rise * (mix(2.0, uLids.x, awake) + uLids.y * out_);
  float lower = rise * (uLids.w * out_ - mix(2.0, uLids.z, awake)) - at.y;
  float blend = 0.25 * min(own.x, rise);
  d = smax(smax(d, upper, blend), lower, blend);
  return vec2(1.0 - smoothstep(-aa, aa, d), exp(-max(d, 0.0) / (0.6 * mean)));
}

vec4 bodyLayer(vec2 p, vec3 headAt, vec3 pivot, float soft, float needles, float px) {
  if (uFace > 0.5) return vec4(0.0);
  float top = uBody.x;
  float rise = smoothstep(0.0, 0.62, uBall);
  // The flat body. The neck bends from the shoulders to the point the head
  // turns about, which moves as the head pushes out towards what it looks at.
  vec2 bp = p;
  bp.x -= uSway * smoothstep(top - 0.58, top - 0.13, p.y);
  vec2 nape = pivot.xy + headAt.xy;
  float bend = top - 0.19;
  float up = clamp((p.y - bend) / (nape.y - bend), 0.0, 1.0);
  bp.x -= (nape.x - uSway) * up * up * (3.0 - 2.0 * up);
  bp.y -= uBreath * 0.004 * smoothstep(top - 0.03, top - 0.33, p.y);
  // The shoulders drop or hunch, from just inside the neck's width out to the body's widest. The neck stays where it is.
  bp.y += uSag * smoothstep(0.7 * uBody.z, max(0.85 * uBody.w, uBody.z + 0.05), abs(bp.x));
  // The body's top stays below the point the head turns about. A head that sinks further pushes the body down with it, so the neck's cap never takes a shoulder's width.
  bp.y += max(top - nape.y, 0.0);
  float capY = max(nape.y, top);
  float bd = bodyDistance(bp, capY);
  // Where the body's colour is read. It runs upwards as the body does.
  vec2 cp = bp;
  // How far the rim that gathers the body starts from the head: past the bottom of the bust.
  float reach0 = 0.57 - top;
  if (rise > 0.0) {
    // What is left of the body lies inside a rim that closes in on the head
    // from below, so the base lifts first. The rim wobbles as it comes.
    vec2 off = p - headAt.xy;
    float away = length(off);
    float round_ = atan(off.x, -off.y);
    float reach = mix(reach0, 0.0, rise);
    float rim = reach * (1.0 + smoothstep(0.0, 0.2, rise) * (0.07 * sin(3.0 * round_ + 9.0 * uBall) + 0.04 * sin(5.0 * round_ - 14.0 * uBall + 1.0)));
    // The shoulders draw in towards the neck as the body runs up it.
    float slim = mix(1.0, 0.5, smoothstep(0.15, 0.9, rise));
    cp = vec2(bp.x / slim, bp.y - 0.3 * rise);
    bd = bodyDistance(vec2(bp.x / slim, bp.y), capY) * slim;
    // Joined softly, so there is no corner where the rim meets the sides.
    bd = smax(bd, away - rim, 0.07);
    // A bead hangs where the rim is lowest and rides up with it.
    float fat = 0.08 * sin(3.1416 * smoothstep(0.1, 1.0, rise));
    if (fat > 0.0) bd = smin(bd, length(off - vec2(0.04 * sin(7.0 * uBall), fat - reach)) - fat, 0.06);
  }
  // The soft edge lies inside the outline, so the figure fades out by the line.
  float bodyAlpha = 1.0 - smoothstep(-soft, soft * 0.25, bd);
  // The bust fades out at the bottom. The fade goes as the rim comes up through it, and the rim is its bottom edge from then on.
  float fade = smoothstep(top - 0.45 + uRaise, top - 0.23 + uRaise, p.y);
  bodyAlpha *= mix(fade, 1.0, 1.0 - smoothstep(reach0 - 0.32, reach0 - 0.08, mix(reach0, 0.0, rise))) * (1.0 - smoothstep(0.85, 1.0, rise));
  // The body's colours are pushed along the way the feeling flows and round its middle.
  {
    vec2 middle = vec2(0.0, top - 0.23);
    float twist = uFlow.z * 0.5 * sin(uFlowed.z * 1.7 - 5.0 * length(cp - middle));
    cp += 0.07 * vec2(
      uFlow.x * sin(7.0 * cp.x - 3.0 * uFlowed.x + 3.0 * cp.y) - twist * (cp.y - middle.y),
      uFlow.y * sin(7.0 * cp.y - 3.0 * uFlowed.y + 3.0 * cp.x) + twist * cp.x);
  }
  vec3 bodyColor = bodyColour(cp);
  // The ball's fine spikes, on the body too. The body is flat, so they are
  // drawn flat: a lattice of pale dots across it, and spikes along its outline
  // that stand out square to it. The same waves lift them.
  float fur = uFur * (1.0 - smoothstep(0.0, 0.25, rise));
  if (fur > 0.0 && bd < fur + 2.0 * px) {
    float pitch = uSpike.x * uBallR;
    vec3 round_ = waveAt(p);
    if (needles > 0.0 && bd > -min(soft, 0.0025)) {
      const float e = 0.003;
      vec2 out_ = normalize(vec2(
        bodyDistance(bp + vec2(e, 0.0), capY) - bodyDistance(bp - vec2(e, 0.0), capY),
        bodyDistance(bp + vec2(0.0, e), capY) - bodyDistance(bp - vec2(0.0, e), capY)) + 1e-6);
      float along = dot(bp, vec2(-out_.y, out_.x)) / pitch;
      float nearest_ = floor(along + 0.5);
      float tall = fur * furLift(round_, hash2(vec2(nearest_, floor(bp.y * 9.0) + 40.0)));
      float gap = spikeGap(abs(along - nearest_) * pitch, max(bd, 0.0), tall);
      // A spike only a pixel or two tall reads as a rough edge, so it is left out until it is tall enough to read as a point.
      float spike = needles * (1.0 - smoothstep(0.0, 1.2 * px, gap)) * fade * smoothstep(2.0 * px, 5.0 * px, tall);
      bodyColor = mix(bodyColor, vec3(1.0), 0.6 * spike * clamp(bd / max(fur, 1e-4), 0.0, 1.0));
      bodyAlpha = max(bodyAlpha, spike);
    }
    if (bd < 0.0) {
      vec2 q = bp / pitch;
      float row = floor(q.y / 0.866 + 0.5);
      q.x -= 0.5 * mod(row, 2.0);
      vec2 middle = vec2(floor(q.x + 0.5), row);
      float off = length(vec2(q.x - middle.x, q.y - row * 0.866)) / (0.5 * SPIKE_FILL);
      float lift = furLift(round_, hash2(middle + 23.0));
      bodyColor = mix(bodyColor, vec3(1.0), 0.6 * uShow.x * (fur / max(uFur, 1e-4)) * lift * max(1.0 - off, 0.0) * smoothstep(0.0, -2.0 * pitch, bd));
    }
  }
  return vec4(bodyColor * bodyAlpha, bodyAlpha);
}

void main() {
  vec2 p = (gl_FragCoord.xy - 0.5 * uRes) / uUnit - vec2(0.0, uLift);
  // A close portrait leans in about its centre. The bust leans in about the neck.
  vec2 root = uFace > 0.5 ? vec2(0.0) : vec2(0.0, uBody.x - 0.13);
  float zoom = uFace > 0.5 ? mix(1.0, uZoom, 0.25) : uZoom;
  p = (p - root) / zoom + root;
  float px = 1.0 / (uUnit * zoom);
  // The fade grows faster than the setting, so its top end is a wide haze. At 0.5 it is 0.0025 units.
  float soft = 0.0025 * pow(2.0 * uSoft, 1.5);
  // The fine spikes along the outline are hard-edged. They thin away as the edge is made softer, or they would fill the fade in.
  float needles = 1.0 - smoothstep(0.0025, 0.012, soft);
  // How far past 0.5 the edge has been softened, 0 to 1.
  float hazy = smoothstep(0.0025, 0.037, soft);

  mat3 turn = turnMatrix(uTurn);
  // Gathering into the ball. The base of the body lifts first and the body
  // runs up into the head. The head swells as it arrives, then rounds off into
  // the ball where it is. The spikes come out last.
  // The jaw fills out once the body has gone in, so the blend into the ball has no point at the bottom.
  gChin = clamp(mix(uChin, 1.0, smoothstep(0.56, 0.76, uBall)), 0.0, 1.0);
  gShape = smoothstep(0.48, 0.9, uBall);
  gSpin = spinMatrix(uSpin);
  gGrow = smoothstep(0.9, 1.0, uBall);
  // Only the bust has a body to gather into the head.
  gSwell = uFace > 0.5 ? 0.0 : 0.23 * uHead.x * smoothstep(0.36, 0.56, uBall) * (1.0 - smoothstep(0.6, 0.88, uBall));
  gSwellAt = uHead.y * mix(-1.07, 0.75, smoothstep(0.36, 0.8, uBall));
  // The eyes shrink to fit the ball's face and sit near its middle.
  float eyeScale = mix(1.0, uBallEye.x, gShape);
  float eyeY = mix(uHead.z + (uEye.y - uHead.z) * uTall, uBallEye.y, gShape);
  vec2 eyeLeft = uGaze + vec2(-uEye.x * uWide.x, eyeY);
  vec2 eyeRight = uGaze + vec2(uEye.x * uWide.x, eyeY);
  gEyeLeft = eyeLeft * eyeScale;
  gEyeRight = eyeRight * eyeScale;
  gEyeClear = (1.1 * max(uEye.z * uEyeForm.x, uEye.w * uEyeForm.y) * uEyeSize + 0.012) * eyeScale;
  vec3 headAt = mix(vec3(uSway + uReach.x, uReach.y, 0.0), vec3(BALL_AT, 0.0), smoothstep(0.0, 0.9, uBall));
  // The ball bobs with its jiggle.
  headAt.y += 0.022 * uWobble * gShape;
  // The head turns about a point low in the skull. The ball turns about its own middle.
  vec3 pivot = vec3(0.0, uHead.z, 0.0) * (1.0 - gShape);

  // In a portrait the camera follows the middle of the turning head.
  if (uFace > 0.5) headAt.xy = (pivot * turn - pivot).xy;
  vec4 body = bodyLayer(p, headAt, pivot, soft, needles, px);
  vec3 paint = body.rgb;
  float bodyAlpha = body.a;
  float alpha = bodyAlpha;

  // The head.
  // Each step is at least STRIDE long, so a ray that skims the head still gets
  // past it within the loop and its closest pass is measured, which is what
  // draws the soft edge.
  const float START = 0.38;
  const float STRIDE = 0.008;
  // The solid head stops this far inside its outline and fades out by the line.
  float EDGE = min(soft * 0.6, 0.004);
  vec3 ro = vec3(p - headAt.xy, START);
  float t = 0.0;
  float nearest = 1.0;
  bool hit = false;
  vec3 local = vec3(0.0);
  vec3 closest = vec3(0.0);
  float headAlpha = 0.0;
  // How much of its own light a spike gives off at this pixel, 0 to 1.
  float lifted = 0.0;
  // How far the pixel is from what grows out of the head, and how far along it.
  vec2 sprout = vec2(1.0, 0.0);
  // The head's size on screen, as one length.
  float headR = sqrt(uHead.x * uHead.y);
  // Nothing of the head reaches a pixel this far from it, so the walk is skipped there.
  float headReach = 1.2 * length(vec2(uHead.x * max(uWide.x, 1.04 * uHead.w), uHead.y * max(uTall, 1.0))) + 0.4 * abs(uHead.z) + uFur + 0.04;
  bool nearHead = dot(ro.xy, ro.xy) < headReach * headReach;
  // What grows out of the head can reach further than the head's own walk is run for.
  if (uBlobs.x > 0.0 && dot(ro.xy, ro.xy) < (headReach + 0.3) * (headReach + 0.3)) {
    sprout = sproutDistance(ro.xy, headAt.xy + vec2(0.0, uLift / zoom), 0.5 * uRes * px);
  }
  if (gShape >= 1.0) {
    // The finished ball, spikes and all.
    vec3 foot;
    vec3 found = ballWalk(gSpin * (turn * ro), gSpin * (turn * vec3(0.0, 0.0, -1.0)), max(EDGE, 1.2 * px), foot);
    headAlpha = found.x;
    hit = found.x >= 1.0;
    // A risen spike glows along its whole length, most at its point.
    lifted = uShow.y * (0.3 * found.z + 0.7 * found.y);
    // Its colour is that of the ball under it, so a spike is made of the same stuff.
    local = foot * gSpin;
  } else if (nearHead) {
    for (int i = 0; i < 160; i++) {
      local = turn * (ro - vec3(0.0, 0.0, t) - pivot) + pivot;
      float d = figureDistance(local) + EDGE;
      if (d < nearest) { nearest = d; closest = local; }
      if (d < 0.0004) { hit = true; break; }
      t += max(d * 0.6, STRIDE);
      if (t > 2.0 * START) break;
    }
    // A long step can land inside the head. Walk back out to the surface.
    if (hit) {
      for (int i = 0; i < 3; i++) {
        t += figureDistance(local) + EDGE;
        local = turn * (ro - vec3(0.0, 0.0, t) - pivot) + pivot;
      }
    }
    // A ray that misses takes its colour from where it passed closest to the head.
    if (!hit) local = closest;
    headAlpha = hit ? 1.0 : 1.0 - smoothstep(0.0, EDGE, nearest);
    // The fine spikes on the head. Seen end on they are pale dots. Past the
    // outline they stand out from the point the ray passed closest to.
    float fur = uFur * (1.0 - smoothstep(0.0, 0.25, uBall));
    if (fur > 0.0 && (hit || nearest < fur + EDGE + 2.0 * px)) {
      vec3 dir = normalize(unstretch(local) + 1e-5);
      vec4 near = spikeNear(dir);
      float across = length(dir - near.xyz) / (0.5 * SPIKE_FILL * uSpike.x);
      vec3 where = waveAt(p);
      float lift = furLift(where, near.w);
      // None over the eyes.
      lift *= hit ? smoothstep(1.0, 1.7, min(length(local.xy - eyeLeft), length(local.xy - eyeRight)) / gEyeClear) : 1.0;
      if (hit) {
        lifted = uShow.x * (fur / max(uFur, 1e-4)) * lift * max(1.0 - across, 0.0);
      } else {
        // Along the outline the spikes are counted round the head's middle, so each one is a clean needle pointing outwards.
        float pitch = uSpike.x * uBallR;
        float round_ = atan(ro.x, ro.y) * headR / pitch;
        float one = floor(round_ + 0.5);
        float above = max(nearest - EDGE, 0.0);
        float tall = fur * furLift(where, hash2(vec2(one, 77.0)));
        float gap = spikeGap(abs(round_ - one) * pitch * length(ro.xy) / headR, above, tall);
        // None where the neck is behind, and none round a sprout.
        float spike = needles * (1.0 - smoothstep(0.0, 1.2 * px, gap)) * (1.0 - bodyAlpha) * smoothstep(2.0 * px, 5.0 * px, tall);
        spike *= smoothstep(0.0, 0.008, sprout.x);
        if (spike > headAlpha) {
          headAlpha = spike;
          lifted = clamp(above / fur, 0.0, 1.0);
        }
      }
    }
  }
  // What grows out of the head lies behind it and over the body. It runs softly into the head's outline.
  float joined = hit ? sprout.x : smin(sprout.x, nearest - EDGE, uBlobs.y + 0.004);
  float edge = max(EDGE, 1.2 * px);
  float sproutAlpha = uBlobs.x * (1.0 - smoothstep(-edge, 0.0, joined));
  // The head's half sizes, for placing colour.
  vec3 headHalf = vec3(uHead.x, uHead.y, 1.16 * uHead.x);
  if (sproutAlpha > 0.0) {
    // One flat tone of the head's colour where it stands, paler towards its tip.
    vec3 at = turn * (vec3(ro.xy, 0.0) - pivot) + pivot;
    vec3 tone = mix(headColour(unstretch(at) / headHalf, 0.0), vec3(1.0), 0.25 * sprout.y);
    paint = tone * sproutAlpha + paint * (1.0 - sproutAlpha);
    alpha = sproutAlpha + alpha * (1.0 - sproutAlpha);
  }
  if (headAlpha > 0.0) {
    // The ball's own frame, which spins. Its colours and eyes ride on it.
    vec3 spun = gSpin * local;
    vec3 share = mix(unstretch(local), spun, gShape) / headHalf;
    // The smooth facing sets the rim and the colour. The bumps are lit separately.
    vec3 normal = normalize(mix(headNormal(local), normalize(local + 1e-5), gShape));
    float facing = clamp((normal * turn).z, 0.0, 1.0);
    float rim = hit ? 1.0 - facing : 1.0;
    // The head hides the body behind it completely, even where its own edge pales.
    float cover = headAlpha;

    // Near a sprout the head keeps its full colour, so the two read as one piece.
    float rooted = uBlobs.x * (1.0 - smoothstep(0.0, 0.03, sprout.x));
    vec3 headColor = headColour(share, rim * (1.0 - rooted));
    // The crown pales towards its outline.
    headAlpha *= 1.0 - 0.45 * (1.0 - rooted) * rim * rim * smoothstep(-0.5, 0.5, share.y);
    // A softer edge fades the whole head out towards its outline, and lets what is behind show through the fade.
    headAlpha *= 1.0 - hazy * (1.0 - rooted) * pow(rim, mix(4.0, 1.3, hazy));
    cover = mix(cover, headAlpha, hazy);

    // No lamp falls on the ball. A spike gives off more of its own light the higher it stands.
    headColor = mix(headColor, vec3(1.0), 0.6 * lifted);
    if (hit && (gSpin * normal).z > 0.0) {
      float aa = 1.5 * px / eyeScale;
      vec2 left = eye(spun.xy / eyeScale - eyeLeft, -1.0, uOpen.x, aa);
      vec2 right = eye(spun.xy / eyeScale - eyeRight, 1.0, uOpen.y, aa);
      float glow = max(left.y, right.y) * uGlow * facing;
      float core = max(left.x, right.x);
      headColor = mix(headColor, uEyeColour, clamp(glow * 0.75, 0.0, 1.0));
      headColor = mix(headColor, uEyeColour, core);
      headAlpha = max(headAlpha, core);
    }
    paint = headColor * headAlpha + paint * (1.0 - cover);
    alpha = headAlpha + alpha * (1.0 - cover);
  }

  gl_FragColor = vec4(paint, alpha);
}
`;function Xa(e,t,o){let n=e.createShader(t);if(!n)throw new Error("Could not create shader");if(e.shaderSource(n,o),e.compileShader(n),!e.getShaderParameter(n,e.COMPILE_STATUS))throw new Error(e.getShaderInfoLog(n)??"Shader compile failed");return n}function Va(e){let t=e.createProgram();if(!t)throw new Error("Could not create program");if(e.attachShader(t,Xa(e,e.VERTEX_SHADER,$a)),e.attachShader(t,Xa(e,e.FRAGMENT_SHADER,ja)),e.linkProgram(t),!e.getProgramParameter(t,e.LINK_STATUS))throw new Error(e.getProgramInfoLog(t)??"Program link failed");e.useProgram(t);let o=e.createBuffer();e.bindBuffer(e.ARRAY_BUFFER,o),e.bufferData(e.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),e.STATIC_DRAW);let n=e.getAttribLocation(t,"aPos");e.enableVertexAttribArray(n),e.vertexAttribPointer(n,2,e.FLOAT,!1,0,0);let a=new Map,r=s=>(a.has(s)||a.set(s,e.getUniformLocation(t,s)),a.get(s)??null),l=new Map;return{set(s,i,h,u,f){let m=r(s);h===void 0?e.uniform1f(m,i):u===void 0?e.uniform2f(m,i,h):f===void 0?e.uniform3f(m,i,h,u):e.uniform4f(m,i,h,u,f)},table(s,i,h,u,f){e.activeTexture(e.TEXTURE0+i),l.has(i)||(l.set(i,e.createTexture()),e.bindTexture(e.TEXTURE_2D,l.get(i)??null),e.texParameteri(e.TEXTURE_2D,e.TEXTURE_WRAP_S,e.CLAMP_TO_EDGE),e.texParameteri(e.TEXTURE_2D,e.TEXTURE_WRAP_T,e.CLAMP_TO_EDGE),e.texParameteri(e.TEXTURE_2D,e.TEXTURE_MIN_FILTER,e.LINEAR),e.texParameteri(e.TEXTURE_2D,e.TEXTURE_MAG_FILTER,e.LINEAR),e.uniform1i(r(s),i)),e.bindTexture(e.TEXTURE_2D,l.get(i)??null),e.texImage2D(e.TEXTURE_2D,0,e.RGBA,h,u,0,e.RGBA,e.UNSIGNED_BYTE,f)},setList(s,i,h){let u=r(s);i===2?e.uniform2fv(u,h):i===3?e.uniform3fv(u,h):e.uniform4fv(u,h)}}}var ae=(e,t,o)=>Math.min(o,Math.max(t,e)),_s=1/120;function yo({width:e,height:t}){return Math.min(t*Nt.height,e*Nt.width)}function Ja(e,t){return{x:e.width/2,y:e.height/2-t*yo(e)}}function Za(e,t,o){if(!e)return null;let n=Ja(t,o),a=Math.max(1,t.width,t.height)/2;return{x:ae((e.x-n.x)/a,-1,1),y:ae((n.y-e.y)/a,-1,1)}}function Qa(e,t,o){let n=Ja(t,o),a=e.x-n.x,r=n.y-e.y,l=Math.max(t.width/2,t.height/2,Math.abs(a),Math.abs(r),1);return{x:a/l,y:r/l}}function re(e,t,o,n){return t+(e-t)*Math.exp(-o*n)}function Ka(e,t,o,{hz:n,damping:a},r,l){let s=2*Math.PI*n*r,i=t+(s*s*(o-e)-2*a*s*t)*l;return[e+i*l,i]}function bo(e,t,o,n,a,r){[e.x,t.x]=Ka(e.x,t.x,o.x,n,a,r),[e.y,t.y]=Ka(e.y,t.y,o.y,n,a,r)}function wo(){return{seen:null,drift:{x:0,y:0},interest:0,focus:{x:0,y:0},head:{x:0,y:0},headSpeed:{x:0,y:0},gaze:{x:0,y:0},gazeSpeed:{x:0,y:0},body:{x:0,y:0},bodySpeed:{x:0,y:0},tilt:0,openLeft:1,openRight:1}}function Cs(e,t,o,n,a,r,l){let s=t&&e.seen?{x:(t.x-e.seen.x)/r,y:(t.y-e.seen.y)/r}:{x:0,y:0};e.drift.x=re(e.drift.x,s.x,r,18),e.drift.y=re(e.drift.y,s.y,r,18),e.seen=t?{...t}:null;let i=Math.min(Math.hypot(e.drift.x,e.drift.y),3),h=t||l?o.rest:0;e.interest+=(o.notice*i*(1-e.interest)-o.bore*(e.interest-h))*r,e.interest=ae(e.interest,0,1);let u=ae(e.interest/.3,0,1),f=l??(t?{x:(t.x+e.drift.x*o.lead)*u,y:(t.y+e.drift.y*o.lead)*u}:{x:0,y:0}),m=o.focusRate*a*(l?2:.2+e.interest);e.focus.x=re(e.focus.x,ae(f.x,-1.2,1.2),r,m),e.focus.y=re(e.focus.y,ae(f.y,-1.2,1.2),r,m),bo(e.head,e.headSpeed,{x:e.focus.x*o.head.gain,y:e.focus.y*o.head.gain},o.head,a,r),bo(e.body,e.bodySpeed,{x:e.focus.x*o.body.gain,y:e.focus.y*o.body.gain},o.body,a,r);let b={x:ae((e.focus.x-e.head.x)*2.2,-1,1),y:ae((e.focus.y-e.head.y)*2.2,-1,1)};bo(e.gaze,e.gazeSpeed,b,o.eyes,a,r),e.tilt=re(e.tilt,o.tilt*e.interest*ae(e.focus.x*3,-1,1),r,3*a),e.openLeft=re(e.openLeft,n[0],r,n[0]<e.openLeft?We.shut:We.open),e.openRight=re(e.openRight,n[1],r,n[1]<e.openRight?We.shut:We.open)}function er(e,t,o,n,a,r,l=null){if(r<=0)return;let s=Math.max(1,Math.ceil(r/_s));for(let i=0;i<s;i++)Cs(e,l?null:t,o,n,a,r/s,l)}function vt(e,t,o=Math.random){return{next:e+t[0]+o()*(t[1]-t[0]),until:0}}function tr(e,t,o){e.until=t+Bt,e.next=Math.max(e.next,t+o[0])}function or(e,t,o,n=Math.random){return e.next-t>o[1]&&(e.next=vt(t,o,n).next),t>=e.next&&(e.until=t+Bt,e.next=vt(t,o,n).next),t<e.until}var go={notice:9,bore:.9,rest:.45,lead:.07,focusRate:22,eyes:{hz:5,damping:.95},head:{hz:2.4,damping:.9,gain:1},body:{hz:1.3,damping:.95,gain:.45},tilt:.1,blinkGap:[1.4,3.6],leanIn:.35};var Is=(e,t)=>e.pleasure===t.pleasure&&e.arousal===t.arousal&&e.dominance===t.dominance,nr=(e,t)=>e===t||JSON.stringify(e)===JSON.stringify(t),ar=({head:e,headShape:t,body:o,eyes:n})=>({head:e,headShape:t,body:o,eyes:n}),Ws=(e,t)=>e.head===t.head&&nr(e.headShape,t.headShape)&&e.body===t.body&&nr(e.eyes,t.eyes),rr=({head:e,headShape:t,body:o,eyes:n})=>({head:t?{from:e,...t}:e,body:o,eyes:n}),ir=e=>e*e*(3-2*e),xo=e=>Math.min(1,Math.max(0,e));function Ds(e,t,o,n){if(!e?.isConnected||e.checkVisibility?.({checkVisibilityCSS:!0,checkOpacity:!0})===!1)return null;let a=e.getBoundingClientRect(),r=t.getBoundingClientRect();return!a.width||!a.height||!r.width||!r.height?null:Qa({x:(a.left+a.width/2-r.left)*o.width/r.width,y:(a.top+a.height/2-r.top)*o.height/r.height},o,n)}function sr(e,t){if(t==null)return e;let o=Date.now()-t;if(o<=0)return e;let n=1-.92*ir(xo(o/2e3));return{...e,bounce:e.bounce*n,tremble:e.tremble*n,dart:e.dart*n}}function lr(e,t,o={}){let n=e.getContext("webgl",{antialias:!1,premultipliedAlpha:!0});if(!n)throw new Error("visi: WebGL is not available");let a=Va(n),r=ga(t),l=r?.followPointer??!0,s=r?.feelings??le;if(s.calm.ramp.length!==Le*3||s.calm.body.length!==Ne*3)throw new Error("visi: a feeling's colours do not match the shader");n.clearColor(0,0,0,0);let i=o,h=null,u=F=>{let I=e.getBoundingClientRect();h={x:F.clientX-I.left,y:F.clientY-I.top}},f=()=>{h=null},m=F=>{F.pointerType!=="mouse"&&(h=null)};window.addEventListener("pointermove",u),window.addEventListener("pointerdown",u),window.addEventListener("pointerup",m),document.documentElement.addEventListener("pointerleave",f),window.addEventListener("blur",f);let b=Sn(),p=[],c=[],d=r?.live.turn,w=()=>{d!==r?.live.turn&&(d=r?.live.turn,p.length=0,c.length=0,ht(b))},x=F=>{w(),p.push(F)};r?.live.asked.add(x);let y=ar(t.state),S=Xt(s,Q[y.head].feelings),g=ro(rr(y)),E=g,L=g,T=1,ee=new Uint8Array(512*3*4),k=so(g,ee);a.table("uOutline",0,k.width,k.height,k.bytes);let B=t.state.feeling??t.state.restingMood,U=ft(B,De(le.calm),S),xe=De(sr(U,r?.live.settleAt)),St={...ct[t.state.activity]},M=De(U),ve=t.state.expressiveness,R=De(M),Oe=0,_e=0,ur=[],hr=[],Ve=new Array(Ne*4).fill(0),vo={x:0,y:0,swirl:0},Ce=Bn(),se={x:0,y:0,swirl:0},So=Ia(),Mo=new Array(ne*4).fill(0),Ao=new Array(ne*2).fill(0),O=wo(),te=Aa(),ko=vt(0,go.blinkGap),Mt=0,Eo=0,q=0,cr=F=>{let I=t.state,V=i.still??!1,Ke=i.target,At=i.framing==="face",$={...Zo,...i.params};w();let Fo=I.activity==="speaking",zo=I.form==="figure"&&te.amount<.02;if(V)Nn(b),c.length=0;else{if(!zo)ht(b),c.length=0;else if(Fo||I.activity==="listening"){Tn(b,c,B,F);for(let W of p){let nt=W.which==="any"?Mn(b):W.which;En(b,c,nt,B,W.lead,W.options)}}Pn(b,Fo&&zo?r?r.live.voice:null:0,ut(B).size),Yt(b,F)}p.length=0;let Ro=Gt(b),Po=F*(1-Ro);V||(q+=Po);let Se={width:e.clientWidth,height:e.clientHeight},kt=Math.min(window.devicePixelRatio||1,2),Je=Math.round(Se.width*kt),Ze=Math.round(Se.height*kt);(e.width!==Je||e.height!==Ze)&&(e.width=Je,e.height=Ze,n.viewport(0,0,Je,Ze)),Ws(I,y)||(y=ar(I),E=g,L=ro(rr(y)),T=0,S=Xt(s,Q[y.head].feelings),ft(B,U,S)),T<1&&(T=V?1:Math.min(1,T+F/cn),g=T>=1?L:fa(E,L,ir(T)),k=so(g,ee),a.table("uOutline",0,k.width,k.height,k.bytes));let Me=go,Lo=Ke&&"current"in Ke,No=At?0:g.lift,fe=Lo?Ds(Ke.current,e,Se,No):Ke;if(V||fe&&!Lo){if(O=wo(),fe&&Number.isFinite(fe.x)&&Number.isFinite(fe.y)){let H=Math.min(1,Math.max(-1,fe.x)),W=Math.min(1,Math.max(-1,fe.y));O.focus={x:H,y:W},O.head={x:H,y:W},O.body={x:H*Me.body.gain,y:W*Me.body.gain}}}else{Rn(b)&&tr(ko,q,Me.blinkGap);let W=or(ko,q,Me.blinkGap)?[0,0]:[1,1];er(O,l?Za(h,Se,No):null,Me,W,un,F,fe)}let Bo=g.turn*Math.PI/180,Ho=_n(b,O.head.x),dr=Ho*Bo,Oo=r?.live.over??D.over;ve=V||Math.abs(I.expressiveness-ve)<.001?I.expressiveness:re(ve,I.expressiveness,F,ln);let Ie=I.feeling??I.restingMood;if(!Is(Ie,B)){let H=Math.hypot(Ie.pleasure-B.pleasure,Ie.arousal-B.arousal,Ie.dominance-B.dominance);B=Ie,ft(B,U,S),V||(_e+=at.kick*U.pop*ve*Math.min(1,H/rn)*Math.min(1,sn/Oo))}let _o=ct[I.activity],Co=sr(U,r?.live.settleAt);if(V)yn(xe,Co),wn(St,_o),Oe=0,_e=0;else{bn(xe,Co,F,Oo),Wt(St,_o,F,D.over);let H=2*Math.PI*at.hz,W=Math.max(1,Math.ceil(F*120));for(let nt=0;nt<W;nt++)_e+=(-H*H*Oe-2*at.damping*H*_e)*(F/W),Oe+=_e*(F/W)}Yn(xe,St,M),pn(M,S.neutral,ve),V||za(vo,M,$.flow,b,Po),In(M,b,R),Hn(b,Ce),Ra(vo,Ce,se);let Et=M.bounce*Math.abs(Math.sin(q*5.2)),fr=M.tremble*Math.sin(q*41)*(.6+.4*Math.sin(q*7.3)),Io=M.dart*Math.tanh(5*Math.sin(q*2.3))*(.75+.25*Math.sin(q*.9)),Wo=Math.exp(.16*Oe+.05*Et);a.set("uRes",Je,Ze),a.set("uRange",k.headRange,k.bodyRange),a.set("uHead",g.wide,g.half,g.pivot,g.depth),a.set("uDrift",g.drift*g.wide),a.set("uBody",g.top,g.base,g.neck,g.widest);let Do=[dr,O.head.y*Bo*.6-R.nod,O.tilt+R.roll];a.set("uTurn",...Do),a.set("uOpen",O.openLeft,O.openRight);let qo=(O.gaze.x+R.gazeX+Io)*Ht.x*g.wide,Yo=(O.gaze.y+R.gazeY+.3*Io)*Ht.y*g.half;a.set("uGaze",qo,Yo),a.set("uSway",O.body.x*nn+Cn(b)),a.set("uReach",Ho*Ot.x+.0035*fr,O.head.y*Ot.y+R.lift+.016*Et+.02*Oe),a.set("uZoom",1+an*Me.leanIn*O.interest+R.lean);let K=g.eyes,pr=R.eyeSize*R.eyeWide*(1+Math.max(R.uneven,0));a.set("uEye",K.x,K.y,K.halfWide,K.halfTall),a.set("uPill",K.pill);let mr=R.eyeSize*R.eyeTall*(1+Math.max(R.uneven,0)),br=Math.min(ma(g,Math.abs(qo))/Math.max(pr,.001),ba(g,Math.abs(Yo))/Math.max(mr,.001));a.set("uEyeSize",R.eyeSize*Math.min(1,br)),a.set("uEyeForm",R.eyeWide,R.eyeTall,(K.swing*R.eyeTilt-K.tilt)*Math.PI/180,R.uneven),a.set("uLids",R.lidTop,R.lidTopLean,R.lidBottom,R.lidBottomLean);let Qe=xo(I.spikiness),Go=Math.min(1,Qe/tn);a.set("uFur",hn*$.fur*M.fur*Qe*Ce.fur),a.set("uShow",Go,Go),a.set("uRag",M.furRag);let Tt=M.headWide/Math.sqrt(Wo),Ft=M.headTall*Wo;a.set("uWide",Tt,M.shoulders),a.set("uChin",xo(($.chin+M.chin-Lt)/(1-Lt))),a.set("uTall",Ft),a.set("uSag",R.sag-.012*Et),a.set("uFlowed",se.x,se.y,se.swirl);let Uo=Math.hypot(M.flowX,M.flowY)||1;a.set("uFlow",M.flowX/Uo,M.flowY/Uo,M.swirl),a.setList("uRamp",3,Dt(M.ramp,q,Ae.swing,ur,M.hue)),a.setList("uPatchColor",3,Dt(M.body,q+40,Ae.swing,hr,M.hue));let yr=Math.sqrt(Math.min(1.2,g.widest/on));for(let H=0;H<me.length;H++){let W=me[H];Ve[H*4]=W.x*g.widest+Ae.wander*Math.sin(se.x*1.3+se.swirl*.8+H*2.1),Ve[H*4+1]=g.top-W.depth+Ae.wander*Math.sin(se.y*1.3+se.swirl*.8+H*1.7+1.57),Ve[H*4+2]=W.radius*yr}a.setList("uPatch",4,Ve),a.set("uSlide",Ae.slide),a.set("uGlow",$.glow*M.glow*g.shine),a.set("uEyeColour",...g.eyeColour),a.set("uSoft",$.soft),a.set("uBreath",Math.sin(q*1.3));let wr=Math.hypot(O.headSpeed.x,O.headSpeed.y),et=Pa(M,$.waveLength,$.spikeSize),$o=et.length;Fa(te,I.form==="ball",null,V,O.interest,wr,M.furPace*(1-Ro),$o,M.furUp,M.furOften,F,$.spins>0?1/$.spins:0,et.rag,et.gap),V||La(b,te,M,et,F);let ie=A.radius*$.ballSize,[tt,ot]=te.waves;a.set("uBall",te.amount);let jo=Math.min(1,Qe/en)*ve;Ga(So,U,q,g,Tt,Ft,jo,V,F);let zt=Math.min(1,Math.max(0,te.amount/.3)),Xo=Ua(So,g,Do,Tt,Ft,1-zt*zt*(3-2*zt),Mo,Ao),Vo=At?Na(Se,g,{amount:te.amount,radius:ie,feel:M,grow:jo}):null;a.set("uFace",At?1:0),a.set("uUnit",(Vo?.unit??yo(Se))*kt),a.set("uLift",Vo?.lift??g.lift),a.set("uWidens",g.widens),a.set("uRaise",mt-g.lift),a.setList("uBlob",4,Mo),a.setList("uBlobFat",2,Ao),a.set("uBlobs",Xo<0?0:1,.003+.02*Math.max(Xo,0)),a.set("uSpin",te.turned*$.spins*2*Math.PI),a.set("uBallR",ie);let Rt=Math.min(1,A.eyeReach*ie/(K.x+K.halfWide),A.eyeReach*ie/(A.eyeRise*ie+K.halfTall)),gr=Math.min(A.eyeRise*ie,Math.max(-A.eyeRise*ie,K.y*Rt));a.set("uBallEye",Rt,gr/Rt),a.set("uWobble",te.wobble),a.set("uClock",q),a.set("uWaveA",tt.x,tt.y,tt.z,co(tt,Ce)),a.set("uWaveB",ot.x,ot.y,ot.z,co(ot,Ce)),a.set("uSpike",A.spikeGap*$.spikeSize*M.furFine,ie*A.spikeHeight*Qe*(.8+.2*O.interest)*(.6+.4*Math.min(M.fur,1.5)),$o),n.clear(n.COLOR_BUFFER_BIT),n.drawArrays(n.TRIANGLES,0,3)},To=F=>{let I=Math.min((F-(Eo||F))/1e3,.1);Eo=F,cr(I),Mt=visiImage(To)};return Mt=visiImage(To),{update(F){i=F},destroy(){visiAnnuler(Mt),r?.live.asked.delete(x),window.removeEventListener("pointermove",u),window.removeEventListener("pointerdown",u),window.removeEventListener("pointerup",m),document.documentElement.removeEventListener("pointerleave",f),window.removeEventListener("blur",f)}}}return kr(qs);})();
