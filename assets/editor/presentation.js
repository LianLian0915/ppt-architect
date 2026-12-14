let pendingSteps=[], modifiedSinceReview=false;
function transitionFields(s){
  field('换页效果',s.transitionEffect?.effect||'',value=>edit(()=>{
    if(value)s.transitionEffect={effect:value,speed:s.transitionEffect?.speed||'med'};
    else delete s.transitionEffect;
  }),[['','无'],['fade','淡入'],['push','左推'],['wipe','向左擦除']]);
  if(s.transitionEffect)field('换页速度',s.transitionEffect.speed||'med',v=>edit(()=>s.transitionEffect.speed=v),
    [['slow','慢'],['med','中'],['fast','快']]);
}
function animationFields(p,s,e){
  if(e.type==='video')return;
  const steps=s.animations||[],at=steps.findIndex(a=>a.target===e.id);
  field('入场效果',steps[at]?.effect||'',value=>edit(()=>{
    if(!value){steps.splice(at,1);return}
    if(at>=0)steps[at].effect=value;
    else (s.animations??=[]).push({target:e.id,effect:value});
  }),[['','无'],['appear','出现'],['fade','淡入'],['wipe','擦除']]);
  if(at<0)return;
  if(steps[at].effect!=='appear'){
    field('时长 ms',steps[at].duration||450,v=>edit(()=>steps[at].duration=Math.max(100,Math.min(5000,Math.round(v)))),'number');
  }
  node(p,'small','第 '+(at+1)+' 步，共 '+steps.length+' 步');
  for(const [text,delta] of [['提前',-1],['推后',1]]){
    button(p,text,()=>edit(()=>steps.splice(at+delta,0,...steps.splice(at,1))),!steps[at+delta]);
  }
}
function playFrame(box,s,auto=false){
  const settings=s.originalMotion||s;
  const paper=box.firstChild;
  const elements=[...paper.querySelectorAll('[data-id]')];
  paper.getAnimations({subtree:true}).forEach(a=>a.cancel());
  elements.forEach(n=>n.style.visibility='');
  const transition=settings.transitionEffect;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const duration=reduced?0:({slow:900,med:550,fast:280}[transition?.speed]||550);
  let delay=0;
  if(transition){
    const from={fade:{opacity:0},push:{translate:'100% 0'},wipe:{clipPath:'inset(0 0 0 100%)'}}[transition.effect];
    paper.animate([from,{opacity:1,translate:'0 0',clipPath:'inset(0)'}],{duration,easing:'ease-out'});
    delay=duration;
  }
  pendingSteps=[];
  for(const step of settings.animations||[]){
    const n=elements.find(o=>o.dataset.id===step.target);
    if(!n)continue;
    const time=reduced||step.effect==='appear'?1:step.duration||450;
    const show=wait=>{
      n.style.visibility='visible';
      const first=step.effect==='wipe'?{clipPath:'inset(0 100% 0 0)'}:{opacity:0};
      n.animate([first,{opacity:1,clipPath:'inset(0)'}],{delay:wait,duration:time,fill:'backwards',easing:'ease-out'});
    };
    if(auto){show(delay);delay+=time+180}
    else {n.style.visibility='hidden';pendingSteps.push(()=>show(0))}
  }
}
function advance(){
  if(document.fullscreenElement&&pendingSteps.length)pendingSteps.shift()();
  else go(index+1);
}
function reportPanel(center,nav,s){
  const motion=s.originalMotion||s;
  button(nav,'预览动效',()=>playFrame($('stage').firstChild,s,true));
  if(motion.animations?.length)node(center,'small','入场顺序 · '+motion.animations.map(a=>a.target).join(' → '));
  for(const warning of motion.warnings||[])node(center,'p',warning);
  const design=payload.design;
  if(modifiedSinceReview){node(center,'small','修改后重新生成预览可更新一致性评分');return}
  if(design.reason){node(center,'small',design.reason);return}
  const page=design.pages.find(o=>o.page===s.id);
  if(!page)return;
  const panel=node(center,'details');
  node(panel,'summary','设计一致性　全稿 '+design.score+' / 100　·　本页 '+page.score+' / 100');
  if(!page.findings.length)node(panel,'p','受检项未发现偏差。仍需核对图像、动画与内容。');
  for(const item of page.findings){
    const text=item.element+' · '+item.rule+' −'+item.points+'　当前 '+item.actual+'　参考 '+item.expected;
    button(panel,text,()=>{
      const el=[...$('stage').querySelectorAll('[data-id]')].find(o=>o.dataset.id===item.element);
      el?.animate([{outline:'5px solid #D34F23'},{outline:'2px solid #225C99'}],{duration:900,iterations:2});
      el?.scrollIntoView({block:'nearest'});
      selected=item.element;multi=[];properties();
    });
  }
}
