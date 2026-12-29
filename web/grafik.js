// Arka plandaki dalgalar ve mülakat simgesi sadece çizimdir. Mikrofon kullanılmaz.
function ciz(tuval) {
  if (!tuval) return;
  const top = tuval.classList.contains('dalga');
  const w=top?680:400, h=top?158:188, pi=Math.PI;
  const c=tuval.getContext('2d');
  tuval.width=w*2; tuval.height=h*2;
  c.scale(2,2);
  let seed=32;
  const rand=()=>((seed=seed*16807%2147483647)/2147483647);
  function glow(x,y,r,color) {
    const g=c.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,color); g.addColorStop(1,'transparent');
    c.fillStyle=g; c.fillRect(x-r,y-r,2*r,2*r);
  }
  if(top) {
    const g=c.createLinearGradient(0,0,w,0);
    ['#6366f100','#4d74ff','#9576ff','#577bff','#39cbff','#3a65ff00'].forEach((color,i)=>g.addColorStop(i/5,color));
    c.fillStyle=g;
    for(let l=0;l<42;l++) {
      const a=l/41;
      for(let x=0;x<w;x+=3.55) {
        const t=x/w;
        const y=80+(a-.5)*43+Math.sin(t*10.1+a*3.8)*22+Math.sin(t*14-a*4.3)*20;
        c.globalAlpha=.12+.66*Math.pow(Math.abs(Math.sin(a*pi*1.35+.45)),3);
        c.beginPath(); c.arc(x,y,.5+rand()*.52,0,2*pi); c.fill();
      }
    }
    return;
  }
  c.translate(200,96);
  glow(8,-3,155,'#243f9966');
  glow(-32,-12,90,'#3427bb55');
  for(let i=0;i<195;i++){
    const x=rand()*390-195, y=rand()*182-91;
    c.fillStyle='rgba(147,168,255,'+rand()*.62+')';
    c.beginPath(); c.arc(x,y,rand()*.95,0,2*pi); c.fill();
  }
  for(let j=0;j<3;j++) {
    c.beginPath(); c.ellipse(0,0,111+j*30,32+j*12,-.15,0,2*pi);
    c.strokeStyle='rgba(128,154,255,'+(.23-.046*j)+')'; c.lineWidth=.85; c.stroke();
  }
  for(const [x,y] of [[-121,-8],[107,31],[147,-49],[-91,32],[-62,-61]]) {
    glow(x,y,11,'#7a94ffd9'); c.fillStyle='#d9e3ff'; c.beginPath();c.arc(x,y,1.7,0,2*pi);c.fill();
  }
  const fill=c.createRadialGradient(-15,-22,3,0,0,67);
  ['#171539','#0f2154','#172455','#3e49ab','#7686ff'].forEach((s,i)=>fill.addColorStop([0,.47,.74,.94,1][i],s));
  c.beginPath();c.arc(0,0,65,0,2*pi);c.fillStyle=fill;c.fill();
  c.globalCompositeOperation='lighter';
  glow(-43,12,51,'#7a24df84');glow(38,-27,52,'#126ae692');
  const g=c.createLinearGradient(-68,32,62,-40);
  ['#d497ff','#963fff','#605cff','#287fff','#40eaff'].forEach((s,i)=>g.addColorStop(i/4,s));
  for(let l=0;l<118;l++) {
    const t=l/118;
    c.beginPath();
    for(let k=0;k<=264;k++) {
      const a=pi*k/132;
      const r=55+8*Math.sin(3*a+5*t)+9*Math.sin(2*a-4*t)+6*Math.cos(4*a+t*3);
      const x=r*Math.cos(a)*1.065,y=r*Math.sin(a)*1.025;
      if(k)c.lineTo(x,y);else c.moveTo(x,y);
    }
    c.globalAlpha=.11+.17*(Math.cos(t*5.8)**6);c.lineWidth=.52;c.strokeStyle=g;c.stroke();
  }
  c.globalAlpha=1; c.shadowColor='#82ccff'; c.shadowBlur=14;
  [9,21,32,18,44,29,15,24,9].forEach((v,i)=>{
    c.beginPath(); c.strokeStyle='#e5f6ff';c.lineCap='round';c.lineWidth=4;
    c.moveTo((i-4)*7,-v/2);c.lineTo((i-4)*7,v/2);c.stroke();
  });
}
