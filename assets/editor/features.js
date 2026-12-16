function connections(paper,s,t){
  const nodes=new Map(s.elements.map(e=>[e.id,e]));
  for(const l of s.links||[]){
    const a=nodes.get(l.from),b=nodes.get(l.to);
    if(!a||!b)continue;
    let x=a.x+a.w/2,y=a.y+a.h/2,u=b.x+b.w/2,v=b.y+b.h/2,pts;
    if(l.viaY!=null){
      const z=l.viaY;
      pts=[[x,y+a.h/2*(z>y?1:-1)],[x,z],[u,z],[u,v+b.h/2*(z>v?1:-1)]];
    }else if(Math.abs(x-u)>=(a.w+b.w)/2){
      const sign=u>x?1:-1;x+=sign*a.w/2;u-=sign*b.w/2;
      const m=(x+u)/2;
      pts=y===v?[[x,y],[u,v]]:[[x,y],[m,y],[m,v],[u,v]];
    }else{
      const sign=v>y?1:-1;y+=sign*a.h/2;v-=sign*b.h/2;
      const m=(y+v)/2;
      pts=x===u?[[x,y],[u,v]]:[[x,y],[x,m],[u,m],[u,v]];
    }
    const ink=l.color||t.primary;
    pts.slice(1).forEach(([x2,y2],i)=>{
      const [x1,y1]=pts[i],angle=Math.atan2(y2-y1,x2-x1);
      const n=node(paper,'div');
      Object.assign(n.style,{pointerEvents:'none',position:'absolute',left:x1+'px',top:(y1-1.6)+'px',
        width:Math.hypot(x2-x1,y2-y1)+'px',height:'3.2px',backgroundColor:ink,
        transformOrigin:'left center',transform:'rotate('+angle+'rad)'});
      if(i===pts.length-2){
        const tip=node(n,'div');
        Object.assign(tip.style,{position:'absolute',right:'0',top:'-5px',borderLeft:'14px solid '+ink,
          borderTop:'7px solid transparent',borderBottom:'7px solid transparent'});
      }
    });
    if(l.label){
      const n=node(paper,'div',l.label,'el');
      const [a1,a2]=pts[0],[b1,b2]=pts.at(-1);
      position(n,{x:l.x??((a1+b1)/2-70+(a2===b2?0:79)),y:l.y??((l.viaY??(a2+b2)/2)-34),w:l.w||140,h:30});
      Object.assign(n.style,{textAlign:'center',color:l.color||'#36547A',fontSize:'17px',fontFamily:t.font,pointerEvents:'none'});
    }
  }
}

// Map supported OMML nodes to native browser MathML. Never insert user markup into HTML.
function mathView(xml){
  const doc=new DOMParser().parseFromString(xml,'application/xml');
  const root=doc.documentElement;
  if(root.localName!=='oMath'||root.namespaceURI!=='http://schemas.openxmlformats.org/officeDocument/2006/math')throw Error('需要有效的 m:oMath');
  function m(tag,...children){
    const out=document.createElementNS('http://www.w3.org/1998/Math/MathML',tag);
    out.append(...children);return out;
  }
  function convert(n){
    const kids=[...n.children].filter(k=>!k.localName.endsWith('Pr'));
    const part=key=>kids.find(k=>k.localName===key);
    const child=k=>convert(part(k));
    const option=(key,fallback)=>partProp()?.getElementsByTagNameNS(root.namespaceURI,key)[0]?.getAttributeNS(root.namespaceURI,'val')??fallback;
    function partProp(){return [...n.children].find(k=>k.localName===n.localName+'Pr')}
    switch(n.localName){
      case 't':{
        const tokens=n.textContent.match(/[0-9]+(?:\.[0-9]+)?|[A-Za-z]+|\s+|./gu)||[];
        return m('mrow',...tokens.map(v=>{
          if(/^\d/.test(v))return m('mn',v);
          if(/^[a-zA-Zα-ωΑ-Ω]$/u.test(v))return m('mi',v);
          if(/^[+\-=×÷≤≥≈<>−±·∈∂∞,()\[\]]$/.test(v))return m('mo',v==='-'?'−':v);
          return m('mtext',v);
        }));
      }
      case 'nary':{
        const op=m('mo',option('chr','∫'));
        const low=part('sub')?.textContent&&option('subHide','0')!=='1';
        const high=part('sup')?.textContent&&option('supHide','0')!=='1';
        const limits=option('limLoc','undOvr')==='undOvr';
        const expr=low&&high?m(limits?'munderover':'msubsup',op,child('sub'),child('sup')):
          low?m(limits?'munder':'msub',op,child('sub')):high?m(limits?'mover':'msup',op,child('sup')):op;
        return m('mrow',expr,child('e'));
      }
      case 'acc':return m('mover',child('e'),m('mo',option('chr','̂')));
      case 'bar':return m(option('pos','top')==='bot'?'munder':'mover',child('e'),m('mo','¯'));
      case 'eqArr':return m('mtable',...kids.map(k=>m('mtr',m('mtd',convert(k)))));
      case 'limLow':return m('munder',child('e'),child('lim'));
      case 'limUpp':return m('mover',child('e'),child('lim'));
      case 'func':case 'fName':case 'lim':return m('mrow',...kids.map(convert));
      case 'f':return m('mfrac',child('num'),child('den'));
      case 'rad':return part('deg')?.textContent?m('mroot',child('e'),child('deg')):m('msqrt',child('e'));
      case 'sSub':return m('msub',child('e'),child('sub'));
      case 'sSup':return m('msup',child('e'),child('sup'));
      case 'sSubSup':return m('msubsup',child('e'),child('sub'),child('sup'));
      case 'm':return m('mtable',...kids.map(convert));
      case 'mr':return m('mtr',...kids.map(k=>m('mtd',convert(k))));
      case 'd':{
        const delim=(key,fallback)=>n.getElementsByTagNameNS(root.namespaceURI,key)[0]?.getAttributeNS(root.namespaceURI,'val')??fallback;
        return m('mrow',m('mo',delim('begChr','(')),...kids.map(convert),m('mo',delim('endChr',')')));
      }
      case 'oMath':case 'num':case 'den':case 'e':case 'sub':case 'sup':case 'deg':case 'r':
        return m('mrow',...kids.map(convert));
      default:throw Error('暂不支持 '+n.localName);
    }
  }
  const math=m('math',convert(root));
  math.setAttribute('display','block');
  return math;
}
function formulaEditor(p,e){
  field('公式字号',e.size||36,v=>edit(()=>e.size=Math.max(6,Math.min(200,+v||36))),'number');
  field('公式颜色',e.color||theme(current()).text,v=>edit(()=>e.color=v),'color');
  node(p,'small','编辑公式文字或展开 OMML 修改结构');
  try{
    mathView(e.omml);
    const doc=new DOMParser().parseFromString(e.omml,'application/xml');
    const parts=[...doc.getElementsByTagNameNS(doc.documentElement.namespaceURI,'t')];
    parts.forEach((n,i)=>field('符号 '+(i+1),n.textContent,v=>edit(()=>{
      n.textContent=v;e.omml=new XMLSerializer().serializeToString(doc);e.text=doc.documentElement.textContent;
    })));
  }catch(err){node(p,'p',err.message)}
  const d=node(p,'details');node(d,'summary','编辑 OMML');
  area(d,e.omml,v=>{
    try{const view=mathView(v);edit(()=>{e.omml=v;e.text=view.textContent})}catch(err){alert(err.message)}
  });
}
function movie(e){
  pick('video/mp4',async file=>{
    const f=new FileReader();
    f.onload=()=>{
      const v=document.createElement('video');v.muted=true;v.preload='auto';
      v.onloadeddata=()=>{
        const c=document.createElement('canvas');c.width=v.videoWidth;c.height=v.videoHeight;
        c.getContext('2d').drawImage(v,0,0);
        edit(()=>{e.src=f.result;e.poster=c.toDataURL();e.ratio=c.width/c.height});
      };
      v.onerror=()=>alert('浏览器无法读取该视频，请检查编码。');v.src=f.result;
    };
    f.readAsDataURL(file);
  });
}
function cropFields(p,e){
  for(const [k,name,opp] of [['left','左','right'],['right','右','left'],['top','上','bottom'],['bottom','下','top']]){
    field('裁'+name+' %',Math.round((e.crop?.[k]||0)*100),v=>edit(()=>{
      e.crop??={};e.crop[k]=Math.min(.98-(e.crop[opp]||0),Math.max(0,v/100));
    }),'number');
  }
  button(p,'清除裁剪',()=>edit(()=>delete e.crop));
}
function imageView(n,e){
  const img=node(n,'img');img.src=e.src;img.style.objectFit=e.fit||'contain';
  if(!e.crop)return;
  img.onload=()=>{
    const {left=0,right=0,top=0,bottom=0}=e.crop;
    const iw=img.naturalWidth,ih=img.naturalHeight,cw=iw*(1-left-right),ch=ih*(1-top-bottom);
    const scale=(e.fit==='cover'?Math.max:Math.min)(e.w/cw,e.h/ch);
    Object.assign(img.style,{position:'absolute',width:iw*scale+'px',height:ih*scale+'px',
      left:((e.w-cw*scale)/2-left*iw*scale)+'px',top:((e.h-ch*scale)/2-top*ih*scale)+'px',
      clipPath:'inset('+[top,right,bottom,left].map(x=>(x*100)+'%').join(' ')+')'});
  };
}
let multi=[],syncFile=null,queue=Promise.resolve();
function selection(p,s,e){
  const ids=[...new Set([...multi,e.id])],items=ids.map(id=>s.elements.find(o=>o.id===id)).filter(Boolean);
  if(items.length<2){node(p,'small','按住 Shift 点击其他对象以对齐或连接');return}
  node(p,'h3','选中 '+items.length+' 项');
  for(const [name,axis,dim,rate] of [['左','x','w',0],['水平居中','x','w',.5],['右','x','w',1],['顶','y','h',0],['垂直居中','y','h',.5],['底','y','h',1]]){
    button(p,name,()=>edit(()=>{
      const limit=axis==='x'?1280:720;
      const span=Math.max(...items.map(a=>a[dim]));
      const pivot=Math.max(span*rate,Math.min(limit-span*(1-rate),items[0][axis]+items[0][dim]*rate));
      for(const a of items)a[axis]=pivot-a[dim]*rate;
    }));
  }
  if(items.length===2)button(p,'连接首项到次项',()=>edit(()=>{
    s.links??=[];s.links.push({from:items[0].id,to:items[1].id});multi=[];
  }));
}
function editLinks(p,s,e){
  for(const l of s.links||[])if([l.from,l.to].includes(e.id)){
    node(p,'h3',l.from+' → '+l.to);
    field('关系',l.label||'',v=>edit(()=>l.label=v));
    field('折返高度',l.viaY??'',v=>edit(()=>{if(!v)delete l.viaY;else l.viaY=Math.max(15,Math.min(705,v))}),'number');
    button(p,'反向',()=>edit(()=>{[l.from,l.to]=[l.to,l.from]}));
    button(p,'移除连线',()=>edit(()=>s.links=s.links.filter(a=>a!==l)));
  }
}
function autosave(){
  if(!syncFile)return;
  const file=syncFile,data=JSON.stringify(deck);
  queue=queue.then(async()=>{
    const out=await file.createWritable();await out.write(data);await out.close();
    if(syncFile===file&&JSON.stringify(deck)===data){dirty=false;$('msg').textContent='已同步草稿'}
  }).catch(err=>{syncFile=null;alert('同步失败，请下载修改稿。'+err.message)});
}
function projectTools(tools){
  button(tools,'打开草稿',()=>pick('.json',async file=>{
    const d=JSON.parse(await file.text());
    if(!Array.isArray(d.slides)||!d.slides.length||!Object.hasOwn(themes,d.theme)||d.source!==deck.source||
        d.slides.some(s=>!Array.isArray(s.elements)||!Object.hasOwn(themes,s.theme||d.theme)))throw Error('无效项目');
    for(const s of deck.slides.filter(a=>a.locked)){
      const next=d.slides.find(a=>a.id===s.id);
      if(JSON.stringify(s)!==JSON.stringify(next)||(s.theme||deck.theme)!==(next?.theme||d.theme))throw Error('锁定页存在差异 '+s.id);
    }
    syncFile=null;edit(()=>{deck=d;index=0;selected=null;multi=[]});
  }));
  if(window.showSaveFilePicker)button(tools,syncFile?'停止同步':'同步到本地',async()=>{
    if(syncFile){syncFile=null;render();return}
    try{syncFile=await showSaveFilePicker({suggestedName:'draft.json',types:[{description:'JSON',accept:{'application/json':['.json']}}]});render();autosave()}
    catch(err){if(err.name!=='AbortError')alert(err.message)}
  });
}
