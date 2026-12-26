"use strict";
// Núcleo determinístico da Mesa (sem rede, sem IA). Copiado de app.html sem alterar a lógica.
const norm=s=>(s||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const doiRe=/10\.\d{4,9}\/[^\s"'<>\])}]+/gi;
function cleanDoi(d){return d.replace(/[.,;]+$/,"").toLowerCase()}
function pageAt(text,pos){let page=1;const before=text.slice(0,pos);const marks=[...before.matchAll(/(?:<!--\s*p[aá]gina\s+(\d+)\s*-->|\[\s*p[aá]gina\s+(\d+)\s*\]|---\s*page\s+(\d+)|^\s*p[aá]gina\s+(\d+)\s*$)/gim)];if(marks.length){const m=marks[marks.length-1];page=+(m[1]||m[2]||m[3]||m[4])}else page=1+(before.match(/\f/g)||[]).length;return page}
function sectionAt(text,pos){const before=text.slice(0,pos).split(/\n/);for(let i=before.length-1;i>=0;i--){const l=before[i].trim();const m=l.match(/^#{1,4}\s+(.+)/)||l.match(/^([A-ZÁÉÍÓÚ][A-Za-zÁ-ú ]{2,40})$/);if(m){const t=m[1].trim();if(t.length<=90&&!/[.;:]$/.test(t)&&/^[A-ZÁÉÍÓÚÀÂÃÊÔÇ0-9]/.test(t))return t}}return "sem seção detectada"}
const ABREV=/(?:\bet al|\bp|\bpp|\bvs|\bDr|\bDra|\bProf|\bNo|\bFig|\bcf|\bex|\b[A-ZÁÉÍÓÚ])$/;
function fimDeFrase(text,i){return /[.!?]/.test(text[i])&&/^["”)\]]*\s+["“(\[]*[A-ZÁÉÍÓÚÀÂÃÊÔÇ0-9]/.test(text.slice(i+1,i+8))&&!ABREV.test(text.slice(Math.max(0,i-8),i))}
function sentenceAt(text,pos){let a=pos;while(a>0&&text[a-1]!=="\n"&&!fimDeFrase(text,a-1))a--;if(a>0&&text[a-1]!=="\n")a=a;let b=pos;while(b<text.length&&text[b]!=="\n"&&!fimDeFrase(text,b))b++;if(b-a>1400){a=Math.max(a,pos-700);b=Math.min(b,pos+700)}return text.slice(a,Math.min(text.length,b+1)).trim().replace(/\s+/g," ")}
function parseRefs(block){
  block=(block||"").trim();if(!block)return[];
  const lines=block.split(/\n/);let items=[];let cur="";
  const numbered=lines.some(l=>/^\s*(?:\[\d+\]|\d+[.)])\s+/.test(l));
  for(const l of lines){
    if(numbered&&/^\s*(?:\[\d+\]|\d+[.)])\s+/.test(l)){if(cur.trim())items.push(cur.trim());cur=l.replace(/^\s*(?:\[\d+\]|\d+[.)])\s+/,"")}
    else if(!numbered&&!l.trim()){if(cur.trim())items.push(cur.trim());cur=""}
    else cur+=(cur?" ":"")+l.trim();
  }
  if(cur.trim())items.push(cur.trim());
  // DOI solto em lote: cada DOI vira item se bloco é só DOIs
  if(items.length===1&&(block.match(doiRe)||[]).length>1&&block.replace(doiRe,"").replace(/[\s,;]/g,"").length<20)items=[...block.matchAll(doiRe)].map(m=>m[0]);
  return items.map((raw0,i)=>{
    const raw=raw0.replace(/\s+/g," ").trim();
    const doi=(raw.match(doiRe)||[]).map(cleanDoi)[0]||"";
    const year=(raw.match(/\b(19|20)\d{2}\b/)||[])[0]||"";
    const surname=norm(((raw.match(/^((?:(?:da|de|do|dos|das|van|von|del|della|di|la|le|el|al|bin|ten|ter)\s+)*[A-Za-zÁ-ú'’-]+)/i)||[])[1]||"").replace(/\s+/g,"")).replace(/[^a-z-]/g,"");
    const title=raw.replace(doiRe,"").slice(0,180);
    return{id:"ref-"+(i+1),n:i+1,raw,doi,year,surname,title,estado:doi?"pronto":"conferir-metadado",perna:"",prova:""};
  });
}
function repararTitulos(t){
  const L=String(t||"").split("\n"),out=[];
  const fim=s=>/[.!?:”"')\]]\s*$/.test(s.trim());
  for(const l of L){
    const m=l.match(/^(#{1,6})\s+(.*)$/);
    if(m){const txt=m[2].trim();let k=out.length-1;while(k>=0&&!out[k].trim())k--;const prev=k>=0?out[k]:"";
      const pt=prev.trim();const isHead=/^#{1,6}\s/.test(pt);
      const prevTexto=pt&&!/^<!--/.test(pt)&&!/^\|/.test(pt)&&!/^(?:\d+[.)]|[-*•])\s/.test(pt);
      const num=/^\d+(?:\.\d+)*\.?\s/.test(txt);
      if(prevTexto&&!fim(pt)&&!num&&(!isHead||true)){out[k]=prev.replace(/\s+$/,"")+" "+txt;out.length=k+1;continue}
    }
    out.push(l);
  }
  return out.map(l=>{const m=l.match(/^#{1,6}\s+(.*)$/);if(!m)return l;const w=m[1].trim().split(/\s+/).length;return(w>12||/[.!?]$/.test(m[1].trim())&&!/^\d+(?:\.\d+)*\.?\s/.test(m[1].trim()))?m[1].trim():l}).join("\n");
}
function juntarAutorAno(t){ // a conversão separa "Schneider et al." de "(2023) [ref]": o autor (e o resto da linha da tabela) volta para junto do ano
  const P=String(t||"").split(/\n\s*\n/);
  for(let i=1;i<P.length;i++){
    if(!/^\s*\(\s*(?:19|20)\d{2}[a-z]?\)\s*\[ref\]/.test(P[i]))continue;
    let k=i-1;while(k>=0&&!P[k].trim())k--;if(k<0)continue;
    const linhas=P[k].trim().split("\n");const ult=linhas.pop().replace(/^\s*\|\s*/,"").replace(/\|/g," ");
    const m=ult.match(/^([A-ZÁÉÍÓÚ][A-Za-zÁ-ú'’-]+(?:\s*&\s*[A-ZÁÉÍÓÚ][A-Za-zÁ-ú'’-]+|\s+et al\.)?)\s*(.*)$/);
    if(!m)continue;
    P[k]=linhas.join("\n");P[i]=m[1]+" "+P[i].replace(/^\s+/,"").trim()+" "+m[2];
  }
  return P.filter(p=>p.trim()).join("\n\n");
}
const partirFrases=txt=>{const out=[];let a=0;for(let i=0;i<txt.length;i++)if(fimDeFrase(txt,i)){out.push(txt.slice(a,i+1).trim());a=i+1}if(a<txt.length)out.push(txt.slice(a).trim());return out.filter(Boolean)};
function segmentoAlvo(frase,raw){ // frase com mais de uma citação: avalia só a oração (entre ";") que contém esta citação
  const cit=(frase.match(/\(\s*(?:[^()]{0,60},\s*)?(?:19|20)\d{2}[a-z]?\)/g)||[]).length;
  if(cit<2)return"";
  const partes=frase.split(/;\s+/);const p=partes.find(x=>x.includes(raw));
  return p&&p.length<frase.length&&p.length>=40?p.trim():"";
}
function janelaSentencas(par,nota,max){ // trecho da fonte sempre em frases inteiras: a de melhor correspondência, com vizinhas enquanto couber
  const fr=partirFrases(par);if(fr.length<=1)return par.trim();
  let bi=0,bs=-1;fr.forEach((f,i)=>{const s=nota(f);if(s>bs){bs=s;bi=i}});
  let a=bi,b=bi,len=fr[bi].length;
  while(true){let moveu=false;
    if(a>0&&len+fr[a-1].length+1<=max){a--;len+=fr[a].length+1;moveu=true}
    if(b<fr.length-1&&len+fr[b+1].length+1<=max){b++;len+=fr[b].length+1;moveu=true}
    if(!moveu)break}
  return fr.slice(a,b+1).join(" ");
}
function parseDocument(text){
  text=juntarAutorAno(repararTitulos(text||""));
  const m=text.match(/\n\s*(?:#{1,4}\s*)?(referências|referencias|references|bibliografia|bibliography)\s*\n/i);
  let body=text,refsBlock="";
  if(m){body=text.slice(0,m.index);refsBlock=text.slice(m.index+m[0].length)}
  else if((text.match(doiRe)||[]).length&&text.length<4000){refsBlock=text;body=""}
  const refs=parseRefs(refsBlock);const occ=[];
  const acha=(sn,ano)=>{let r=refs.find(x=>x.surname===sn&&x.year===ano);if(r)return r;const c=refs.filter(x=>x.year===ano&&new RegExp("\\b"+sn+"\\b").test(norm((x.raw||"").split(/\(\s*(?:19|20)\d{2}/)[0])));return c.length===1?c[0]:null};
  const linhaTabela=(pos,raw)=>{ // citação no início de uma linha de tabela exportada: "Autor (ano) [ref] células…" + parágrafo seguinte com o resto da linha
    const a=body.lastIndexOf("\n\n",pos)+2||0;let b=body.indexOf("\n\n",pos);if(b<0)b=body.length;
    const par=body.slice(a,b);if(!/^\s*[^\n]{0,80}?\(\s*(?:19|20)\d{2}[a-z]?\)\s*\[ref\]/.test(par))return null;
    let resto=par;let c=b+2,nx=body.slice(c,(body.indexOf("\n\n",c)<0?body.length:body.indexOf("\n\n",c)));
    if(nx&&!/\[ref\]/.test(nx)&&!/^\s*(<!--|#)/.test(nx))resto+=" "+nx;
    return resto.replace(/^[^\n]{0,80}?\(\s*(?:19|20)\d{2}[a-z]?\)\s*\[ref\]\s*/,"").replace(/\s+/g," ").trim()};
  const push=(raw,pos,refIds,tipo)=>{const lt=linhaTabela(pos,raw);const o={id:"occ-"+(occ.length+1),raw,tipo,refIds,pos,pagina:pageAt(body,pos),secao:sectionAt(body,pos),frase:lt||sentenceAt(body,pos)};if(lt)o.tabela=true;else{const al=segmentoAlvo(o.frase,raw);if(al)o.alvo=al}occ.push(o)};
  for(const mm of body.matchAll(/\[(\d+(?:\s*[-,–]\s*\d+)*)\]/g)){
    let ids=[];for(const part of mm[1].split(",")){const r=part.trim().match(/^(\d+)\s*[-–]\s*(\d+)$/);if(r){for(let k=+r[1];k<=+r[2];k++)ids.push(k)}else if(/^\d+$/.test(part.trim()))ids.push(+part.trim())}
    push(mm[0],mm.index,ids.map(n=>refs[n-1]?.id).filter(Boolean),"numerica");
    occ[occ.length-1].nums=ids;
  }
  const PART="(?:(?:da|de|do|dos|das|van|von|del|della|di|la|le|el)\\s+)*";
  for(const mm of body.matchAll(new RegExp("\\(("+PART+"[A-ZÁÉÍÓÚ][A-Za-zÁ-ú'’-]+(?:\\s+[A-ZÁÉÍÓÚ][A-Za-zÁ-ú'’-]+)?)(?:\\s+et al\\.)?(?:\\s*(?:&|e|and)\\s*[A-ZÁÉÍÓÚ][A-Za-zÁ-ú'’-]+)?,\\s*((?:19|20)\\d{2})[a-z]?\\)","g"))){
    const sn=norm(mm[1]).replace(/\s+/g,"");const ref=acha(sn,mm[2]);
    push(mm[0],mm.index,ref?[ref.id]:[],"autor-ano");
  }
  for(const mm of body.matchAll(/\b([A-ZÁÉÍÓÚ][A-Za-zÁ-ú'’-]+)(?:\s+et al\.|\s*&\s*[A-ZÁÉÍÓÚ][A-Za-zÁ-ú'’-]+)?\s+\(((?:19|20)\d{2})[a-z]?\)/g)){
    if(body[mm.index-1]==="(")continue;const sn=norm(mm[1]);const ref=acha(sn,mm[2]);
    push(mm[0],mm.index,ref?[ref.id]:[],"autor-ano");
  }
  occ.sort((a,b)=>a.pos-b.pos); // ordem de aparição no texto
  const cited=new Set(occ.flatMap(o=>o.refIds));
  const seen=new Map();const dups=[];
  for(const r of refs){const k=r.doi||norm(r.title).slice(0,80);if(k&&seen.has(k))dups.push({a:seen.get(k),b:r.id,chave:k});else if(k)seen.set(k,r.id)}
  return{refs,occ,orfasCorpo:occ.filter(o=>!o.refIds.length),orfasRefs:refs.filter(r=>!cited.has(r.id)),dups,
    counts:{refs:refs.length,comDoi:refs.filter(r=>r.doi).length,occ:occ.length,citadas:cited.size,orfasCorpo:occ.filter(o=>!o.refIds.length).length,orfasRefs:refs.filter(r=>!cited.has(r.id)).length,dups:dups.length}};
}
function searchLocal(source,query){
  const q=norm(query).trim();if(!q||!source)return[];
  const paras=source.split(/\n\s*\n/);let hits=[];let offset=0;
  paras.forEach((p,i)=>{const start=source.indexOf(p,offset);offset=start+p.length;
    if(norm(p).includes(q))hits.push({pagina:pageAt(source,start+p.length),secao:sectionAt(source,start),paragrafo:i+1,trecho:p.trim().replace(/\s+/g," ").slice(0,420)})});
  return hits;
}
const GLOS={estresse:["stress"],estressante:["stress"],suicidio:["suicide"],suicidios:["suicide"],natal:["christmas"],natalino:["christmas"],natalina:["christmas"],familia:["family","families"],familiar:["family"],religiao:["religio"],religioso:["religio"],religiosos:["religio"],presentes:["gift"],presente:["gift"],dinheiro:["money"],dividas:["debt"],ansiedade:["anxiety"],depressao:["depress"],internacoes:["admission"],emergencias:["emergency"],mortalidade:["mortality"],mortes:["death","mortal"],cardiaca:["cardiac"],satisfacao:["satisfaction"],afeto:["affect"],alcool:["alcohol"],feriado:["holiday"],feriados:["holiday"],risco:["risk"],semana:["week"],participantes:["participants"],adultos:["adults"],estudo:["study"],amostra:["sample"],bem:["well"],estar:["being"],festas:["holiday","festive"],celebrantes:["celebrat"],gastar:["spend"],gastos:["spend"],receber:["receiv"],menor:["lower","less"],maior:["higher","greater","more"],queda:["decrease","decline","lower"],aumento:["increase","higher"],pico:["peak","spike"],jovens:["young"],idosos:["older","elder"],homens:["male","men"],mulheres:["female","women"],satisfeitos:["satisf"],estressados:["stress"]};
function triage(frase,source){
  source=repararTitulos(source||"");
  const stop=new Set("de da do das dos e em a o as os um uma para com por que se ao aos na no nas nos foi foram ser são como mais".split(" "));
  const toks=s=>[...new Set(norm(s).match(/[a-z]{4,}/g)||[])].filter(w=>!stop.has(w));
  const ft=toks(frase);
  const limpa=p=>p.replace(/<!--[\s\S]*?-->/g," ").replace(/!\[[^\]]*\]\([^)]*\)/g," ").replace(/\[?\s*[-–_*]+\s*imagem\s*[-–_*]+\s*\]?/gi," ").replace(/\s+/g," ").trim();
  const mr=[...(source||"").matchAll(/^#{0,4}\s*(?:references|referências|referencias|bibliography|bibliografia|literature cited)\s*$/gim)].pop();const corte=mr&&mr.index>(source||"").length*0.5?mr.index:(source||"").length;
  const rawP=(source||"").slice(0,corte).split(/\n\s*\n/);const paras=[];let run=[];
  const flush=()=>{if(run.length>=4){let cur=[],len=0;for(const q of run){cur.push(q);len+=limpa(q).length+1;if(len>1800){paras.push({txt:cur.join("\n\n"),tab:true,ini:cur[0]});cur=cur.slice(-4);len=cur.reduce((s,x)=>s+limpa(x).length+1,0)}}if(cur.length>4||!paras.length||!paras[paras.length-1].tab)paras.push({txt:cur.join("\n\n"),tab:true,ini:cur[0]})}else run.forEach(q=>{if(limpa(q).length>=30)paras.push({txt:q,ini:q})});run=[]};
  for(const q of rawP){const L=limpa(q).length;if(!L)continue;if(L<160)run.push(q);else{flush();paras.push({txt:q,ini:q})}}flush();
  if(ft.length<3)return{estado:"não localizado",motivo:"A frase do corpo é curta demais (quase só a citação) para localizar o trecho na fonte.",score:0,trecho:"",pagina:"",secao:"",paragrafo:""};
  const nums=s=>(String(s).replace(/\b\d{1,3}(?:[.,\u00a0\u202f ]\d{3})+\b/g,m=>m.replace(/[.,\u00a0\u202f ]/g,"")).replace(/\b(?:19|20)\d{2}\b(?!\s*%)/g," ").match(/\d+(?:[.,]\d+)?/g)||[]).map(x=>x.replace(",","."));
  const fn=[...new Set(nums(frase))];
  const slots=ft.map(w=>[w,...(GLOS[w]||[])]);
  const hit=(pt,alts)=>alts.some(a=>pt.has(a)||(a.length>=5&&[...pt].some(t=>t.startsWith(a.slice(0,5)))));
  let best=null;
  paras.forEach((po,i)=>{const p=po.txt;const full=limpa(p);const pt=new Set(toks(full));
    const tokHit=slots.filter(s=>hit(pt,s)).length/slots.length;
    const pn=new Set(nums(full));const numHit=fn.length?fn.filter(x=>pn.has(x)).length/fn.length:0;
    const score=fn.length?0.5*tokHit+0.5*numHit:tokHit;
    if(!best||score>best.score){const pos=source.indexOf(po.ini)+po.ini.length;
      const nota=f=>{const st=new Set(toks(f));const th=slots.filter(s=>hit(st,s)).length/slots.length;const sn=new Set(nums(f));const nh=fn.length?fn.filter(x=>sn.has(x)).length/fn.length:0;return fn.length?0.5*th+0.5*nh:th};
      best={score,numHit,tokHit,paragrafo:i+1,full,tab:!!po.tab,trecho:po.tab?full:janelaSentencas(full,nota,900),pagina:pageAt(source,pos),secao:sectionAt(source,pos)}}});
  const bn=best?new Set(nums(best.full)):new Set();
  const numOk=fn.every(x=>bn.has(x));
  const neg=s=>/\b(não|nao|sem|nenhum|never|not|no)\b/i.test(norm(s));
  const pop=s=>["celula","animal","rato","crianca","adolescente","adulto","idoso","paciente","estudante"].filter(w=>norm(s).includes(w));
  const fp=pop(frase),bp=best?pop(best.trecho):[];
  let estado,motivo;
  if(!best||best.score<0.18||(fn.length&&best.numHit===0&&best.tokHit<0.3)){estado="não localizado";motivo="Nenhum parágrafo da fonte combina com os termos e os números da frase. Se a frase e a fonte estão em idiomas diferentes, use o executor ou procure o trecho à mão."}
  else if(fn.length&&!numOk&&best.numHit<0.5){estado="consta diferente";motivo="número da frase não bate com o trecho candidato"}
  else if(best.tab&&best.score>=0.6&&fn.length&&numOk){estado="consta parcial";motivo="termos e números da frase aparecem juntos numa tabela cujas colunas a conversão separou; confira o alinhamento entre cada item e seu número"}
  else if(best.score>=0.6&&fn.length&&numOk){estado="consta forte";motivo="termos (inclusive equivalentes em inglês) e todos os números da frase aparecem no mesmo parágrafo"}
  else if(neg(frase)!==neg(best.trecho)&&best.score>=0.35&&!/[a-z]/.test("")&&false){estado="consta diferente";motivo="negação diverge entre frase e trecho"}
  else if(fp.length&&bp.length&&!fp.some(x=>bp.includes(x))){estado="não testou isso";motivo="população da frase difere da população do trecho"}
    else{estado="consta parcial";motivo="correspondência intermediária (termos"+(fn.length?" e números":"")+"); conferir nuance"}
  if(estado==="não localizado")return{estado,motivo,score:best?+best.score.toFixed(2):0,trecho:"",pagina:"",secao:"",paragrafo:""};
  return{estado,motivo,score:+best.score.toFixed(2),trecho:best.trecho,pagina:best.pagina||"",secao:best.secao||"",paragrafo:best.paragrafo||""};
}
function confereFonte(ref,md){ // a fonte anexada é mesmo o artigo da referência? título, DOI, primeiro autor e ano no começo do arquivo
  const txt=String(md||"").replace(/<!--[\s\S]*?-->/g," ");const head=norm(txt.slice(0,6000)).replace(/\s+/g," ");const todo=norm(txt);
  const stop=new Set("de da do das dos e em a o as os um uma para com por que se the of and for with from into that this are was were been their its not".split(" "));
  const sinais=[],faltas=[];let forte=false;
  const doi=(ref.doi||"").toLowerCase().replace(/[.,;]+$/,"");
  if(doi){if(todo.includes(norm(doi))){sinais.push("DOI igual");forte=true}else faltas.push("DOI da referência não aparece no arquivo")}
  const tt=[...new Set(norm(ref.tit||"").match(/[a-z]{4,}/g)||[])].filter(w=>!stop.has(w));
  let tf=0;if(tt.length>=3){tf=tt.filter(w=>head.includes(w)).length/tt.length;if(tf>=0.7){sinais.push("título bate ("+Math.round(tf*100)+"% das palavras)")}else faltas.push("título bate pouco ("+Math.round(tf*100)+"% das palavras)")}
  const sn=norm(ref.sobrenome||"").replace(/\s+/g,"");const temAut=sn&&head.replace(/\s+/g,"").includes(sn);
  if(sn){temAut?sinais.push("primeiro autor presente"):faltas.push("primeiro autor ("+ref.sobrenome+") não aparece no começo")}
  const temAno=ref.ano&&head.includes(String(ref.ano));if(ref.ano){temAno?sinais.push("ano presente"):faltas.push("ano "+ref.ano+" não aparece no começo")}
  let estado;
  if(forte||(tf>=0.7&&temAut))estado="confere";
  else if((tf>=0.5&&(temAut||temAno))||(tf>=0.4&&temAut)||(temAut&&temAno))estado="provável";
  else estado=((tt.length<3&&!doi&&!sn)||head.length<400)?"sem dados":"não confere";
  return{estado,sinais,faltas};
}
// ---------- Reparo do Markdown: palavras coladas, cabeçalhos e rodapés repetidos, hifenização ----------
let DICW=null;
function carregarDic(str){if(!str)return null;DICW=new Map();str.split(" ").forEach((w,i)=>DICW.set(w,i));return DICW}
const MAXPAL=26;const CURTAS=new Set("a i o e of in to is it on at as by an or if we be do no so up my he me us de da do em um ao as os se na no ou vs".split(" "));
function dicPronto(){return !!DICW}
function taxaCola(txt){const T=txt.replace(/<!--[\s\S]*?-->/g," ").replace(/https?:\/\/\S+|\S+@\S+|10\.\d{4,9}\/\S+/g," ").match(/[A-Za-zÀ-ÿ]{3,}/g)||[];if(T.length<30)return 0;return T.filter(x=>x.length>=16).length/T.length}
function segmentar(pieceLower,doc){ // palavras (todas conhecidas) cuja junção é a peça, ou null
  const s=pieceLower,n=s.length,N=DICW.size,lg=Math.log(Math.log(N)+1);
  const custo=w=>{const r=DICW.get(w);const d=doc&&doc.has(w);if(r===undefined&&!d)return Infinity;
    if(w.length<=2&&!CURTAS.has(w))return Infinity;if(w.length===3&&!d&&r>9000)return Infinity;let c=r===undefined?Infinity:Math.log((r+1)*lg+1);if(d)c=Math.min(c,Math.log(60));return c};
  const best=new Array(n+1).fill(Infinity),prev=new Array(n+1).fill(-1);best[0]=0;
  for(let i=1;i<=n;i++)for(let j=Math.max(0,i-MAXPAL);j<i;j++){if(best[j]===Infinity)continue;const c=best[j]+custo(s.slice(j,i));if(c<best[i]){best[i]=c;prev[i]=j}}
  if(best[n]===Infinity)return null;const out=[];let i=n;while(i>0){out.unshift([prev[i],i]);i=prev[i]}return out;
}
function vocabDoc(txt){ // palavras que aparecem bem escritas (e mais de uma vez) no próprio texto: nomes e termos técnicos
  const cont=new Map();for(const m of txt.matchAll(/(?<![A-Za-zÀ-ÿ])[A-Za-zÀ-ÿ]{3,15}(?![A-Za-zÀ-ÿ])/g)){const w=m[0].toLowerCase();cont.set(w,(cont.get(w)||0)+1)}
  const doc=new Map();for(const [w,c] of cont){if(c<2)continue;if(DICW&&DICW.has(w)){continue}
    const sg=DICW?segmentar(w,null):null;if(sg&&sg.length>=2&&sg.every(([a,b])=>(DICW.get(w.slice(a,b))??1e9)<20000))continue; // é cola repetida (ex.: cabeçalho de página), não palavra
    doc.set(w,c)}
  return doc}
function moldura(txt){ // parágrafos curtos repetidos em 3 páginas ou mais (cabeçalho e rodapé de página)
  const P=txt.split(/\n\s*\n/);const chave=p=>norm(p).replace(/[^a-z]/g,"");const pags=new Map();let pg=0,marcas=0;
  P.forEach(p=>{const t=p.trim();const m=t.match(/^<!--\s*p[aá]gina\s+(\d+)\s*-->$/i);if(m){pg=+m[1];marcas++;return}
    if(!t||t.length>120||/^<!--/.test(t))return;const k=chave(t);if(k.length<6)return;if(!pags.has(k))pags.set(k,new Set());pags.get(k).add(pg)});
  if(marcas<3)return{texto:txt,removidos:0};
  let removidos=0;const out=P.filter(p=>{const t=p.trim();if(!t||/^<!--/.test(t)||t.length>120)return true;const k=chave(t);if(k.length>=6&&(pags.get(k)||new Set()).size>=3){removidos++;return false}return true});
  return{texto:out.join("\n\n"),removidos}}
function repararMd(txt,opts){
  opts=opts||{};let t=String(txt||"").normalize("NFC").replace(/^\uFEFF/,"").replace(/\r\n?/g,"\n");const info={separadas:0,moldura:0,hifens:0,pontuacao:0};
  const m=moldura(t);t=m.texto;info.moldura=m.removidos;
  // hifenização de fim de linha
  t=t.replace(/([a-zà-ÿ]{2})-\n([a-zà-ÿ]{2})/g,(x,a,b)=>{info.hifens++;return a+b});
  // pontuação colada: "Fail:A", "Suicide,United", "suicide.The", "Figure2", "LIU1980"
  t=t.replace(/([A-Za-zà-ÿ]{2}):([A-ZÀ-Ý])/g,(x,a,b)=>{info.pontuacao++;return a+": "+b}).replace(/([A-Za-zà-ÿ]{2,}),([A-Za-zÀ-ÿ]{2})/g,(x,a,b)=>{info.pontuacao++;return a+", "+b}).replace(/([a-zà-ÿ]{3})\.([A-ZÀ-Ý][a-zà-ÿ]{2})/g,(x,a,b)=>{info.pontuacao++;return a+". "+b})
   .replace(/\b(Figure|Fig|Table|Tabela|Figura|Quadro)(\d)/g,(x,a,b)=>{info.pontuacao++;return a+" "+b}).replace(/([A-Za-z]{3,})((?:19|20)\d{2})\b/g,(x,a,b)=>{if(/^(?:doi|pmid|pmc)$/i.test(a))return x;info.pontuacao++;return a+" "+b});
  info.cola=+(taxaCola(t)*100).toFixed(1);info.colado=opts.forcar||taxaCola(t)>0.05;
  if(!DICW||!info.colado)return{texto:t,info};
  const doc=vocabDoc(t);
  t=t.split("\n").map(l=>{if(/^<!--/.test(l.trim()))return l;
    return l.replace(/(https?:\/\/\S+|10\.\d{4,9}\/\S+)|[A-Za-zÀ-ÿ]{6,}/g,(tok,url)=>{if(url)return tok;const lo=tok.toLowerCase();if(DICW.has(lo)||doc.has(lo))return tok;
      const sg=segmentar(lo,doc);if(!sg||sg.length<2)return tok;
      const palavras=sg.map(([a,b])=>lo.slice(a,b));
      const rk=w=>CURTAS.has(w)?0:(DICW.get(w)??(doc.has(w)?0:1e9));
      if(palavras.some(w=>w.length===1)&&tok.length<14)return tok;
      if(tok.length<12&&palavras.some(w=>w.length>=3&&rk(w)>=20000))return tok;
      if(palavras.reduce((s,w)=>s+w.length,0)/palavras.length<3.4)return tok;
      const comum=palavras.every(w=>rk(w)<4000);
      if(!(comum||tok.length>=12))return tok;
      info.separadas++;return sg.map(([a,b])=>tok.slice(a,b)).join(" ")})}).join("\n");
  return{texto:t,info}}

function parseCandidates(text){
  text=(text||"").trim();if(!text)return[];let out=[];
  if(/@\w+\s*\{/.test(text)){for(const m of text.matchAll(/@\w+\s*\{[^,]+,([\s\S]*?)\n\}/g)){const b=m[1];const f=k=>(b.match(new RegExp(k+"\\s*=\\s*[{\"]([^}\"]+)","i"))||[])[1]||"";
    out.push({title:f("title"),doi:cleanDoi(f("doi")),year:f("year"),raw:m[0].slice(0,200),perna:"",prova:"",estado:"candidato"})}}
  else if(/^TY\s+-/m.test(text)){for(const b of text.split(/\nER\s+-/)){const f=k=>(b.match(new RegExp("^"+k+"\\s+-\\s+(.+)$","m"))||[])[1]||"";
    if(f("TI")||f("DO"))out.push({title:f("TI"),doi:cleanDoi(f("DO")),year:(f("PY").match(/\d{4}/)||[])[0]||"",raw:b.slice(0,200),perna:"",prova:"",estado:"candidato"})}}
  else if(text.includes(",")&&/titulo|title/i.test(text.split("\n")[0])){const lines=text.split("\n");const head=lines[0].split(",").map(h=>norm(h.trim()));
    for(const l of lines.slice(1)){if(!l.trim())continue;const c=l.split(",");const g=k=>c[head.indexOf(k)]?.trim()||"";
      out.push({title:g("titulo")||g("title"),doi:cleanDoi(g("doi")),year:g("ano")||g("year"),perna:g("perna"),prova:g("prova"),raw:l,estado:"candidato"})}}
  else{for(const b of text.split(/\n\s*\n/)){if(!b.trim())continue;const f=k=>(b.match(new RegExp("^"+k+"\\s*:\\s*(.+)$","im"))||[])[1]||"";
    out.push({title:f("titulo")||f("título")||f("title")||b.split("\n")[0],doi:cleanDoi(f("doi")||((b.match(doiRe)||[])[0]||"")),year:f("ano")||(b.match(/\b(19|20)\d{2}\b/)||[])[0]||"",perna:f("perna"),prova:f("prova"),raw:b.slice(0,300),estado:"candidato"})}}
  return out.map((c,i)=>({id:"cand-"+Date.now()+"-"+i,...c}));
}
const Nucleo={norm,esc,doiRe,cleanDoi,pageAt,sectionAt,parseDocument,parseRefs,searchLocal,triage,parseCandidates};
if(typeof module!=="undefined")module.exports=Nucleo;
if(typeof window!=="undefined")window.Nucleo=Nucleo;
