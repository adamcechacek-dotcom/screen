# Společný kód: stránka sama pozná novou verzi (version.txt) a načte se znovu
# s ?v=<verze> (obchází mezipaměť GitHub Pages i prohlížeče), plynule přes černou.
# window.AU_OK() může načtení odložit (např. TV během livestreamu).
AU_JS = r"""<script>(function(){let ver=null,busy=false;const Q=new URLSearchParams(location.search);
async function go(v){busy=true;Q.set('v',v);const u=location.pathname+'?'+Q;try{await fetch(u,{cache:'reload'})}catch(e){}
const d=document.documentElement;d.style.transition='opacity .35s';d.style.opacity=0;setTimeout(()=>location.replace(u),380)}
window.AU_GO=()=>{if(window.AU_NEW&&!busy)go(window.AU_NEW)};
async function chk(){if(busy)return;try{const v=(await(await fetch('version.txt?'+Date.now(),{cache:'no-store'})).text()).trim();if(!v)return;
if(ver===null){ver=Q.get('v')||v;if(ver===v)return}
if(v!==ver){window.AU_NEW=v;if(window.AU_WAIT)return;if(!window.AU_OK||window.AU_OK())go(v)}}catch(e){}}
chk();setInterval(chk,20000)})();</script>"""
