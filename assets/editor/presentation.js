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

function planningPanel(center){
  if(modifiedSinceReview){
    node(center,'p','内容已编辑，重新审阅后更新论证与评分。');
    return;
  }
  const {planning:report,outline,issues}=payload.critique;
  const plan=deck.planning, scores=report.scores;
  const panel=node(center,'details');
  node(panel,'summary','内容审阅 · '+report.status+(scores?'　逻辑 '+scores.logic+'　洞察 '+scores.insight:'　暂无评分'));
  const line=(parent,page,text)=>{
    const row=node(parent,'p'),i=deck.slides.findIndex(s=>s.id===page);
    if(i>=0)button(row,'第 '+(i+1)+' 页',()=>go(i));
    node(row,'span',' '+text);
  };
  function section(title){
    const box=node(panel,'details');
    node(box,'summary',title);
    return box;
  }
  const coverage=payload.critique.coverage;
  if(coverage?.external?.length){
    const box=section('外部实景来源 · '+coverage.external.length+' 页');
    for(const slide of deck.slides)for(const e of slide.elements){
      const p=e.webPhoto;
      if(p)line(box,slide.id,[p.title,p.author,p.license,p.page,p.licenseUrl].join(' · '));
    }
  }
  if(coverage?.pages>=4){
    const c=coverage, box=section('配图覆盖 · 正文 '+c.pages+' 页');
    node(box,'p','图解页 '+c.visuals.length+' / 建议 '+c.visualGoal+'　其中独立配图 '+c.images.length+' / 建议 '+c.imageGoal);
    if(c.visuals.length<c.visualGoal||c.images.length<c.imageGoal){
      node(box,'p','优先补充有助理解的场景、结构或对照图。以下为待检查页，保留必要的数据表。');
      for(const id of c.candidates)line(box,id,outline.find(o=>o.page===id)?.title||id);
    }
  }
  if(plan)node(panel,'p',plan.audience+' · '+plan.decision);
  const story=section('连读标题与主线'+(plan?.arc?' · '+plan.arc.pattern:''));
  for(const beat of plan?.arc?.beats||[]){
    const n=plan.nodes.find(item=>item.id===beat.node);
    if(n)line(story,n.page,[beat.stage,beat.bridge,n.text].filter(Boolean).join(' · '));
  }
  for(const route of plan?.routes||[])
    node(story,'p',(plan.selected===route.id?'✓ ':'')+route.thesis+' · '+route.path+' · 缺口 '+route.gap);
  for(const item of outline)line(story,item.page,item.title+'　'+item.transition);
  const gaps=section('逻辑缺口与逐页问题（'+issues.length+'）');
  for(const issue of issues)line(gaps,issue.page,issue.message);
  if(!plan)return;
  const graph=section('论证图 · 前提 → 判断'), evidence=section('证据与反证'), pending=section('待验证与拓展建议');
  const kinds={question:'问题',problem:'难点',solution:'方案',claim:'判断',evidence:'证据',counter:'反证',risk:'风险',mitigation:'应对',action:'行动',test:'验证',hypothesis:'假设',conclusion:'结论'};
  for(const n of plan.nodes){
    const deps=n.needs?.length?n.needs.join(' + ')+' → ':'';
    line(graph,n.page,deps+n.id+' · '+kinds[n.type]+'　'+n.text);
    if(['evidence','counter'].includes(n.type))
      line(evidence,n.page,[n.text,n.source,n.formula,n.metric,n.unit,n.baseline,n.conditions,n.response].filter(Boolean).join(' · '));
    if(['hypothesis','action','test','risk'].includes(n.type))
      line(pending,n.page,[kinds[n.type],n.text,n.conditions,n.criterion].filter(Boolean).join(' · '));
  }
  for(const item of plan.ideas)node(pending,'p','建议 · '+item.idea+'　依据 · '+item.rationale+'　验证 · '+item.test);
  if(!scores)return;
  const r=plan.review, review=section('角色质疑与读者测试 · '+(r.reader==='self'?'自审':'独立审阅'));
  for(const f of r.findings)
    line(review,f.page,[f.role,({open:'未解决',resolved:'已修正',disclosed:'已披露'})[f.status],f.concern,f.rationale,f.fix,f.uncertainty].join(' · '));
  const labels={message:'核心判断',why:'原因',solution:'方案',evidence:'证据',uncertainty:'不确定性',next:'下一步',decision:'决策',
    thesis:'主张',continuity:'连贯',support:'支撑',fit:'问题匹配',rigor:'严谨性',completeness:'完整性',action:'行动',
    problem:'发现问题',value:'潜在价值',alternatives:'备选方案',integration:'技术整合',feasibility:'可行性',audience:'听众价值'};
  for(const [key,value] of Object.entries(r.answers))node(review,'p',labels[key]+' · '+value);
  for(const group of ['logic','insight']){
    const box=section((group==='logic'?'逻辑':'洞察')+'评分依据');
    for(const [key,v] of Object.entries(r[group]))node(box,'p',labels[key]+' '+v.points+' / 100 · '+v.reason);
  }
}
