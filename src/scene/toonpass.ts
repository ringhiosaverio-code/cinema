import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { Pass, FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';

/**
 * Turns the lit 3D set into a drawn background: painted flat areas (edge-preserving Kuwahara brush), soft tone bands and
 * ink lines from depth and colour discontinuities. Runs in linear HDR right after the beauty pass (before bloom).
 */
class ToonPass extends Pass {
  private q: FullScreenQuad; private m: THREE.ShaderMaterial;
  constructor(private cam: THREE.PerspectiveCamera, ink = 1) {
    super();
    this.m = new THREE.ShaderMaterial({
      uniforms: { tC: { value: null }, tD: { value: null }, px: { value: new THREE.Vector2() }, near: { value: 0.1 }, far: { value: 1000 }, ink: { value: ink } },
      vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader: `varying vec2 v;uniform sampler2D tC,tD;uniform vec2 px;uniform float near,far,ink;
      float Z(vec2 o){float d=texture2D(tD,v+o*px).r;return near*far/(far-d*(far-near));}
      vec3 tm(vec3 c){return c/(1.+c);} 
      float lum(vec3 c){return dot(c,vec3(.3,.59,.11));}
      void main(){
        // painted areas: the calmest of four brush quadrants
        vec3 best=vec3(0.);float bv=1e9;
        for(int q=0;q<4;q++){vec2 s=vec2(q==0||q==2?-1.:1.,q<2?-1.:1.);vec3 a=vec3(0.),b=vec3(0.);
          for(int i=0;i<3;i++)for(int j=0;j<3;j++){vec3 c=min(texture2D(tC,v+vec2(float(i),float(j))*s*px*1.25).rgb,vec3(30.));a+=c;c=tm(c);b+=c*c;}
          vec3 mt=tm(a/9.);vec3 vr=abs(b/9.-mt*mt);float e=vr.r+vr.g+vr.b;if(e<bv){bv=e;best=a/9.;}}
        vec3 c=best;float l=lum(c);
        // tone bands in a perceptual scale
        float g=pow(l/(1.+l),1./2.2)*8.;float fr=fract(g);float b=(floor(g)+smoothstep(.3,.7,fr))/8.;float l2=pow(clamp(mix(g/8.,b,.75),0.,.97),2.2);l2=l2/(1.-l2);
        if(l<4.)c*=l2/max(l,1e-4);
        c=max(mix(vec3(lum(c)),c,1.28),0.);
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
    this.q = new FullScreenQuad(this.m);
  }
  setSize(w: number, h: number) { this.m.uniforms.px.value.set(1 / w, 1 / h); }
  render(r: THREE.WebGLRenderer, w: THREE.WebGLRenderTarget, rd: THREE.WebGLRenderTarget) {
    const u = this.m.uniforms; u.tC.value = rd.texture; u.tD.value = rd.depthTexture; u.near.value = this.cam.near; u.far.value = this.cam.far;
    r.setRenderTarget(this.renderToScreen ? null : w); this.q.render(r);
  }
  dispose() { this.m.dispose(); this.q.dispose(); }
}
export function toonComposer(r: THREE.WebGLRenderer) {
  const s = r.getDrawingBufferSize(new THREE.Vector2());
  const rt = new THREE.WebGLRenderTarget(Math.max(1, s.x), Math.max(1, s.y), { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(Math.max(1, s.x), Math.max(1, s.y), THREE.UnsignedIntType) });
  return new EffectComposer(r, rt);
}
export const toonPass = (cam: THREE.PerspectiveCamera, ink = 1) => new ToonPass(cam, ink);
