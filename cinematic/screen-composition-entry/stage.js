// Private opening study. All visible stage geometry is drawn in WebGL2.
export function openingStage(screen, isReduced=()=>false) {
 const stage=document.createElement('div');stage.className='opening-stage';
 const canvas=document.createElement('canvas');canvas.setAttribute('aria-label','Abstract spatial opening stage');
 const notice=document.createElement('span');notice.className='stage-notice';notice.hidden=true;
 stage.append(canvas,notice);
 if(screen==='02'){
  const title=document.createElement('span');title.className='wordmark';title.textContent='LOREVERSE';stage.append(title);
 }
 let gl=canvas.getContext('webgl2',{alpha:false,antialias:true,preserveDrawingBuffer:true});
 let frame=0,observer,disposed=false,travel=0,start=performance.now(),moving=false,done;
 const reduce=matchMedia('(prefers-reduced-motion: reduce)');
 if(!gl){notice.hidden=false;notice.textContent='WebGL unavailable · stage held';return {stage,dispose(){},enter(fn){fn()}}}
 const shader=(type,src)=>{let s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));return s};
 const program=gl.createProgram();
 gl.attachShader(program,shader(gl.VERTEX_SHADER,`#version 300 es
 precision highp float;
 in vec3 pos;in vec3 color;in vec3 normal;uniform float aspect;uniform float travel;uniform float zoom;
 out vec3 col;out vec3 norm;out vec3 p;
 void main(){float z=pos.z+18.0+travel*5.0;gl_Position=vec4(pos.x*zoom/aspect,pos.y*zoom,0.98*z-0.2,z);
 gl_PointSize=2.0;col=color;norm=normal;p=pos;}`));
 gl.attachShader(program,shader(gl.FRAGMENT_SHADER,`#version 300 es
 precision highp float;in vec3 col;in vec3 norm;in vec3 p;uniform float shade;uniform float fade;
 out vec4 frag;
 void main(){float light=1.0;
 if(shade>0.5){vec3 n=normalize(norm);light=0.24+0.76*max(0.0,dot(n,normalize(vec3(-0.6,0.8,-0.9))));
 light*=0.86+0.14*sin(p.y*28.0+sin(p.x*9.0)*2.0);}
 frag=vec4(col*light*fade,1.0);}`));
 gl.linkProgram(program);if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program));
 const loc=n=>gl.getUniformLocation(program,n);
 const batches=[];
 function batch(vertices,mode,shaded){
  const vao=gl.createVertexArray(),buffer=gl.createBuffer();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(vertices),gl.STATIC_DRAW);
  for(let i=0;i<3;i++){let a=gl.getAttribLocation(program,['pos','color','normal'][i]);
   gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,3,gl.FLOAT,false,36,i*12)}
  batches.push({vao,buffer,count:vertices.length/9,mode,shaded});
 }
 const vertex=(p,c,n=[0,0,1])=>[...p,...c,...n];
 let seed=1841;const rand=()=>{seed=(seed*16807)%2147483647;return (seed-1)/2147483646};
 let stars=[];
 for(let i=0;i<340;i++){let k=.22+rand()*.60;
  stars.push(...vertex([(rand()-.5)*105,(rand()-.5)*40,rand()*28+4],[k*.80,k*.88,k]));}
 batch(stars,gl.POINTS,0);
 let lines=[];
 const line=(a,b,c)=>lines.push(...vertex(a,c),...vertex(b,c));
 if(screen==='01'){
  for(let i=0;i<100;i++){let x=-11+i*.22;
   let k=Math.sin(Math.PI*(i+.5)/100)*.8;
   line([x,-.6,4],[x+.22,-.6,4],[k,k*.65,k*.24]);}
 }else{
  const colors=[[.11,.74,.81],[.89,.58,.20],[.30,.55,.78]];
  let tris=[];
  for(let j=0;j<3;j++){
   const cx=[-7.1,0,7.1][j],cy=[-.7,.6,-.7][j],cz=[6,3,7][j],rad=[1.9,2.35,1.9][j],c=colors[j];
   const sphere=(u,v)=>{let n=[Math.cos(v)*Math.cos(u),Math.sin(v),Math.cos(v)*Math.sin(u)];
    return vertex([cx+rad*n[0],cy+rad*n[1],cz+rad*n[2]],c,n)};
   for(let a=0;a<48;a++)for(let b=0;b<24;b++){
    let u=a*2*Math.PI/48,U=(a+1)*2*Math.PI/48,v=-Math.PI/2+b*Math.PI/24,V=v+Math.PI/24;
    tris.push(...sphere(u,v),...sphere(U,v),...sphere(U,V),...sphere(u,v),...sphere(U,V),...sphere(u,V));
   }
   for(let i=0;i<128;i++){let a=i*2*Math.PI/128,b=(i+1)*2*Math.PI/128;
    const ring=t=>[cx+rad*1.45*Math.cos(t),cy+rad*.28*Math.sin(t)-.6,cz+rad*.78*Math.sin(t)];
    line(ring(a),ring(b),c);
   }
  }
  batch(tris,gl.TRIANGLES,1);
 }
 batch(lines,gl.LINES,0);
 gl.enable(gl.DEPTH_TEST);
 let draws=0;
 canvas.stageEvidence=()=>{
  const pixels=new Uint8Array(canvas.width*canvas.height*4);
  gl.readPixels(0,0,canvas.width,canvas.height,gl.RGBA,gl.UNSIGNED_BYTE,pixels);
  let lit=0;for(let i=0;i<pixels.length;i+=4)if(pixels[i]>15||pixels[i+1]>18||pixels[i+2]>26)lit++;
  return {drawCalls:draws,litPixels:lit,glError:gl.getError(),travel};
 };
 function draw(t){
  if(disposed)return;
  let dpr=Math.min(devicePixelRatio||1,1.5),w=Math.max(1,Math.round(canvas.clientWidth*dpr)),h=Math.max(1,Math.round(canvas.clientHeight*dpr));
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
  gl.viewport(0,0,w,h);gl.clearColor(.0196,.0314,.0667,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.useProgram(program);gl.uniform1f(loc('aspect'),w/h);gl.uniform1f(loc('travel'),travel);gl.uniform1f(loc('zoom'),screen==='03'?1.45:3.2);
  let fade=(reduce.matches||isReduced())?1:Math.min(1,(t-start)/900);
  gl.uniform1f(loc('fade'),Math.max(.06,fade));
  draws=0;for(let b of batches){gl.bindVertexArray(b.vao);gl.uniform1f(loc('shade'),b.shaded);gl.drawArrays(b.mode,0,b.count);draws++}
  if(moving){travel=Math.min(1,(t-start)/2800);if(travel>=1){moving=false;done?.();return}}
  if(moving||fade<1)frame=requestAnimationFrame(draw);
 }
 observer=new ResizeObserver(()=>{cancelAnimationFrame(frame);frame=requestAnimationFrame(draw)});observer.observe(canvas);
 frame=requestAnimationFrame(draw);
 return {stage,enter(fn){if(reduce.matches||isReduced()){fn();return}done=fn;moving=true;start=performance.now();cancelAnimationFrame(frame);frame=requestAnimationFrame(draw)},
 dispose(){disposed=true;cancelAnimationFrame(frame);observer.disconnect();for(let b of batches){gl.deleteBuffer(b.buffer);gl.deleteVertexArray(b.vao)}gl.deleteProgram(program)}};
}
