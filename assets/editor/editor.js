'use strict';
const {themes,backgrounds,before,samples}=payload;
const $=id=>document.getElementById(id);
const clone=o=>JSON.parse(JSON.stringify(o));
const uuid=()=>crypto.randomUUID();
let deck=payload.deck, index=0, selected=null, undo=[], redo=[], dirty=false;
const current=()=>deck.slides[index];
const theme=s=>themes[s.theme||deck.theme];
function node(parent,tag,txt,cls){
  const n=document.createElement(tag);
  if(txt!==undefined)n.textContent=txt;
  if(cls)n.className=cls;
  parent.append(n);
  return n;
}
function button(parent,text,action,disabled=false,cls=''){
  const n=node(parent,'button',text,cls);
  n.disabled=disabled;
  n.onclick=action;
  n.onmousedown=ev=>{
    if(document.activeElement?.matches('textarea,input') && ev.button===0){
      ev.preventDefault();document.activeElement.blur();action(ev);
      n.onclick=null;setTimeout(()=>n.onclick=action,300);
    }
  };
  return n;
}
function download(obj,name){
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([JSON.stringify(obj,null,2)],{type:'application/json'}));
  a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);
}
function pick(accept,callback){
  const file=document.createElement('input');
  file.type='file';file.accept=accept;
  file.onchange=async()=>{try{if(file.files[0])await callback(file.files[0])}catch(e){alert(e.message)}};
  file.click();
}
function snapshot(){return {deck:clone(deck),index}}
function changed(prev){
  modifiedSinceReview=true;
  undo.push(prev);if(undo.length>35)undo.shift();
  redo=[];dirty=true;render();autosave();
}
function edit(fn){const prev=snapshot();fn();changed(prev)}
function restore(from,to){
  if(!from.length)return;
  modifiedSinceReview=true;
  to.push(snapshot());({deck,index}=from.pop());selected=null;dirty=true;render();autosave();
}
function graph(parent,e,t){
  const c=node(parent,'canvas');c.width=e.w*2;c.height=e.h*2;
  const g=c.getContext('2d');g.scale(2,2);
  const [header,...rows]=e.rows;
  const nums=rows.flatMap(r=>r.slice(1).map(Number));
  const bottom=Math.min(0,...nums),top=Math.max(0,...nums);
  const approx=(top-bottom||1)/5,base=10**Math.floor(Math.log10(approx));
  const tick=base*[1,2,2.5,5,10].find(n=>n*base>=approx);
  const min=Math.floor(bottom/tick)*tick,max=Math.ceil(top/tick)*tick||tick;
  const step=(e.w-90)/rows.length, x=i=>70+(i+.5)*step;
  const y=v=>39+(max-v)*(e.h-121)/(max-min||1);
  g.font='16px sans-serif';g.textAlign='center';
  if(e.unit)g.fillText(e.unit,41,17,80);
  for(let i=0;i<=Math.round((max-min)/tick);i++){
    let v=min+tick*i;
    g.fillStyle='#d5dfec';g.fillRect(65,y(v),e.w-85,1);
    g.fillStyle=t.text;g.fillText(+v.toPrecision(4),31,y(v)+5);
  }
  rows.forEach((r,i)=>g.fillText(r[0],x(i),e.h-42,step));
  header.slice(1).forEach((key,j)=>{
    g.strokeStyle=g.fillStyle=e.focus!=null?(j===e.focus?(e.highlight||'#D34F23'):['#47658A','#92ABC3','#688378','#966F45'][j%4]):[t.primary,'#1684CC','#B85D14','#269446'][j%4];
    g.lineWidth=3;g.beginPath();
    const w=step*.7/(header.length-1);
    rows.forEach((r,i)=>{
      const v=y(+r[j+1]);
      if(e.labels??(rows.length<=10)){
        g.save();g.font='bold 18px sans-serif';g.fillStyle=t.text;
        g.fillText(r[j+1],e.kind==='line'?x(i):x(i)-step*.35+(j+.5)*w,v+(+r[j+1]<0?18:-9),e.kind==='line'?step:w+6);
        g.restore();
      }
      if(e.kind==='line'){g.lineTo(x(i),v);g.fillRect(x(i)-3,v-3,6,6)}
      else {
        g.save();
        if(e.highlights?.includes(i))g.fillStyle=e.highlight||'#D34F23';
        g.fillRect(x(i)-step*.35+j*w,v,w-2,y(0)-v);g.restore();
      }
    });
    g.stroke();g.fillText('■ '+key,e.w*(j+0.5)/(header.length-1),e.h-10);
  });
}
function position(n,e){
  Object.assign(n.style,{left:e.x+'px',top:e.y+'px',width:e.w+'px',height:e.h+'px'});
}
function picture(parent,s,t,live=false){
  const wrap=node(parent,'div',undefined,'viewport'),paper=node(wrap,'div',undefined,'paper');
  if(s.cover&&!t.brand)paper.style.backgroundColor=t.primary;
  if(t.brand)paper.style.backgroundImage='url('+backgrounds[deck.theme==='project'?(s.masterLayout||0):(s.cover?0:1)]+')';
  paper.style.backgroundColor=s.background||(s.cover&&!t.brand?t.primary:'white');
  const fit=()=>paper.style.transform='scale('+Math.min(wrap.clientWidth/1280,wrap.clientHeight/720)+')';
  wrap.fit=fit;observer.observe(wrap);fit();
  for(const e of s.elements){
    const n=node(paper,'div',undefined,'el'),title=e.role==='title';
    n.dataset.id=e.id;
    const color=e.color||(title?t.primary:t.text);
    position(n,e);
    Object.assign(n.style,{fontFamily:e.font||t.latin+','+t.font+',serif',fontSize:(e.size||(title?t.title:t.size))+'px',
      color,fontWeight:(e.bold??title)?700:400,textAlign:e.align||'left',lineHeight:e.line||1.15,
      backgroundColor:e.fill||(['rect','ellipse','video'].includes(e.type)?t.surface:'transparent')});
    if(e.type==='ellipse')n.style.borderRadius='50%';
    if(e.type==='rect'){
      const d=Math.min(e.w,e.h);
      if(e.geometry==='round')n.style.borderRadius=Math.min(16,d*.18)+'px';
      if(e.geometry==='pill')n.style.borderRadius=d/2+'px';
      if(e.geometry==='diagonal')n.style.borderRadius=(d/6)+'px 0';
      if(e.geometry==='snip')n.style.clipPath='polygon(0 0,calc(100% - '+d/6+'px) 0,100% '+d/6+'px,100% 100%,0 100%)';
    }
    if(e.type==='image')imageView(n,e);
    else if(e.type==='formula'){
      try{
        const math=mathView(e.omml);
        Object.assign(math.style,{fontFamily:'"'+t.math+'", "STIX Two Math", math, serif',
          fontSize:(e.size||36)+'px',whiteSpace:'nowrap',width:'max-content',flexShrink:0});
        n.style.alignItems=({left:'flex-start',right:'flex-end'})[e.align]||'center';
        n.append(math);
        requestAnimationFrame(()=>{
          if(!math.isConnected)return;
          const ratio=Math.min(1,e.w/Math.max(1,math.scrollWidth),e.h/Math.max(1,math.scrollHeight));
          if(ratio<1)math.style.fontSize=((e.size||36)*ratio)+'px';
          if((e.size||36)*ratio<26)n.title='公式显示偏小，建议放大或拆分';
        });
      }catch(err){n.textContent=e.text+'（仅说明文字）'}
    }else if(e.type==='video'&&e.src){
      const v=node(n,'video');v.poster=e.poster||'';v.src=e.src;v.controls=true;v.preload='none';
      Object.assign(v.style,{width:'100%',height:'100%',objectFit:'contain'});
    }
    else if(e.type==='table'){
      const table=node(n,'table'),style=e.tableStyle||'classic';
      if(style==='soft'){
        const d=Math.min(e.w,e.h);
        Object.assign(n.style,{borderRadius:d*.07+'px',padding:d*.035+'px',boxSizing:'border-box',backgroundColor:t.surface});
      }
      e.rows.forEach((row,i)=>{
        const tr=node(table,'tr');
        tr.style.background=i?(style==='classic'||(style!=='minimal'&&i%2===0)?t.surface:'white'):(style==='minimal'?t.surface:t.primary);
        tr.style.color=i?t.text:style==='minimal'?t.primary:'white';
        if(!i)tr.style.fontWeight='bold';
        row.forEach(cell=>{
          const td=node(tr,'td',cell);
          if(style!=='classic')td.style.border='none';
          if(style==='minimal')td.style.borderBottom='1px solid #CED9EB';
        });
      });
    }else if(e.type==='chart')graph(n,e,t);
    else if(e.type==='arrow'){
      n.style.background=e.color||t.primary;
      n.style.clipPath='polygon(0 43%,85% 43%,85% 0,100% 50%,85% 100%,85% 57%,0 57%)';
    }else node(n,'div',e.text||'');
    if(live&&!s.locked&&!e.readonly){
      n.classList.add('live');
      if(selected===e.id||multi.includes(e.id)){n.classList.add('selected');node(n,'div','','handle')}
      n.onpointerdown=ev=>{
        if(document.fullscreenElement||ev.button!==0||n.isContentEditable)return;
        if(ev.target.tagName==='VIDEO'&&ev.offsetY>e.h-60)return;
        if(!deck.source&&ev.shiftKey&&selected){
          multi=[...new Set([...multi,selected,e.id])];selected=e.id;render();return;
        }
        multi=[];
        if(deck.source){selected=e.id;properties();return}
        const resize=ev.target.classList.contains('handle'),scale=paper.getBoundingClientRect().width/1280;
        const prev=snapshot(),start=clone(e);
        selected=e.id;
        paper.querySelectorAll('.selected').forEach(el=>{el.classList.remove('selected');el.querySelector('.handle')?.remove()});
        n.classList.add('selected');node(n,'div','','handle');properties();
        n.setPointerCapture(ev.pointerId);
        n.onpointermove=m=>{
          const dx=Math.round((m.clientX-ev.clientX)/scale),dy=Math.round((m.clientY-ev.clientY)/scale);
          if(resize){e.w=Math.min(1280-e.x,Math.max(20,start.w+dx));e.h=Math.min(720-e.y,Math.max(10,start.h+dy))}
          else {e.x=Math.max(0,Math.min(1280-e.w,start.x+dx));e.y=Math.max(0,Math.min(720-e.h,start.y+dy))}
          position(n,e);
        };
        n.onpointerup=n.onpointercancel=()=>{n.onpointermove=null;if(JSON.stringify(e)!==JSON.stringify(start))changed(prev)};
      };
      n.ondblclick=()=>{
        if(e.type==='image')replaceImage(e);
        else if($('words')){$('words').focus();$('words').select()}
      };
    }
  }
  connections(paper,s,t);
  return wrap;
}
const observer=new ResizeObserver(entries=>entries.forEach(({target})=>target.fit()));
function detachPhoto(slide,e){
  if(!e.webPhoto)return;
  delete e.webPhoto;
  if(e.id==='main')slide.elements=slide.elements.filter(o=>o.id!=='photo-credit'||o.role!=='credit');
  const caption=slide.elements.find(o=>o.id===e.id.replace(/^picture/,'caption'));
  if(caption?.text)caption.text=caption.text.replace(/^外部实景 · /,'');
}
function replaceImage(e){
  pick('image/jpeg,image/png',file=>{
    const reader=new FileReader();
    reader.onload=()=>edit(()=>{
      const slide=deck.slides.find(s=>s.elements.includes(e));
      if(slide)detachPhoto(slide,e);
      e.src=reader.result;
    });
    reader.readAsDataURL(file);
  });
}
function field(name,value,fn,kind='text',parent=$('props')){
  const row=node(parent,'label',name), options=Array.isArray(kind);
  const el=node(row,options?'select':'input');
  if(options)for(const [v,k] of kind)node(el,'option',k).value=v;
  else el.type=kind;
  el.value=value;
  el.onchange=()=>fn(kind==='number'?Number(el.value):el.value);
  return el;
}
function area(parent,value,fn){
  const el=node(parent,'textarea');el.rows=4;el.value=value;
  el.onchange=()=>fn(el.value);return el;
}
const directions=Object.entries(themes).map(([v,t])=>[v,t.name]);
function properties(){
  const p=$('props'),s=current(),t=theme(s),e=s.elements.find(a=>a.id===selected);
  p.replaceChildren();node(p,'h3','页面设置');
  if(deck.source){
    node(p,'p','旧稿局部文字预览。复杂对象、母版和动画以原文件为准。');
    if(s.omitted.length)node(p,'p','未呈现 '+s.omitted.length+' 个对象');
    if(s.locked)node(p,'p','本页不在修改范围。');
    else if(e&&!e.readonly)area(p,e.text,v=>edit(()=>e.text=v)).id='words';
    else node(p,'p','点击可修改的文字。');
    return;
  }
  button(p,s.locked?'解锁本页':'锁定本页',()=>edit(()=>{s.locked=!s.locked;selected=null}));
  if(s.locked)return;
  field('风格',s.theme||deck.theme,v=>edit(()=>selectStyle(s,v)),directions);
  if(deck.theme==='project')field('母版版式',s.masterLayout||0,v=>edit(()=>s.masterLayout=+v),
    backgrounds.map((_,i)=>[i,'版式 '+(i+1)]));
  transitionFields(s);
  field('底色',s.background||'#ffffff',v=>edit(()=>s.background=v),'color');
  field('版式','',v=>{if(v)edit(()=>layout(s,v))},
    [['','选择重排'],['two','双栏'],['three','三栏'],['stack','纵向'],['grid','两列网格']]);
  button(p,'添加视频',()=>edit(()=>{selected=uuid();s.elements.push({id:selected,type:'video',text:'视频预留',x:64,y:160,w:640,h:360})}));
  button(p,'添加公式',()=>edit(()=>{selected=uuid();s.elements.push({id:selected,type:'formula',text:'x',omml:'<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><m:r><m:t>x</m:t></m:r></m:oMath>',x:64,y:160,w:420,h:100,size:32})}));
  button(p,'添加卡片',()=>edit(()=>{selected=uuid();s.elements.push({id:selected,type:'rect',geometry:'round',role:'item',align:'center',text:'新文字',x:64,y:160,w:300,h:68})}));
  button(p,'添加文字',()=>edit(()=>{selected=uuid();s.elements.push({id:selected,type:'text',x:64,y:160,w:400,h:60,text:'新文字'})}));
  button(p,'添加图片',()=>pick('image/png,image/jpeg',file=>{
    const r=new FileReader();r.onload=()=>edit(()=>{selected=uuid();s.elements.push({id:selected,type:'image',src:r.result,x:64,y:160,w:420,h:280})});r.readAsDataURL(file)
  }));
  if(!e){node(p,'p','点击元素调整属性，拖动右下角改变尺寸。');return}
  node(p,'h3','元素 · '+e.type);selection(p,s,e);editLinks(p,s,e);
  if(e.type==='rect')field('卡片形状',e.geometry||'square',v=>edit(()=>e.geometry=v),
    [['square','直角'],['round','圆角'],['pill','胶囊'],['diagonal','对角圆角'],['snip','切角']]);
  if(e.type==='table')field('表格样式',e.tableStyle||'classic',v=>edit(()=>e.tableStyle=v),
    [['classic','经典'],['soft','圆角底板'],['striped','斑马纹'],['minimal','简线']]);
  if(e.type==='image'){
    cropFields(p,e);
    button(p,'替换图片',()=>replaceImage(e));
    field('适配',e.fit||'contain',v=>edit(()=>e.fit=v),[['contain','完整'],['cover','居中裁剪']]);
  }else if(e.type==='video'){button(p,'嵌入 MP4',()=>movie(e))
  }else if(e.rows){
    node(p,'small','每行一条，列之间用 | 分隔');
    area(p,e.rows.map(r=>r.join('|')).join('\n'),v=>{
      const rows=v.trim().split('\n').map(r=>r.split('|'));
      if(rows.some(r=>r.length!==rows[0].length)||e.type==='chart'&&(rows.length<2||rows[0].length<2||rows.slice(1).some(r=>r.slice(1).some(x=>!x.trim()||!Number.isFinite(+x)))))return alert('请检查列数和数值');
      edit(()=>{
        e.rows=rows;
        if(e.focus>=rows[0].length-1)delete e.focus;
        if(e.highlights)e.highlights=e.highlights.filter(i=>i<rows.length-1);
        if(e.dataId)for(const page of deck.slides)if(!page.locked)
          for(const other of page.elements)if(other.dataId===e.dataId&&other.rows)other.rows=clone(rows);
      });
    });
    if(e.type==='chart'){
      field('数值标签',(e.labels??(e.rows.length<=10))?'on':'off',v=>edit(()=>e.labels=v==='on'),[['on','显示'],['off','隐藏']]);
      field('单位',e.unit||'',v=>edit(()=>e.unit=v));
      field('重点系列',e.focus??-1,v=>edit(()=>{if(+v<0)delete e.focus;else e.focus=+v}),
        [[-1,'各系列'],...e.rows[0].slice(1).map((a,i)=>[i,a])]);
      field('强调色',e.highlight||'#D34F23',v=>edit(()=>e.highlight=v),'color');
    }
    if(e.type==='chart')field('类型',e.kind||'bar',v=>edit(()=>e.kind=v),[['bar','柱形'],['line','折线']]);
  }else if(e.type==='formula')formulaEditor(p,e);
  else if(e.type!=='arrow'){
    area(p,e.text||'',v=>edit(()=>e.text=v)).id='words';
    field('字体',e.font||t.font,v=>edit(()=>e.font=v));
    field('字号',e.size||(e.role==='title'?t.title:t.size),v=>edit(()=>e.size=Math.max(6,Math.min(200,v))),'number');
    field('文字色',e.color||(e.role==='title'?t.primary:t.text),v=>edit(()=>e.color=v),'color');
    field('填充色',e.fill||'#ffffff',v=>edit(()=>e.fill=v),'color');
    field('行距',e.line||1.15,v=>edit(()=>e.line=Math.max(.5,Math.min(4,v))),'number').step=.05;
    field('对齐',e.align||'left',v=>edit(()=>e.align=v),[['left','左'],['center','中'],['right','右']]);
  }
  for(const [k,name] of Object.entries({x:'横坐标',y:'纵坐标',w:'宽度',h:'高度'})){
    field(name,e[k],v=>edit(()=>{
      const max={x:1280-e.w,y:720-e.h,w:1280-e.x,h:720-e.y};
      e[k]=Math.min(max[k],Math.max('xy'.includes(k)?0:1,v));
    }),'number');
  }
  animationFields(p,s,e);
  button(p,'删除元素',()=>edit(()=>{detachPhoto(s,e);if(s.animations)s.animations=s.animations.filter(a=>a.target!==e.id);s.elements=s.elements.filter(a=>a!==e);if(s.links)s.links=s.links.filter(l=>![l.from,l.to].includes(e.id));selected=null;multi=[]}));
}
function layout(s,v){
  const els=s.elements.filter(e=>!['title','subtitle','footer'].includes(e.role));
  const cols={two:2,three:3,stack:1,grid:2}[v],rows=Math.ceil(els.length/cols);
  if(rows>12){alert('元素过多，建议拆页');return}
  els.forEach((e,i)=>Object.assign(e,{x:64+i%cols*1176/cols,y:155+Math.floor(i/cols)*500/rows,w:1176/cols-24,h:500/rows-16}));
  s.layout=v;
}
function zoom(s,t){
  const d=$('modal');d.querySelectorAll('.viewport').forEach(v=>observer.unobserve(v));d.replaceChildren();picture(d,s,t);d.onclick=()=>d.close();d.showModal();
}
function selectStyle(s,key){
  const original=s.theme||deck.theme;
  if(original===key)return;
  for(const e of s.elements){
    if(!e.variants)continue;
    const keys=new Set(Object.values(e.variants).flatMap(v=>Object.keys(v)));
    e.variants[original]=Object.fromEntries([...keys].filter(k=>Object.hasOwn(e,k)).map(k=>[k,e[k]]));
    for(const k of keys)if(['x','y','w','h','size','align','fill','color'].includes(k)){
      if(Object.hasOwn(e.variants[key]||{},k))e[k]=e.variants[key][k];
    }
  }
  s.theme=key;
}
function gallery(){
  const root=node($('app'),'div',undefined,'gallery');
  const defaults=['huayan-classic','huayan-modern','research-engineering'];
  const choices=[...new Set([deck.theme,...defaults])].slice(0,3);
  for(const key of choices){
    const name=themes[key].name;
    const col=node(root,'div');node(col,'h2',name);
    for(const slide of deck.slides){
      const s=clone(slide);selectStyle(s,key);
      picture(col,s,themes[key]).onclick=()=>zoom(s,themes[key]);
    }
    button(col,'保存风格选择',()=>download({theme:key,overrides:{}},'preferences.json'),false,'primary');
  }
}
function go(i){
  if(i<0||i>=deck.slides.length)return;
  index=i;selected=null;multi=[];
  if(document.fullscreenElement){
    const old=document.fullscreenElement,box=picture(document.createDocumentFragment(),current(),theme(current()));
    old.replaceChildren(box.firstChild);old.fit=()=>old.firstChild.style.transform='scale('+Math.min(old.clientWidth/1280,old.clientHeight/720)+')';old.fit();playFrame(old,current());
  }else render();
}
function render(){
  observer.disconnect();
  const app=$('app'),tools=$('tools'),s=current();
  app.replaceChildren();tools.replaceChildren();
  $('msg').textContent=dirty?'有未下载的修改':'';
  if(samples)return gallery();
  button(tools,'撤销',()=>restore(undo,redo),!undo.length);
  button(tools,'重做',()=>restore(redo,undo),!redo.length);
  projectTools(tools);
  button(tools,'导入偏好',()=>pick('.json',async file=>{
    const pref=JSON.parse(await file.text());
    if(!Object.hasOwn(themes,pref.theme))throw Error('未知模板');
    edit(()=>{for(const slide of deck.slides)if(!slide.locked){
      const k=pref.overrides?.[slide.id];selectStyle(slide,Object.hasOwn(themes,k)?k:pref.theme);
    }});
  }));
  button(tools,'保存偏好',()=>download({theme:s.theme||deck.theme,overrides:Object.fromEntries(deck.slides.map(a=>[a.id,a.theme||deck.theme]))},'preferences.json'));
  button(tools,'演示',async()=>{const box=$('stage').firstChild;await box.requestFullscreen();go(index)});
  button(tools,'下载修改稿',()=>{download(deck,'deck.json');dirty=false;$('msg').textContent='请交回 JSON 重新预览确认'},false,'primary');
  const main=node(app,'main'),list=node(main,'aside'),center=node(main,'section'),props=node(main,'article');props.id='props';
  deck.slides.forEach((a,i)=>{
    const b=button(list,'',()=>go(i),false,'thumb'+(i===index?' active':''));
    node(b,'div',(i+1)+(a.locked?' · 已锁定':''));picture(b,a,theme(a));
    b.draggable=!deck.source&&!a.locked;
    b.ondragstart=ev=>ev.dataTransfer.setData('text/plain',String(i));
    b.ondragover=ev=>ev.preventDefault();
    b.ondrop=ev=>{
      ev.preventDefault();if(deck.source)return;const j=Number(ev.dataTransfer.getData('text/plain'));
      if(Number.isInteger(j)&&deck.slides[j]&&!a.locked&&!deck.slides[j].locked)edit(()=>{
        deck.slides.splice(i,0,...deck.slides.splice(j,1));index=i;selected=null;multi=[];
      });
    };
  });
  const nav=node(center,'nav');node(nav,'b',(index+1)+' / '+deck.slides.length+'　');
  for(const copy of [false,true])button(nav,copy?'复制页':'新增页',()=>edit(()=>{
    const a=copy?clone(s):{elements:[],theme:s.theme||deck.theme};
    a.id=uuid();a.locked=false;deck.slides.splice(++index,0,a);selected=null;
  }));
  button(nav,'删除页',()=>edit(()=>{deck.slides.splice(index,1);index=Math.max(0,index-1);selected=null}),s.locked||deck.slides.length===1);
  if(deck.source){
    nav.querySelectorAll('button').forEach(b=>b.remove());
    tools.querySelectorAll('button').forEach(b=>{if(b.textContent.includes('偏好'))b.remove()});
  }
  const old=before?.slides.find(a=>a.id===s.id);
  if(old)button(nav,'查看修改前',()=>zoom(old,themes[old.theme||before.theme]));
  if(old){
    node(center,'p',JSON.stringify(old)===JSON.stringify(s)?'与对照稿一致':'本页有修改，点击「查看修改前」核对');
  }
  const stage=node(center,'div');stage.id='stage';picture(stage,s,theme(s),true);
  const status=node(center,'div',theme(s).name+'　·　'+(s.locked?'页面已锁定':'编辑后下载 JSON，再生成完整预览确认'));status.id='status';
  reportPanel(center,nav,s);
  planningPanel(center);
  if(s.elements.some(e=>e.type==='formula'))node(center,'p','请核对公式的分数线、上下标与单位。浏览器和办公软件的数学字体可能不同。');
  if(!deck.source)node(center,'h3','演讲备注');if(!deck.source)area(center,s.notes||'',v=>edit(()=>s.notes=v)).disabled=!!s.locked;
  if(!modifiedSinceReview)for(const issue of payload.critique.issues.filter(a=>a.page===s.id))
    node(center,'p','内容复核 · '+issue.message);
  properties();list.children[index].scrollIntoView({block:'nearest'});
}
document.onfullscreenchange=()=>{if(!document.fullscreenElement){pendingSteps=[];render()}};
document.addEventListener('click',ev=>{
  if(document.fullscreenElement&&ev.target.tagName!=='VIDEO')advance();
});
document.onkeydown=e=>{
  if(samples||['TEXTAREA','INPUT','SELECT'].includes(e.target.tagName))return;
  if(e.key==='ArrowRight'||(e.key===' '&&document.fullscreenElement)){e.preventDefault();advance()}
  if(e.key==='ArrowLeft')go(index-1);
};
window.onbeforeprint=()=>{for(const s of deck.slides)picture($('print'),s,theme(s))};
window.onafterprint=()=>$('print').replaceChildren();
window.onbeforeunload=e=>{if(dirty){e.preventDefault();e.returnValue=''}};
render();
