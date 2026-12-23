/* Fondos al óleo en movimiento: seda que baja en diagonal, nubes que pasan ante la luna y hojas que caen.
   Un solo lienzo WebGL a 30 cuadros; si no se puede (o se pide menos movimiento) quedan las pinturas fijas. */
(function(){
  var caja=document.getElementById('tapiz'),RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fijas={v:caja.querySelector('.v'),o:caja.querySelector('.o'),c:caja.querySelector('.c')},meta='v',vivo=false;
  function fija(){for(var n in fijas)fijas[n].classList.toggle('on',n===meta);fijas[meta].classList.add('img')}
  window.fondo=function(k){meta=k;if(!vivo)fija();else pide(k)};
  fija();
  function reposo(){vivo=false;if(cv)cv.classList.remove('va');fija()}
  var cv=null,gl=null;
  if(RM){return}
  cv=document.createElement('canvas');caja.appendChild(cv);
  try{gl=cv.getContext('webgl',{alpha:false,antialias:false,powerPreference:'low-power'})}catch(e){}
  if(!gl){cv.remove();cv=null;return}
  var CAB='precision highp float;varying vec2 p;uniform float t,al;uniform vec2 tam;'+
    'vec2 cubre(){float A=1000./1780.,a=tam.x/tam.y;return a>A?vec2(p.x,.5+(p.y-.5)*A/a):vec2(.5+(p.x-.5)*a/A,p.y);}';
  var VS='attribute vec2 a;varying vec2 p;void main(){p=vec2(a.x,1.-a.y);gl_Position=vec4(a*2.-1.,0,1);}';
  var FS={
  v:'uniform sampler2D A;void main(){vec2 u=cubre(),q=vec2(u.x,u.y*1.78),d=q-vec2(-.12,-.34);float r=length(d),h=atan(d.x,d.y);vec2 e=d/r,n=vec2(-e.y,e.x);'+
    /* las ondas viajan a lo largo del pliegue, desde el nudo hacia abajo a la derecha */
    'float a1=r*8.5-t*.95+h*6.+.7*sin(h*9.+t*.13),a2=r*14.-t*1.35-h*10.+1.7,a3=r*4.6-t*.55+h*15.;float k=smoothstep(.15,1.1,r);'+
    'vec2 s=q-n*(.0125*sin(a1)+.0055*sin(a2))*k-e*.006*sin(a3)*k;vec3 c=texture2D(A,vec2(clamp(s.x,.002,.998),clamp(s.y/1.78,.002,.998))).rgb;'+
    'float b=.60*cos(a1)+.28*cos(a2)+.30*sin(a3);c*=1.+.17*b*k;c+=vec3(.10,.018,.012)*pow(max(0.,.5+.5*sin(a3+.6*sin(a1))),6.)*dot(c,vec3(1.6,.5,.5));gl_FragColor=vec4(c,al);}',
  c:'uniform sampler2D A,B;float az(vec2 i){return fract(sin(dot(i,vec2(127.1,311.7)))*43758.5453);}'+
    'void main(){vec2 u=cubre();u.y-=.8*max(0.,.5-.5*(1000./1780.)*tam.y/tam.x);vec2 q=vec2(u.x,u.y*1.78),m=vec2(.735,.30);float d=distance(q,m);'+
    'vec2 w=vec2(sin(q.y*7.+t*.11)+.6*sin(q.x*9.-t*.09),sin(q.x*6.+t*.10)+.6*sin(q.y*11.+t*.07))*.0065;'+
    'vec3 c=texture2D(A,vec2(fract((q.x+w.x-t*.013)/1.6),clamp(u.y+w.y*.6,.002,.998))).rgb;'+
    'vec3 f=texture2D(A,vec2(fract((q.x*.72-w.x*1.5-t*.021)/1.6+.43),clamp(u.y*.8+.06-w.y,.002,.998))).rgb;'+
    'float lf=dot(f,vec3(.35,.5,.15)),mf=smoothstep(.30,.56,lf)*.55;c=mix(c,f*1.05,mf);float l=dot(c,vec3(.35,.5,.15)),nu=smoothstep(.22,.50,l);'+
    /* noche: todo se enfría y oscurece lejos de la luna; las nubes cercanas se encienden */
    'float res=1.+.09*sin(t*.55)+.04*sin(t*1.3);c*=vec3(.50,.55,.66)+vec3(1.05,.92,.66)*exp(-d/.30)*res;'+
    'vec2 g=vec2(q.x,q.y)*26.,i=floor(g);float z=az(i);if(z>.86){vec2 o=vec2(az(i+3.1),az(i+7.7))*.7+.15;float br=.45+.55*sin(t*(.7+1.8*az(i+1.3))+z*80.);'+
    'c+=vec3(1.,.95,.82)*smoothstep(.085*az(i+5.)+.045,0.,distance(fract(g),o))*br*(1.-nu)*smoothstep(1.2,.8,q.y)*smoothstep(.12,.24,d)*.95;}'+
    'float ha=max(0.,d-.056);c+=vec3(1.,.83,.52)*(exp(-ha/.030)*.34+exp(-ha/.11)*.24+exp(-ha/.34)*.09)*res*(.72+.5*nu);'+
    'vec4 b=texture2D(B,u);float lu=step(q.y,.62)*step(.5,q.x)*step(d,.075);vec3 fr=mix(b.rgb*vec3(.74,.78,.92)+vec3(.10,.075,.035)*exp(-d/.7),b.rgb*1.16+vec3(.07,.05,.02),lu);'+
    'c=mix(c,fr,b.a*mix(1.,1.-.42*nu*smoothstep(-.05,.05,q.y-m.y+.02*sin(t*.2)),lu));gl_FragColor=vec4(c,al);}',
  o:'uniform sampler2D A;void main(){vec2 u=cubre();float o=smoothstep(.16,.42,abs(u.x-.5));'+
    'vec2 s=u+vec2(sin(u.y*13.+t*.8)+.5*sin(u.x*21.+t*1.25),.6*sin(u.x*15.+t*.95))*.0026*(.35+o);vec3 c=texture2D(A,clamp(s,.002,.998)).rgb;'+
    'c*=1.+.10*sin(u.x*5.+u.y*4.-t*.45)*sin(u.y*7.+t*.22);gl_FragColor=vec4(c,al);}'};
  var VH='attribute vec2 a;varying vec2 p;varying float b;uniform vec2 tam,pos;uniform vec3 g;uniform float lado,cel;'+
    'void main(){vec2 q=a-.5;q.y*=g.y;float c=cos(g.x),s=sin(g.x);q=vec2(q.x*c-q.y*s,q.x*s+q.y*c)*lado;b=g.z;p=(vec2(mod(cel,4.),floor(cel/4.))+a)/vec2(4.,2.);gl_Position=vec4((pos+q)/tam*vec2(2.,-2.)+vec2(-1.,1.),0,1);}';
  var FH='precision mediump float;varying vec2 p;varying float b;uniform sampler2D A;uniform float al;void main(){vec4 c=texture2D(A,p);gl_FragColor=vec4(c.rgb*b,c.a*al);}';
  var P={},T={},pedidas={},w={v:1,o:0,c:0},IM={v:['oleo-seda'],c:['oleo-nubes','oleo-cielo-frente'],o:['oleo-jardin','oleo-sueltas']},listo={},hojas=[],perdido=false;
  function prog(vs,fs){var g=gl.createProgram();[[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]].forEach(function(x){var s=gl.createShader(x[0]);gl.shaderSource(s,x[1]);gl.compileShader(s);
      if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(s));gl.attachShader(g,s)});
    gl.bindAttribLocation(g,0,'a');gl.linkProgram(g);var u={};return{g:g,u:function(n){return n in u?u[n]:(u[n]=gl.getUniformLocation(g,n))}}}
  function prepara(){P={v:prog(VS,CAB+FS.v),c:prog(VS,CAB+FS.c),o:prog(VS,CAB+FS.o),h:prog(VH,FH)};
    gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([0,0,1,0,0,1,1,1]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
    gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)}
  function pide(k){if(pedidas[k])return;pedidas[k]=1;var falta=IM[k].length;IM[k].forEach(function(n){var i=new Image();i.onload=function(){if(perdido)return;
      var x=gl.createTexture();gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,x);gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,i);
      [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]].forEach(function(z){gl.texParameteri(gl.TEXTURE_2D,z[0],z[1])});
      T[n]=x;if(!--falta){listo[k]=1;if(k==='v'||k===meta)arranca()}};i.onerror=function(){pedidas[k]=0};i.src='assets/'+n+'.webp'})}
  function mide(){var a=caja.clientWidth,b=caja.clientHeight,e=Math.min(window.devicePixelRatio||1,1000/a,1.75)*cal;var x=Math.round(a*e),y=Math.round(b*e);if(cv.width!==x||cv.height!==y){cv.width=x;cv.height=y;gl.viewport(0,0,x,y)}}
  function siembra(){hojas=[];var n=innerWidth>760?26:15;for(var i=0;i<n;i++){var z=Math.random();hojas.push({x:(i+Math.random())/n,y:Math.random(),z:z,l:17+z*z*24,v:.030+.030*z,f:Math.random()*6.28,r:(Math.random()-.5)*.9,m:.035+Math.random()*.06,c:i%5===4?6+(i%2):i%6})}}
  var ult=0,antes=0,t=0,girando=false,cal=1,nc=0,sc=0;
  /* celular lento: baja la nitidez del lienzo y, si ni así alcanza, deja la pintura fija */
  function calidad(d){if(d>.4)return;sc+=d;if(++nc<45)return;var m=sc/nc;nc=sc=0;if(m<.062)return;if(cal>.5){cal=cal>.8?.7:.5;mide()}else if(m>.14)reposo()}
  function pon(k,al,e){var q=P[k];gl.useProgram(q.g);gl.uniform1f(q.u('t'),t);gl.uniform1f(q.u('al'),al);gl.uniform2f(q.u('tam'),cv.width,cv.height);
    IM[k].forEach(function(n,i){if(k==='o'&&i)return;gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,T[n]);gl.uniform1i(q.u('AB'[i]),i)});gl.drawArrays(gl.TRIANGLE_STRIP,0,4)}
  function caen(al){var q=P.h,e=cv.width/caja.clientWidth;gl.useProgram(q.g);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,T['oleo-sueltas']);gl.uniform1i(q.u('A'),0);gl.uniform2f(q.u('tam'),cv.width,cv.height);
    hojas.forEach(function(h){var y=(h.y+t*h.v)%1.16-.08,s=t*(.55+.4*h.z)+h.f,x=(h.x+h.m*Math.sin(s)+.02*Math.sin(t*.23+h.f)+.05*y);
      gl.uniform2f(q.u('pos'),x*cv.width,y*cv.height);gl.uniform1f(q.u('lado'),h.l*e*1.25);gl.uniform1f(q.u('cel'),h.c);var v=Math.cos(s*1.25+h.f);
      gl.uniform3f(q.u('g'),h.f+h.r*t+.55*Math.cos(s),(v<0?-1:1)*(.22+.78*Math.abs(v)),(.50+.42*h.z)*(.80+.28*v));gl.uniform1f(q.u('al'),al*(.62+.38*h.z));gl.drawArrays(gl.TRIANGLE_STRIP,0,4)})}
  function cuadro(a){if(!vivo||document.hidden){girando=false;return}requestAnimationFrame(cuadro);if(a-ult<31)return;var real=(a-antes)/1000,dt=Math.min(.1,real),df=Math.min(.4,real);antes=a;ult=a;t+=dt;calidad(real);if(!vivo){girando=false;return}
    var k=listo[meta]?meta:null;if(k)for(var n in w)w[n]=Math.max(0,Math.min(1,w[n]+(n===k?df:-df)/1.6));pinta()}
  function pinta(){var s=0;['v','c','o'].forEach(function(n){var z=w[n]*w[n]*(3-2*w[n]);if(z<=.002||!listo[n])return;s+=z;var al=z/s;pon(n,al);if(n==='o')caen(al)})}
  function arranca(){if(!listo[meta])return;if(!vivo){vivo=true;for(var n in w)w[n]=n===meta?1:0;mide();pinta();cv.classList.add('va');setTimeout(function(){if(vivo)for(var n in fijas)fijas[n].classList.remove('on','img')},1500)}if(!girando){girando=true;antes=ult=performance.now();requestAnimationFrame(cuadro)}}
  try{prepara()}catch(e){console.warn('fondos fijos',e.message);cv.remove();cv=null;return}
  siembra();pide('v');
  addEventListener('load',function(){setTimeout(function(){pide('c');pide('o')},2500)});
  addEventListener('resize',function(){if(vivo)mide()});
  document.addEventListener('visibilitychange',function(){if(!document.hidden&&vivo)arranca()});
  cv.addEventListener('webglcontextlost',function(e){e.preventDefault();perdido=true;reposo()});
  cv.addEventListener('webglcontextrestored',function(){perdido=false;T={};listo={};pedidas={};try{prepara()}catch(e){return}pide(meta)});
})();
