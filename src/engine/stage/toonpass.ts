import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { Pass, FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';

/**
 * Turns the lit 3D set into a drawn background: painted flat areas (edge-preserving Kuwahara brush), soft tone bands and
 * ink lines from depth and colour discontinuities. Runs in linear HDR right after the beauty pass (before bloom).
 */
class ToonPass extends Pass {
  private q: FullScreenQuad; private m: THREE.ShaderMaterial; private zq: FullScreenQuad; private zt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.FloatType, format: THREE.RedFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false }); private mq: FullScreenQuad;
  constructor(private cam: THREE.PerspectiveCamera, ink = 1) {
    super();
    this.m = new THREE.ShaderMaterial({
      uniforms: { tC: { value: null }, tD: { value: null }, px: { value: new THREE.Vector2() }, near: { value: 0.1 }, far: { value: 1000 }, ink: { value: ink }, sat: { value: 1.2 } },
      vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader: `varying vec2 v;uniform sampler2D tC,tD;uniform vec2 px;uniform float near,far,ink,sat;
      float Z(vec2 o){float d=texture2D(tD,v+o*px).r;return near*far/(far-d*(far-near));}
      vec3 tm(vec3 c){return c/(1.+c);} 
      float lum(vec3 c){return dot(c,vec3(.3,.59,.11));}
      void main(){
        // painted areas: the calmest of four brush quadrants
        vec3 best=vec3(0.);float bv=1e9;
        for(int q=0;q<4;q++){vec2 s=vec2(q==0||q==2?-1.:1.,q<2?-1.:1.);vec3 a=vec3(0.),b=vec3(0.);
          for(int k=0;k<4;k++){vec3 c=min(texture2D(tC,v+vec2(k==1||k==3?2.1:.45,k>1?2.1:.45)*s*px).rgb,vec3(30.));a+=c;c=tm(c);b+=c*c;}
          vec3 mt=tm(a*.25);vec3 vr=abs(b*.25-mt*mt);float e=vr.r+vr.g+vr.b;if(e<bv){bv=e;best=a*.25;}}
        vec3 c=best;float l=lum(c);
        // tone bands in a perceptual scale
        float g=pow(l/(1.+l),1./2.2)*8.;float fr=fract(g);float b=(floor(g)+smoothstep(.3,.7,fr))/8.;float l2=pow(clamp(mix(g/8.,b,.75),0.,.97),2.2);l2=l2/(1.-l2);
        if(l<4.)c*=l2/max(l,1e-4);
        c=max(mix(vec3(lum(c)),c,sat),0.);
        // ink
        float z=Z(vec2(0.)),w=1.35;
        float zl=Z(vec2(-w,0.)),zr=Z(vec2(w,0.)),zu=Z(vec2(0.,w)),zd=Z(vec2(0.,-w));
        float ed=max(abs(zl+zr-2.*z),abs(zu+zd-2.*z))/min(z,min(min(zl,zr),min(zu,zd)));
        float e=smoothstep(.035,.11,ed);
        float cl=lum(tm(texture2D(tC,v+vec2(-w,0.)*px).rgb)),cr=lum(tm(texture2D(tC,v+vec2(w,0.)*px).rgb)),cu=lum(tm(texture2D(tC,v+vec2(0.,w)*px).rgb)),cd=lum(tm(texture2D(tC,v+vec2(0.,-w)*px).rgb));
        float ce=smoothstep(.09,.26,abs(cl-cr)+abs(cu-cd))*.45;
        float fade=1.-smoothstep(60.,420.,z);
        e=max(e*mix(.35,.92,fade),ce*fade)*ink;
        c=mix(c,vec3(.012,.007,.02),clamp(e,0.,1.));
        gl_FragColor=vec4(c,1.);
      }`,
    });
    this.q = new FullScreenQuad(this.m); const vs = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
    this.zq = new FullScreenQuad(new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { tD: this.m.uniforms.tD, near: this.m.uniforms.near, far: this.m.uniforms.far }, vertexShader: vs, fragmentShader: 'varying vec2 v;uniform sampler2D tD;uniform float near,far;void main(){float d=texture2D(tD,v).r;gl_FragColor=vec4(near*far/(far-d*(far-near)),0.,0.,1.);}' }));
    this.mq = new FullScreenQuad(new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { tZ: { value: this.zt.texture }, z0: { value: 1 }, gy: { value: 0 }, c: { value: new THREE.Vector4() }, above: { value: 1 } }, vertexShader: vs, fragmentShader: 'varying vec2 v;uniform sampler2D tZ;uniform float z0,gy,above;uniform vec4 c;void main(){float z=texture2D(tZ,v).r;vec2 n=v*2.-1.;float y=c.x+z*(c.y+c.z*n.x+c.w*n.y);float a=step(z,z0)*max(1.-above,step(gy,y));gl_FragColor=vec4(a);}' }));
  }
  private probe = new THREE.WebGLRenderTarget(96, 54, { depthBuffer: false }); private pix = new Uint8Array(96 * 54 * 4);
  /** true if something of the set stands in front (tested on a small picture) */
  any(r: THREE.WebGLRenderer, z0: number, gy: number) { this.arm(z0, gy); r.setRenderTarget(this.probe); r.setClearColor(0, 0); r.clear(); this.mq.render(r); r.readRenderTargetPixels(this.probe, 0, 0, 96, 54, this.pix); r.setRenderTarget(null); for (let i = 3; i < this.pix.length; i += 4) if (this.pix[i] > 8) return true; return false; }
  /** white where the set is nearer than z0 (metres) and stands above the floor at height gy: what must be painted over an actor */
  mask(r: THREE.WebGLRenderer, z0: number, gy: number) { this.arm(z0, gy); r.setRenderTarget(null); r.setClearColor(0, 0); r.clear(); this.mq.render(r); }
  private arm(z0: number, gy: number) { const u = (this.mq.material as THREE.ShaderMaterial).uniforms, e = this.cam.matrixWorld.elements, th = Math.tan(this.cam.fov * Math.PI / 360); u.z0.value = z0; u.gy.value = gy; u.above.value = this.cam.position.y > gy ? 1 : 0; u.c.value.set(this.cam.position.y, -e[9], e[1] * th * this.cam.aspect, e[5] * th); }
  set sat(v: number) { this.m.uniforms.sat.value = v; } set ink(v: number) { this.m.uniforms.ink.value = v; }
  setSize(w: number, h: number) { this.m.uniforms.px.value.set(1 / w, 1 / h); this.zt.setSize(w, h); }
  render(r: THREE.WebGLRenderer, w: THREE.WebGLRenderTarget, rd: THREE.WebGLRenderTarget) {
    const u = this.m.uniforms; u.tC.value = rd.texture; u.tD.value = rd.depthTexture; u.near.value = this.cam.near; u.far.value = this.cam.far;
    r.setRenderTarget(this.zt); this.zq.render(r); r.setRenderTarget(this.renderToScreen ? null : w); this.q.render(r);
  }
  dispose() { this.m.dispose(); this.q.dispose(); }
}
/** smooths the staircase of ink lines and silhouettes (FXAA on the finished picture) */
export class SmoothPass extends Pass {
  private m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { tC: { value: null }, px: { value: new THREE.Vector2() } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 v;uniform sampler2D tC;uniform vec2 px;
    float L(vec3 c){return dot(c,vec3(.299,.587,.114));}
    void main(){vec4 m=texture2D(tC,v);float M=L(m.rgb),a=L(texture2D(tC,v+vec2(-1.,-1.)*px).rgb),b=L(texture2D(tC,v+vec2(1.,-1.)*px).rgb),c=L(texture2D(tC,v+vec2(-1.,1.)*px).rgb),d=L(texture2D(tC,v+px).rgb);
      float lo=min(M,min(min(a,b),min(c,d))),hi=max(M,max(max(a,b),max(c,d)));if(hi-lo<max(.03,hi*.1)){gl_FragColor=m;return;}
      vec2 g=vec2((c+d)-(a+b),(a+c)-(b+d));g=vec2(-((a+b)-(c+d)),((a+c)-(b+d)));float r=max((a+b+c+d)*.03125,.0078125);g=clamp(g/(min(abs(g.x),abs(g.y))+r),-8.,8.)*px;
      vec3 A=.5*(texture2D(tC,v+g*(1./3.-.5)).rgb+texture2D(tC,v+g*(2./3.-.5)).rgb),B=A*.5+.25*(texture2D(tC,v-g*.5).rgb+texture2D(tC,v+g*.5).rgb);float k=L(B);gl_FragColor=vec4(k<lo||k>hi?A:B,m.a);}` });
  private q = new FullScreenQuad(this.m);
  setSize(w: number, h: number) { this.m.uniforms.px.value.set(1 / w, 1 / h); }
  render(r: THREE.WebGLRenderer, w: THREE.WebGLRenderTarget, rd: THREE.WebGLRenderTarget) { this.m.uniforms.tC.value = rd.texture; r.setRenderTarget(this.renderToScreen ? null : w); this.q.render(r); }
  dispose() { this.m.dispose(); this.q.dispose(); }
}
export function toonComposer(r: THREE.WebGLRenderer) {
  const s = r.getDrawingBufferSize(new THREE.Vector2());
  const rt = new THREE.WebGLRenderTarget(Math.max(1, s.x), Math.max(1, s.y), { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(Math.max(1, s.x), Math.max(1, s.y), THREE.UnsignedIntType) });
  return new EffectComposer(r, rt);
}
export const toonPass = (cam: THREE.PerspectiveCamera, ink = 1) => new ToonPass(cam, ink);
