// A small, pixel-aligned landscape, redrawn for each viewport and theme.
function landscape(){
  const c=document.querySelector('canvas'),day=document.body.classList.contains('day')
  const w=c.width=Math.round(c.clientWidth/3),h=c.height=84
  const ctx=c.getContext('2d')
  let seed=367
  const random=()=> (seed=seed*16807%2147483647)/2147483647
  function rect(x,y,a,b,color){
    ctx.fillStyle=color
    ctx.fillRect(Math.floor(x),Math.floor(y),a,b)
  }
  const sky=day?'#c6edff':'#161932'
  rect(0,0,w,h,sky)
  if(!day)for(let i=0;i<w*.35;i++){
    const x=random()*w,y=random()*57
    if(y>8&&x>w*.24&&x<w*.76)continue
    rect(x,y,1,1,i%3?'#8998bd':'#ffedbc')
    if(i%13===0){rect(x-1,y,3,1,'#becdfc');rect(x,y-1,1,3,'#e7f1ff')}
  }
  function disk(x,y,r,color){
    for(let i=-r;i<=r;i++){
      const a=Math.round(Math.sqrt(r*r-i*i))
      rect(x-a,y+i,2*a+1,1,color)
    }
  }
  disk(w*.856,14,8,day?'#ffbd45':'#fff0c4')
  if(!day)disk(w*.856+4,11,7,sky)
  for(const [x,y] of [[.08,15],[.19,32],[.91,25],[.73,9]]){
    if(w<200 && y>16)continue; if(day && x>.8)continue; for(let i=0;i<4;i++)rect(w*x-i*3,y+i*2,8+i*7,2,day?'#ffffff':i===3?'#353d60':'#41496d')
  }
  const colors=day?['#8fbcd4','#659eaa','#398b83','#207566','#11544c']:['#343d68','#293458','#1c414e','#103b3e','#082a2b']
  const edge=x=>Math.abs(x/w-.5)*2
  for(let layer=0;layer<4;layer++){
    let noise=0
    for(let x=0;x<w;x++){
      noise=noise*.89+random()*3-1.5
      const y=62+layer*3-edge(x)*(30-layer*3+Math.sin(x*.093+layer*3)*6+noise)
      rect(x,y,1,h,colors[layer])
    }
  }
  const water=day?'#68c4cf':'#305470'
  rect(0,65,w,19,water)
  for(let i=0;i<120;i++)rect(random()*w,65+random()*19,1+Math.floor(random()*9),1,day?'#93dae1':'#436682')
  function pine(x,y,size,color){
    rect(x-1,y-size,2,size,color)
    for(let j=0;j<3;j++)for(let i=0;i<size*.4;i++){
      const a=Math.floor(i*.4)
      rect(x-a,y-size+j*size*.24+i,2*a+1,1,color)
    }
  }
  for(let k=0;k<2;k++)for(let x=0;x<w;x++){
    let y=71+k*9-edge(x)*11+Math.sin(x*.07)*2
    y+=Math.max(0,.46+k*.17-edge(x))*105; if(y>=h)continue
    rect(x,y,1,h,colors[3+k])
    if(edge(x)>.46+k*.17 && random()<.14)pine(x,y,Math.floor(5+random()*edge(x)*(k?39:22)),colors[3+k])
  }
  for(let x=-35;x<=35;x++){
    const y=73+Math.round(x*x/105+random())
    rect(w/2+x,y,1,12,colors[4])
    rect(w/2+x,y,1,1,'#369678')
  }
  const sprite=['      gg   ','   gggg    ','     g     ','  ggggggg  ',' gwwwwwwwg ','gwwbwwwbwwg','gwwbwwwbwwg',' gwwwwwwwg ','  ggggggg  ','   w   w   ']
  sprite.forEach((line,y)=>[...line].forEach((ch,x)=>{
    if(ch!==' ')rect(w/2-5+x,63+y,1,1,{g:'#15c692',w:'#ffffe5',b:'#092930'}[ch])
  }))
}
window.addEventListener('resize',landscape)

