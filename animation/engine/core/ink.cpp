// INCHIOSTRO · the core: a software rasteriser that inks instead of rendering.
//   1. visibility   z / triangle / draw per pixel
//   2. shadow maps  sun, torches
//   3. painting     flat tones, spotted blacks, feathered hatching, dots, rim light, metal, stone, eyes, fire ...
//   4. ink          contours of varying weight, brush strokes anchored to surfaces
//   5. effects      translucent layers, glow
//   6. print        colour out of register, grain, grade, reduction to the final size
#include "simd.h"
#include <vector>
#include <cstring>
#include <cstdio>
using std::vector;

enum { CULL = 1, NOCAST = 2, SHADOWONLY = 4, FXPASS = 8, ATEST = 16, NOLINE = 32, STATIC = 64, FIG = 128 };
enum { MAT = 64, STY = 96, LGT = 16, SKY = 64 };
// material slots
enum { M_KIND, M_LINE, M_CREASE, M_PART, M_C0, M_C1 = 7, M_C2 = 10, M_C3 = 13, M_BLACK = 16, M_HATCH, M_RIM, M_GLOSS, M_GPOW, M_PAINT, M_GLOW, M_TEX, M_SCALE, M_P0, M_FOLD = 41, M_FOLDF, M_TWO, M_NOSH, M_DOT, M_FLAT, M_HDIR, M_ALPHA, M_TIME, M_WET, M_SUB };
// style slots
enum { S_LINE, S_LMIN, S_INK, S_T1 = 5, S_SOFT, S_HB, S_HBK, S_TB, S_FW, S_HSP, S_HK, S_PAINT, S_PSC, S_DOT, S_DOTPX, S_DC, S_DS, S_EXPO, S_LT, S_MT = 23, S_ST = 26, S_RIM = 29, S_RDIR = 32, S_RTHR = 35, S_FOG0, S_FOG1, S_FOGC, S_FOGM = 41, S_FOGH, S_REG, S_GRAIN, S_VIG, S_SAT, S_CON, S_LIFT, S_GAIN = 51, S_AO = 54, S_LWORLD, S_BOIL, S_HNOISE, S_CAST, S_FOGHC, S_GLOWK = 62, S_GLOWDOT, S_AMB, S_FARLINE, S_KBL, S_TIME, S_FK, S_FKS = 71, S_FT, S_FSH, S_FLT, S_FDK = 77, S_FNT = 80, S_BGINK, S_BGLW, S_DFZ, S_DFR, S_DFN, S_BLOOM, S_FSIL, S_MIS };

struct Draw { const float *P, *N, *R, *A; const int *T, *TM; int nv, nt, mat, oid, flags; float xf[12], ix[12], nx[9]; bool ident; float tint[4]; };
struct Cam { float R[9], o[3], fx, fy, cx, cy, zn; };
struct Shadow { int S; float R[9], o[3], f, zn, zr; bool persp; float texel, bias; vector<float> z; bool only = false; };
struct Still { vector<float> key; vector<size_t> who; vector<float> z; };   // the shadows of what never moves, kept from one drawing to the next
struct Tex { const float* d; int w, h, c; };
struct Stroke { int a, n; float col[3], alpha, bias; int glow; };

struct Ctx {
  int W, H; vector<float> z, c[3], n[3], ink, lw, er, gl[3], tmp, tf, fig; vector<int> t, d, oid;
  vector<Draw> dr; vector<Shadow> sh; vector<Still> still; int nsh = 0; vector<Tex> tex; vector<Stroke> st; vector<float> sp; const float* mats = 0; int nmat = 0;
  vector<float> vx, vy, vz, sx, sy, iz; float sty[STY], lights[16 * LGT], sky[SKY]; int nl = 0; Cam cam; float ms[8];
  Ctx(int w, int h) : W(w), H(h) { size_t N = (size_t)w * h + 64; z.resize(N); t.resize(N); d.resize(N); oid.resize(N); ink.resize(N); lw.resize(N); er.resize(N); tmp.resize(N); tf.resize(N); fig.resize(N); for (int i = 0; i < 3; i++) { c[i].resize(N); n[i].resize(N); } }
};
#include <chrono>
static double now() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count() * 1e3; }

// ================================================================ 1 · visibility
template <bool ID> static inline void tri(float* zb, int* tb, int* db, int W, int H, double x0, double y0, float z0, double x1, double y1, float z1, double x2, double y2, float z2, int t, int d, bool cull, const Tex* at, const float* uv) {
  double ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0); if (ar == 0 || ar != ar) return;
  if (ar > 0) { if (cull) return; }
  float uvs[6]; if (at) memcpy(uvs, uv, 24);
  if (ar < 0) { std::swap(x1, x2); std::swap(y1, y2); std::swap(z1, z2); if (at) { std::swap(uvs[2], uvs[4]); std::swap(uvs[3], uvs[5]); } ar = -ar; }
  double mx = std::min(x0, std::min(x1, x2)), Mx = std::max(x0, std::max(x1, x2)), my = std::min(y0, std::min(y1, y2)), My = std::max(y0, std::max(y1, y2));
  if (Mx < 0 || My < 0 || mx > W || my > H) return;
  int ix0 = std::max(0, (int)std::ceil(std::max(mx, -1.) - .5)), ix1 = std::min(W - 1, (int)std::floor(std::min(Mx, W + 1.) - .5)), iy0 = std::max(0, (int)std::ceil(std::max(my, -1.) - .5)), iy1 = std::min(H - 1, (int)std::floor(std::min(My, H + 1.) - .5));
  if (ix0 > ix1 || iy0 > iy1) return;
  double px = ix0 + .5, py = iy0 + .5, ia = 1. / ar;
  double a0 = -(y2 - y1), b0 = (x2 - x1), c0 = b0 * (py - y1) + a0 * (px - x1), a1 = -(y0 - y2), b1 = (x0 - x2), c1 = b1 * (py - y2) + a1 * (px - x2), a2 = -(y1 - y0), b2 = (x1 - x0), c2 = b2 * (py - y0) + a2 * (px - x0);
  double za = (a0 * z0 + a1 * z1 + a2 * z2) * ia, zbb = (b0 * z0 + b1 * z1 + b2 * z2) * ia, zc = (c0 * z0 + c1 * z1 + c2 * z2) * ia;
  const F R = ramp(); F A0 = R * F((float)a0), A1 = R * F((float)a1), A2 = R * F((float)a2), ZA = R * F((float)za); I T(t), D(d); int w = ix1 - ix0;
  for (int y = iy0; y <= iy1; y++) {
    double k = y - iy0, e0 = c0 + b0 * k, e1 = c1 + b1 * k, e2 = c2 + b2 * k, zz = zc + zbb * k; int s = 0, e = w;
    if (w > 24) { double lo = 0, hi = w; const double ea[3] = {a0, a1, a2}, ee[3] = {e0, e1, e2}; for (int i = 0; i < 3; i++) { if (ea[i] > 1e-9) lo = std::max(lo, -ee[i] / ea[i]); else if (ea[i] < -1e-9) hi = std::min(hi, -ee[i] / ea[i]); else if (ee[i] < 0) hi = -1; } if (hi < lo) continue; s = std::max(0, (int)lo - 1); e = std::min(w, (int)hi + 1); }
    float* zr = zb + (size_t)y * W + ix0; 
    for (int x = s; x <= e; x += 16) {
      M m = (e - x >= 15) ? (M)0xFFFF : (M)((1u << (e - x + 1)) - 1); F q0 = A0 + F((float)(e0 + a0 * x)), q1 = A1 + F((float)(e1 + a1 * x)), q2 = A2 + F((float)(e2 + a2 * x));
      m &= (q0 >= F(0.f)) & (q1 >= F(0.f)) & (q2 >= F(0.f)); if (!m) continue; F Z = ZA + F((float)(zz + za * x)); F old = _mm512_mask_loadu_ps(_mm512_setzero_ps(), m, zr + x); m &= Z > old * F(1.00002f); if (!m) continue;
      if (at) { F iq = F(1.f) / vmax(Z, F(1e-12f)) * F((float)ia); F u = (q0 * F(z0 * uvs[0]) + q1 * F(z1 * uvs[2]) + q2 * F(z2 * uvs[4])) * iq, v = (q0 * F(z0 * uvs[1]) + q1 * F(z1 * uvs[3]) + q2 * F(z2 * uvs[5])) * iq; I tx = toi(clamp(u * F((float)at->w), F(0.f), F(at->w - 1.f))), ty = toi(clamp((F(1.f) - v) * F((float)at->h), F(0.f), F(at->h - 1.f))); F al = gather(at->d + 3, (ty * I(at->w) + tx) * I(4)); m &= al > F(.5f); if (!m) continue; }
      _mm512_mask_storeu_ps(zr + x, m, Z.v); if (ID) { size_t o = (size_t)y * W + ix0 + x; _mm512_mask_storeu_epi32(tb + o, m, T.v); _mm512_mask_storeu_epi32(db + o, m, D.v); }
    }
  }
}

struct Proj { float R[9], o[3]; float fx, fy, cx, cy, zn, izr; bool persp; int W, H; };
template <bool ID> static void rasterDraw(Ctx& C, const Draw& D, int di, const Proj& P, float* zb, int* tb, int* db) {
  int nv = D.nv; if ((int)C.vx.size() < nv + 32) { C.vx.resize(nv + 32); C.vy.resize(nv + 32); C.vz.resize(nv + 32); C.sx.resize(nv + 32); C.sy.resize(nv + 32); C.iz.resize(nv + 32); }
  // object -> view
  float m[12]; for (int r = 0; r < 3; r++) for (int c = 0; c < 4; c++) { float s = 0; for (int k = 0; k < 3; k++) s += P.R[r * 3 + k] * (D.ident ? (k == c ? 1.f : 0.f) : D.xf[k * 4 + c]); if (c == 3) for (int k = 0; k < 3; k++) s -= P.R[r * 3 + k] * P.o[k]; m[r * 4 + c] = s; }
  const I st = I(_mm512_setr_epi32(0, 3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 36, 39, 42, 45)); float mnx = 1e30f, mxx = -1e30f, mny = 1e30f, mxy = -1e30f, mxz = -1e30f; F fx(P.fx), fy(P.fy), cx(P.cx), cy(P.cy);
  F bx0(1e30f), bx1(-1e30f), by0(1e30f), by1(-1e30f), bz(-1e30f), bzn(1e30f);
  for (int i = 0; i < nv; i += 16) {
    int n = std::min(16, nv - i); M k = n == 16 ? 0xFFFF : (M)((1u << n) - 1); const float* p = D.P + (size_t)i * 3;
    F x = _mm512_mask_i32gather_ps(_mm512_setzero_ps(), k, st.v, p, 4), y = _mm512_mask_i32gather_ps(_mm512_setzero_ps(), k, st.v, p + 1, 4), z = _mm512_mask_i32gather_ps(_mm512_setzero_ps(), k, st.v, p + 2, 4);
    F X = fma(x, F(m[0]), fma(y, F(m[1]), fma(z, F(m[2]), F(m[3])))), Y = fma(x, F(m[4]), fma(y, F(m[5]), fma(z, F(m[6]), F(m[7])))), Z = fma(x, F(m[8]), fma(y, F(m[9]), fma(z, F(m[10]), F(m[11])))); F iz, sx, sy;
    if (P.persp) { iz = F(1.f) / vmax(Z, F(P.zn * .5f)); sx = cx + fx * X * iz; sy = cy - fy * Y * iz; } else { iz = F(1.f) - Z * F(P.izr); sx = cx + fx * X; sy = cy - fy * Y; }
    storeu(&C.vx[i], X); storeu(&C.vy[i], Y); storeu(&C.vz[i], Z); storeu(&C.sx[i], sx); storeu(&C.sy[i], sy); storeu(&C.iz[i], iz);
    bx0 = sel(k, vmin(bx0, sx), bx0); bx1 = sel(k, vmax(bx1, sx), bx1); by0 = sel(k, vmin(by0, sy), by0); by1 = sel(k, vmax(by1, sy), by1); bz = sel(k, vmax(bz, Z), bz); bzn = sel(k, vmin(bzn, Z), bzn);
  }
  mnx = _mm512_reduce_min_ps(bx0.v); mxx = _mm512_reduce_max_ps(bx1.v); mny = _mm512_reduce_min_ps(by0.v); mxy = _mm512_reduce_max_ps(by1.v); mxz = _mm512_reduce_max_ps(bz.v); float mnz = _mm512_reduce_min_ps(bzn.v);
  if (P.persp && mxz < P.zn) return; bool safe = !P.persp || mnz > P.zn; if (safe && (mxx < 0 || mnx > P.W || mxy < 0 || mny > P.H)) return;
  bool cull = (D.flags & CULL) != 0; const float *vx = C.vx.data(), *vy = C.vy.data(), *vz = C.vz.data(), *sx = C.sx.data(), *sy = C.sy.data(), *iz = C.iz.data(); const Tex* at = 0;
  if (D.flags & ATEST) { int ti = (int)C.mats[D.mat * MAT + M_TEX]; if (ti >= 0) at = &C.tex[ti]; }
  for (int t = 0; t < D.nt; t++) {
    int a = D.T[t * 3], b = D.T[t * 3 + 1], c = D.T[t * 3 + 2]; float uv[6]; if (at) { uv[0] = D.A[a * 8]; uv[1] = D.A[a * 8 + 1]; uv[2] = D.A[b * 8]; uv[3] = D.A[b * 8 + 1]; uv[4] = D.A[c * 8]; uv[5] = D.A[c * 8 + 1]; }
    if (safe || (vz[a] > P.zn && vz[b] > P.zn && vz[c] > P.zn)) {
      float X0 = sx[a], X1 = sx[b], X2 = sx[c], Y0 = sy[a], Y1 = sy[b], Y2 = sy[c];
      if ((X0 < 0 && X1 < 0 && X2 < 0) || (X0 > P.W && X1 > P.W && X2 > P.W) || (Y0 < 0 && Y1 < 0 && Y2 < 0) || (Y0 > P.H && Y1 > P.H && Y2 > P.H)) continue;
      tri<ID>(zb, tb, db, P.W, P.H, X0, Y0, iz[a], X1, Y1, iz[b], X2, Y2, iz[c], t, di, cull, at, uv);
    } else {
      if (vz[a] <= P.zn && vz[b] <= P.zn && vz[c] <= P.zn) continue; int id[3] = {a, b, c}; double q[5][3]; int n = 0;
      for (int i = 0; i < 3; i++) { int p = id[i], r = id[(i + 1) % 3]; bool ip = vz[p] > P.zn, ir = vz[r] > P.zn; if (ip) { q[n][0] = vx[p]; q[n][1] = vy[p]; q[n++][2] = vz[p]; } if (ip != ir) { double k = (P.zn - vz[p]) / (double)(vz[r] - vz[p]); q[n][0] = vx[p] + k * (vx[r] - vx[p]); q[n][1] = vy[p] + k * (vy[r] - vy[p]); q[n++][2] = P.zn; } }
      double X[5], Y[5]; float Z[5]; for (int i = 0; i < n; i++) { X[i] = P.cx + P.fx * q[i][0] / q[i][2]; Y[i] = P.cy - P.fy * q[i][1] / q[i][2]; Z[i] = 1.f / (float)q[i][2]; }
      for (int i = 1; i + 1 < n; i++) tri<ID>(zb, tb, db, P.W, P.H, X[0], Y[0], Z[0], X[i], Y[i], Z[i], X[i + 1], Y[i + 1], Z[i + 1], t, di, cull, 0, 0);
    }
  }
}

// ================================================================ 2 · shadows
static F shadowAt(const Ctx& C, int first, int count, V P, V N) {
  F res(1.f); M todo = 0xFFFF;
  for (int s = first; s < first + count && todo; s++) {
    const Shadow& S = C.sh[s]; V Q = P + N * F(S.texel * 1.6f); F dx = Q.x - F(S.o[0]), dy = Q.y - F(S.o[1]), dz = Q.z - F(S.o[2]); const float* R = S.R; float h = S.S * .5f;
    F X = dx * F(R[0]) + dy * F(R[1]) + dz * F(R[2]), Y = dx * F(R[3]) + dy * F(R[4]) + dz * F(R[5]), Z = dx * F(R[6]) + dy * F(R[7]) + dz * F(R[8]), u, v, d;
    if (S.persp) { F iz = F(1.f) / vmax(Z, F(S.zn)); u = F(h) + F(S.f) * X * iz; v = F(h) - F(S.f) * Y * iz; d = iz * F(1.f + S.bias); } else { u = F(h) + F(S.f) * X; v = F(h) - F(S.f) * Y; d = F(1.f + S.bias) - Z * F(1.f / S.zr); }
    M in = (u > F(2.f)) & (v > F(2.f)) & (u < F(S.S - 3.f)) & (v < F(S.S - 3.f)) & (Z > F(S.zn)) & todo; if (!in) continue;
    F fu = vfloor(u - F(.5f)), fv = vfloor(v - F(.5f)), a = u - F(.5f) - fu, b = v - F(.5f) - fv; I bi = toi(clamp(fv, F(1.f), F(S.S - 3.f))) * I(S.S) + toi(clamp(fu, F(1.f), F(S.S - 3.f))); const float* z = S.z.data(); F sum(0.f);
    const F wx[3] = {F(1.f) - a, F(1.f), a}, wy[3] = {F(1.f) - b, F(1.f), b};
    for (int j = 0; j < 3; j++) for (int i = 0; i < 3; i++) { F q = _mm512_mask_i32gather_ps(_mm512_setzero_ps(), in, (bi + I((j - 1) * S.S + i - 1 + (0))).v, z, 4); sum += sel(q <= d, wx[i] * wy[j], F(0.f)); }
    sum = smooth(F(.28f), F(.72f), sum * F(.25f)); res = sel(in, sum, res); todo &= ~in;
  }
  return res;
}

// ================================================================ 3 · painting
struct Px { V P, Vw, N, Ng, R, T; F A[8]; F z, pw, sx, sy, face; M m; };
struct Out { V c; F ink, lw, part; V glow; };
static inline F aline(F d, F w, F pw) { return sat((w - d) / pw + F(.5f)); }                    // |distance| to a line of half-width w
static inline F tri01(F x) { return vabs(fract(x) * F(2.f) - F(1.f)); }
static inline V tex3(const Tex& T, F u, F v, F* al) {
  u = fract(u) * F((float)T.w) - F(.5f); v = (F(1.f) - clamp(v, F(0.f), F(1.f))) * F((float)T.h) - F(.5f); F fu = vfloor(u), fv = vfloor(v), a = u - fu, b = v - fv; V r; F ch[4];
  I x0 = toi(clamp(fu, F(0.f), F(T.w - 1.f))), x1 = toi(clamp(fu + F(1.f), F(0.f), F(T.w - 1.f))), y0 = toi(clamp(fv, F(0.f), F(T.h - 1.f))), y1 = toi(clamp(fv + F(1.f), F(0.f), F(T.h - 1.f)));
  for (int k = 0; k < 4; k++) { const float* d = T.d + k; F p = gather(d, (y0 * I(T.w) + x0) * I(4)), q = gather(d, (y0 * I(T.w) + x1) * I(4)), s = gather(d, (y1 * I(T.w) + x0) * I(4)), t = gather(d, (y1 * I(T.w) + x1) * I(4)); ch[k] = mix(mix(p, q, a), mix(s, t, a), b); }
  if (al) *al = ch[3]; return V(ch[0], ch[1], ch[2]);
}
/** cells: distance to the nearest border and a random number per cell (3-D, F2-F1) */
static void worley(V p, F& border, F& id, V& off) {
  F fx = vfloor(p.x), fy = vfloor(p.y), fz = vfloor(p.z); F d1(9.f), d2(9.f), bi(0.f); V bo(F(0.f), F(0.f), F(0.f));
  for (int k = -1; k <= 1; k++) for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { F cx = fx + F((float)i), cy = fy + F((float)j), cz = fz + F((float)k); I h = ihash(toi(cx), toi(cy), toi(cz)); F rx = h01(h), ry = h01(h * I(7919) ^ shr(h, 7)), rz = h01(h * I(104729) ^ shr(h, 11)); V q(cx + F(.15f) + rx * F(.7f) - p.x, cy + F(.15f) + ry * F(.7f) - p.y, cz + F(.15f) + rz * F(.7f) - p.z); F dd = dot(q, q); M a = dd < d1, b = dd < d2; d2 = sel(a, d1, sel(b, dd, d2)); d1 = sel(a, dd, d1); bi = sel(a, h01(h * I(31337) ^ shr(h, 5)), bi); bo = sel(a, q, bo); }
  border = vsqrt(d2) - vsqrt(d1); id = bi; off = bo;
}
/** the plane a wall is drawn on: u runs along it, v goes up */
static void planar(const Px& p, F& u, F& v, M& flat) { F ax = vabs(p.Ng.x), ay = vabs(p.Ng.y), az = vabs(p.Ng.z); flat = (ay > ax) & (ay > az); M xm = ax > az; u = sel(flat, p.R.x, sel(xm, p.R.z, p.R.x)); v = sel(flat, p.R.z, p.R.y); }

struct Surf { V c; F tex, gloss, gpow, rim, black, emit, flatn; V glow; V N; F hu, hpw; };
#define K3(i) V(F(m[i]), F(m[i + 1]), F(m[i + 2]))
static inline F vatan2(F y, F x) { F ax = vabs(x), ay = vabs(y), mx = vmax(ax, ay), mn = vmin(ax, ay), t = mn / vmax(mx, F(1e-20f)), q = t * t; F r = ((F(-.0464964749f) * q + F(.15931422f)) * q - F(.327622764f)) * q * t + t; r = sel(ay > ax, F(1.57079637f) - r, r); r = sel(x < F(0.f), F(3.14159274f) - r, r); return sel(y < F(0.f), r * F(-1.f), r); }
static void surface(const Ctx& C, const float* m, Px& p, Surf& s, const float* S) {
  int kind = (int)m[M_KIND]; F pw = p.pw; V c0 = K3(M_C0), c1 = K3(M_C1), c2 = K3(M_C2), c3 = K3(M_C3); const float* q = m + M_P0; F sc(m[M_SCALE]);
  s.c = c0 * V(p.A[4], p.A[5], p.A[6]); s.tex = F(0.f); s.gloss = F(m[M_GLOSS]); s.gpow = F(m[M_GPOW]); s.rim = F(m[M_RIM]); s.black = F(m[M_BLACK]); s.emit = F(m[M_GLOW]); s.glow = V(F(0.f), F(0.f), F(0.f)); s.N = p.N; s.hu = p.A[0]; s.hpw = pw;
  switch (kind) {
    case 1: { // skin: a warmer second colour where the mask asks for it, lips, stubble
      s.c = mix(s.c, c1, sat(p.A[7])); F st = sat(-p.A[7]); if (_mm512_reduce_max_ps(st.v) > 0) { F n = vnoise(p.R * F(420.f)); F far = smooth(F(.0012f), F(.004f), pw); s.c = mix(s.c, c2, st * mix(smooth(F(.62f), F(.42f), n), F(.55f), far)); }
      break; }
    case 2: { // metal: comic chrome, hard bands of reflected sky and ground with a black horizon
      V r = p.N * (F(2.f) * dot(p.N, p.Vw)) - p.Vw; F w = fbm(p.R * F(m[M_SCALE] * 6.f), 2) - F(.5f); F h = r.y + w * F(q[0]) + r.x * F(.12f); F pl(0.f); if (q[3] > 0) { F f = fract(p.A[0] * F(q[3])); h = h + (f - F(.5f)) * F(q[4]); F far = smooth(F(.12f), F(.4f), pw * F(q[3])); pl = aline(vmin(f, F(1.f) - f), F(.035f), pw * F(q[3])) * (F(1.f) - far); } F e = F(.03f) + pw * F(3.f);
      V sky = mix(c1, c2, smooth(F(.25f) - e, F(.25f) + e, h)); sky = mix(sky, c1, smooth(F(.62f) - e, F(.62f) + e, h)); V gr = mix(c3, c0, smooth(F(-.42f) + e, F(-.42f) - e, h)); F bk = smooth(F(-.16f) - e, F(-.16f) + e, h) * smooth(F(.02f) + e, F(.02f) - e, h);
      s.c = mix(gr, sky, smooth(F(-.02f), F(.04f), h)); s.c = mix(s.c, c3 * F(.35f), bk * F(q[1])); s.c = s.c * V(p.A[4], p.A[5], p.A[6]); F sc1 = smooth(F(.80f), F(.86f), vnoise(V(p.R.x * F(9.f), p.R.y * F(90.f), p.R.z * F(9.f)))) * F(q[2]); s.tex = vmax(sc1 * F(.5f), pl); break; }
    case 3: { // dressed stone: rows of blocks, uneven joints
      F u, v; M fl; planar(p, u, v, fl); F h(q[0]), w(q[1]); F row = vfloor(v / h); F off = hash1(row, F(3.f), F(7.f)); F wob = (vnoise(p.R * F(3.1f / q[0] * .2f)) - F(.5f)) * h * F(.10f); F uu = u / w + off * F(.93f); F col = vfloor(uu); F id = hash1(col, row, F(11.f)); F du = vmin(fract(uu), F(1.f) - fract(uu)) * w, dv = vmin(fract(v / h), F(1.f) - fract(v / h)) * h; F d = vmin(du, dv) + wob * F(.5f); F jw(q[2]);
      F far = smooth(F(q[0] * .08f), F(q[0] * .35f), pw); F gap = smooth(F(.35f), F(.6f), vnoise(p.R * F(2.3f / q[0]))); s.tex = aline(d, jw * (F(.6f) + F(.8f) * gap), pw) * (F(1.f) - far) * F(q[3]) * (F(.25f) + F(.75f) * gap); s.c = mix(s.c, c1 * V(p.A[4], p.A[5], p.A[6]), id * F(q[4])); F n = fbm(p.R * F(q[5]), 3); s.c = mix(s.c, c2 * V(p.A[4], p.A[5], p.A[6]), smooth(F(.52f), F(.62f), n) * F(q[6]));
      F cr = vabs(fbm(p.R * F(1.7f / q[0]) + V(F(9.f), F(1.f), F(4.f)), 3) - F(.5f)); s.tex = vmax(s.tex, aline(cr, F(.004f), pw * F(1.2f / q[0])) * smooth(F(.6f), F(.7f), vnoise(p.R * F(.7f / q[0]))) * (F(1.f) - far) * F(q[7])); s.hu = (u + v) * F(.707f); break; }
    case 4: { // stone skin: plates with black fissures (Ben)
      V w = p.R * F(m[M_SCALE]); if (q[6] > 0) w.y = w.y * F(q[6]); /* q6: beds, like in a quarry */ V j(vnoise(w * F(2.1f)), vnoise(w * F(2.1f) + V(F(31.f), F(0.f), F(0.f))), vnoise(w * F(2.1f) + V(F(0.f), F(57.f), F(0.f)))); w = w + (j - V(F(.5f), F(.5f), F(.5f))) * F(.45f); F b, id; V o; worley(w, b, id, o); F fw = F(q[5] > 0 ? .10f * q[5] : .10f) + pw * F(m[M_SCALE] * .6f); /* q5: how wide the fissures are (0: as on Ben's skin) */ s.tex = smooth(fw + F(.05f), fw, b) ;
      V tl(id - F(.5f), h01(ihash(toi(id * F(9999.f)), I(1), I(2))) - F(.5f), h01(ihash(toi(id * F(9999.f)), I(5), I(2))) - F(.5f)); V bulge = o * F(-1.f); s.N = norm(p.N + tl * F(.75f) + (bulge - p.N * dot(bulge, p.N)) * F(.55f)); s.c = mix(s.c, c1, id); F n = vnoise(w * F(5.f)); s.tex = vmax(s.tex, aline(vabs(n - F(.5f)), F(.02f), F(.02f) + pw * F(m[M_SCALE] * 4.f)) * smooth(F(.6f), F(.75f), vnoise(w * F(1.3f) + V(F(4.f), F(8.f), F(2.f)))) * F(.8f));
      if (q[0] > 0) { V dq = p.R - V(F(q[1]), F(q[2]), F(q[3])); F dist = vsqrt(dot(dq, dq)) + (vnoise(w * F(1.5f)) - F(.5f)) * F(q[4] * .8f); F on = smooth(F(q[4]), F(q[4] * .85f), dist); s.tex = s.tex * (F(1.f) - on * F(.92f)); /* under the black the stone is whole */ s.c = mix(s.c, mix(c2, c3, id), on); F ed = aline(vabs(dist - F(q[4])), F(.0016f), pw); s.tex = vmax(s.tex, ed); s.black = s.black - on * F(.3f); }
      break; }
    case 5: { // the eye: q = centre xyz, radius, gaze xyz, iris angle, pupil, blood
      V r = p.P - V(F(q[0]), F(q[1]), F(q[2])); V d = norm(r); V g = V(F(q[4]), F(q[5]), F(q[6])); F ca = dot(d, g); F ang = vsqrt(vmax(F(2.f) - F(2.f) * ca, F(0.f))); F e = pw / F(q[3]) * F(.9f) + F(.012f); F ir(q[7]); F iris = smooth(ir + e, ir - e, ang), ring = smooth(ir * F(.78f) - e, ir * F(.78f) + e, ang), pup = smooth(ir * F(q[8]) + e, ir * F(q[8]) - e, ang);
      V up = V(F(q[11]), F(q[12]), F(q[13])); F uu = dot(d, up) - dot(g, up); V ic = mix(c1, c2, smooth(F(.1f), F(-.25f), uu / ir * F(.5f))); ic = mix(ic, c3, ring); ic = mix(ic, c3 * F(.5f), pup); s.c = mix(c0, ic, iris); F lid = smooth(F(q[10]) - F(.10f), F(q[10]) + F(.05f), dot(d, up)); s.c = s.c * (F(1.f) - lid * F(.34f));
      V hl = norm(g + up * F(.21f) + V(F(q[14]), F(q[15]), F(0.f)) * F(.20f)); F hd = F(1.f) - dot(d, hl); F hi = smooth(F(.012f) + e * F(.2f), F(.006f), hd); s.c = mix(s.c, V(F(1.f), F(1.f), F(1.f)), hi * F(q[9])); s.black = F(-5.f); s.flatn = F(1.f); s.emit = F(m[M_GLOW]); break; }
    case 6: { // living fire: white inside, orange at the edges, drawn with running black licks
      F t(m[M_TIME]); V w = p.R * F(m[M_SCALE]); F nv = dot(p.N, p.Vw); F n = fbm(V(w.x, w.y - t * F(1.7f), w.z), 3); F k = nv * F(.75f) + n * F(.75f) - F(.18f); F e = F(.03f); V a = mix(c3, c2, smooth(F(.30f) - e, F(.30f) + e, k)); a = mix(a, c1, smooth(F(.48f) - e, F(.48f) + e, k)); a = mix(a, c0, smooth(F(.70f) - e, F(.70f) + e, k)); s.c = a; F ln = vabs(fbm(V(w.x * F(1.3f), w.y * F(.55f) - t * F(1.1f), w.z * F(1.3f)) + V(F(7.f), F(2.f), F(5.f)), 3) - F(.5f)); s.tex = aline(ln, F(.012f), F(.016f) + pw * F(m[M_SCALE])) * smooth(F(.62f), F(.40f), k) * F(q[0]); s.glow = a * F(q[1]); s.black = F(-5.f); s.emit = F(1.f); break; }
    case 7: { // sand and earth: ripples, pebbles
      F n = fbm(p.R * F(q[0]), 4); s.c = mix(s.c, c1, smooth(F(.45f), F(.6f), n)); V w = p.R * F(q[1]); F r = tri01(w.x * F(.35f) + w.z + (vnoise(w * F(.35f)) - F(.5f)) * F(3.2f)); F far = smooth(F(.10f), F(.45f), pw * F(q[1])); F gate = smooth(F(.45f), F(.62f), vnoise(p.R * F(q[1] * .13f) + V(F(3.f), F(3.f), F(3.f)))); s.tex = aline(r, F(.10f) * gate, pw * F(q[1] * 2.f)) * gate * (F(1.f) - far) * F(q[2]);
      F b, id; V o; if (q[3] > 0) { worley(V(p.R.x * F(q[3]), F(.5f), p.R.z * F(q[3])), b, id, o); F rr = vsqrt(o.x * o.x * F(.62f) + o.z * o.z * F(1.35f)) + (vnoise(V(o.x * F(19.f), id * F(41.f), o.z * F(19.f))) - F(.5f)) * F(.035f); /* small stones, inked on the side away from the light */ F on = smooth(F(.80f), F(.86f), id) * (F(1.f) - smooth(F(.05f), F(.2f), pw * F(q[3]))); F sz = F(.030f) + F(.26f) * (id - F(.8f)); F sd = (o.x * F(C.lights[1]) + o.z * F(C.lights[3])) / vmax(rr, F(.004f)); F dk = smooth(F(.35f), F(-.35f), sd); s.tex = vmax(s.tex, aline(vabs(rr - sz), F(.005f) + F(.007f) * dk, pw * F(q[3])) * on * (F(.25f) + F(.75f) * dk) * vmin(F(1.f), F(q[2] * 2.5f))); F in = smooth(sz, sz - F(.012f), rr) * on; s.c = mix(s.c, mix(c2, c0, F(1.f) - dk), in * F(.85f)); } s.hu = (p.R.x + p.R.z) * F(.707f); break; }
    case 8: { // water: bands of light, broken lines
      F t(m[M_TIME]); V w = p.R * F(m[M_SCALE]); F n = fbm(V(w.x, w.y + t * F(.35f), w.z), 3) + (vnoise(V(w.x * F(2.7f) + t * F(.4f), w.y, w.z * F(2.7f) - t * F(.3f))) - F(.5f)) * F(.35f); F fr = F(1.f) - sat(dot(p.N, p.Vw)); s.c = mix(c0, c1, sat(fr * fr * F(1.2f))); F l = vabs(n - F(.52f)); s.c = mix(s.c, c2, aline(l, F(q[0]), F(.01f) + pw * F(m[M_SCALE]))); s.c = mix(s.c, c3, smooth(F(.40f), F(.36f), n) * F(.6f)); s.black = F(-5.f); break; }
    case 9: { // wood: boards and grain (q0 board width, q1 direction 0 u / 1 v, q2 grain)
      F u, v; M fl; planar(p, u, v, fl); if (q[1] > .5f) std::swap(u, v); F b = vfloor(v / F(q[0])); F id = hash1(b, F(5.f), F(2.f)); F dv = vmin(fract(v / F(q[0])), F(1.f) - fract(v / F(q[0]))) * F(q[0]); s.c = mix(s.c, c1, id); F far = smooth(F(q[0] * .06f), F(q[0] * .3f), pw); F g = tri01(v / F(q[0]) * F(4.5f) + (vnoise(V(u * F(.9f / q[0] * .2f), v * F(.4f / q[0]), b)) + id) * F(6.f)); F gate = smooth(F(.5f), F(.7f), vnoise(V(u * F(.35f / q[0]), v * F(2.f / q[0]), b + F(9.f)))); s.tex = vmax(aline(dv, F(q[3]), pw), aline(g, F(.12f) * gate, pw * F(9.f / q[0])) * gate * F(q[2])) * (F(1.f) - far); s.hu = u; break; }
    case 10: { // marble: slabs and slow grey veins
      F u, v; M fl; planar(p, u, v, fl); V w = p.R * F(q[0]); F n = fbm(w + V(fbm(w * F(1.7f), 2), fbm(w * F(1.3f) + V(F(5.f), F(5.f), F(5.f)), 2), F(0.f)) * F(1.6f), 4); F ve = vabs(n - F(.5f)); s.c = mix(s.c, c1 * V(p.A[4], p.A[5], p.A[6]), smooth(F(.06f), F(.0f), ve) * F(q[1])); s.c = mix(s.c, c2 * V(p.A[4], p.A[5], p.A[6]), smooth(F(.50f), F(.66f), fbm(w * F(.6f) + V(F(2.f), F(8.f), F(1.f)), 3)) * F(q[2]));
      if (q[3] > 0) { F uu = u / F(q[3]), vv = v / F(q[4]); F row = vfloor(vv); uu = uu + hash1(row, F(1.f), F(4.f)) * F(q[6]); F d = vmin(vmin(fract(uu), F(1.f) - fract(uu)) * F(q[3]), vmin(fract(vv), F(1.f) - fract(vv)) * F(q[4])); F far = smooth(F(q[4] * .10f), F(q[4] * .4f), pw); s.tex = aline(d, F(q[5]), pw) * (F(1.f) - far) * F(.8f) * smooth(F(.25f), F(.45f), vnoise(p.R * F(2.f / q[4]))); s.c = s.c * (F(1.f) - F(.05f) * hash1(vfloor(uu), row, F(8.f))); } s.hu = (u + v) * F(.707f); break; }
    case 11: { // cobbles
      F b, id; V o; worley(V(p.R.x * F(q[0]), F(.5f), p.R.z * F(q[0])), b, id, o); F far = smooth(F(.08f), F(.4f), pw * F(q[0])); s.tex = smooth(F(q[1] + .05f) + pw * F(q[0]), F(q[1]), b) * (F(1.f) - far) * F(q[2]); s.c = mix(s.c, c1, id * F(q[3])); s.N = norm(p.N + V(o.x, F(0.f), o.z) * F(-.55f) * (F(1.f) - far)); s.hu = (p.R.x + p.R.z) * F(.707f); break; }
    case 12: { // hair: strands along the lock, a broken halo of light. A0 along, A1 across, A7 = lock number
      F v = p.A[1], u = p.A[0]; V h = norm(p.Vw + V(F(C.lights[1]), F(C.lights[2]), F(C.lights[3]))); F band = F(1.f) - vabs(dot(p.N, h) - F(q[0])) / F(q[1]); F jag = (tri01(v * F(q[2]) + p.A[7] * F(7.f)) - F(.5f)) * F(.5f); s.c = mix(s.c, c1, smooth(F(.48f), F(.56f), band + jag) * F(q[3])); F st = tri01(v * F(q[4]) + p.A[7] * F(3.7f) + (vnoise(V(u * F(9.f), v * F(3.f), p.A[7] * F(13.f))) - F(.5f)) * F(.9f)); F far = smooth(F(.0012f), F(.006f), pw); F gt = smooth(F(.35f), F(.7f), vnoise(V(u * F(6.f), v * F(2.f), p.A[7] * F(31.f)))); s.tex = aline(st, F(.16f) * gt, pw * F(q[5])) * (F(1.f) - far) * F(q[6]); s.c = s.c * (F(1.f) - F(q[7]) * p.A[7]); break; }
    case 13: s.c = c0 * V(p.A[4], p.A[5], p.A[6]); s.glow = s.c * F(m[M_GLOW]); s.emit = F(1.f); s.black = F(-5.f); break;                  // light source
    case 14: { F al; const Tex& T = C.tex[(int)m[M_TEX]]; V t = tex3(T, p.A[0], p.A[1], &al); V b = c0 * V(p.A[4], p.A[5], p.A[6]); s.c = q[0] > .5f ? mix(b, t, al) : b * t; s.hu = (p.R.x + p.R.y + p.R.z) * F(.577f); break; }      // picture
    case 18: { // a sewn costume: three fields travel with the cloth; where one turns positive another colour begins, with a line at the border. q0 half width of the border line, q1 mode
      F e = pw * F(.65f); F f1 = p.A[4], f2 = p.A[5], f3 = p.A[6]; F s1 = smooth(e * F(-1.f), e, f1); s.c = mix(c0, c1, s1); F bl(q[0]); F ln = q[0] > 0 ? aline(vabs(f1), bl, pw) : F(0.f); int mode = (int)q[1];
      if (mode == 3) { // scales, like a fish or a dragon: f2 and f3 count them (q8 half width of the line, q9 metres per scale, q10 1: on the second colour)
        F row = vfloor(f3), fu = fract(f2 + (row - vfloor(row * F(.5f)) * F(2.f)) * F(.5f)) - F(.5f), fw = fract(f3) - F(1.f); F d = vabs(vsqrt(fu * fu + fw * fw) - F(.56f)) * F(q[9]); F a = aline(d, F(q[8]), pw) * (q[10] > 0 ? s1 : F(1.f) - s1) * smooth(F(q[8] * 7.f), F(q[8] * 2.f), pw); s.c = mix(s.c, c2, a); f2 = F(-1.f); f3 = F(-1.f); }
      if (mode == 0 || mode == 3) for (int k = 0; k < 2; k++) if (q[3 + 3 * k] > 0) { // piping: a cord sewn at a given distance from the border. q2 distance, q3 half width, q4 which colour
        F d = vabs(f1 - F(q[2 + 3 * k])) - F(q[3 + 3 * k]); int ci = (int)q[4 + 3 * k]; F on = smooth(e, e * F(-1.f), d); s.c = mix(s.c, ci == 1 ? c1 : ci == 2 ? c2 : c3, on); if (q[0] > 0) ln = vmax(ln * (F(1.f) - on), aline(vabs(d), bl * F(.8f), pw)); }
      if (mode == 3) {} else if (mode == 0) { F s2 = smooth(e * F(-1.f), e, f2), s3 = smooth(e * F(-1.f), e, f3); s.c = mix(mix(s.c, c2, s2), c3, s3); if (q[0] > 0) ln = vmax(vmax(ln * (F(1.f) - s2), aline(vabs(f2), bl, pw)) * (F(1.f) - s3), aline(vabs(f3), bl, pw)); }
      else { // 1: a web on the first colour, f2 and f3 count its cells (q2 half width, q3 q4 metres per cell, q5 sag, q6 raised thread in the last colour). 2: the same round a pole: q7.. centre, q10 q11 the pole's tilt, q12 spokes, q13 rings per radian
        F u = f2, w = f3, mu(q[3]), mw(q[4]); if (mode == 2) { V d = p.R - V(F(q[7]), F(q[8]), F(q[9])); F y = d.y * F(q[10]) - d.z * F(q[11]), z = d.y * F(q[11]) + d.z * F(q[10]); F r = vsqrt(d.x * d.x + y * y + z * z), rh = vsqrt(d.x * d.x + y * y); u = vatan2(d.x, y) * F(q[12] / 6.2831853f); F po = vatan2(rh, z); w = po * F(q[13]); mu = rh * F(6.2831853f / q[12]); mw = r / F(q[13]); s1 = F(1.f); }
        F fu = fract(u); w = w + fu * (F(1.f) - fu) * F(4.f * q[5]); F fw = fract(w); F far = smooth(F(q[2] * 2.2f), F(q[2] * 9.f), pw); F wd(q[2]); F a = vmax(aline(vmin(fu, F(1.f) - fu) * mu, wd, pw), aline(vmin(fw, F(1.f) - fw) * mw, wd, pw)) * s1 * (F(1.f) - far * F(.55f)); if (mode == 2) { V d = p.R - V(F(q[7]), F(q[8]), F(q[9])); a = a * smooth(F(.005f), F(.016f), vsqrt(d.x * d.x + d.y * d.y)); }
        if (q[6] > 0) { s.c = mix(s.c, c3, a); F b = vmax(aline(vabs(vmin(fu, F(1.f) - fu) * mu - wd * F(1.6f)), wd * F(.45f), pw), aline(vabs(vmin(fw, F(1.f) - fw) * mw - wd * F(1.6f)), wd * F(.45f), pw)) * s1 * (F(1.f) - far); ln = vmax(ln, b * (F(1.f) - a) * F(.8f)); } else ln = vmax(ln, a);  if (mode == 1 && q[14] > 0) { /* seams as wide as a finger, in the third colour, with a thin outline: A1 signed distance from the middle, A7 half width */
          F bd = p.A[7] - vabs(p.A[1]), ow(q[15]); F oc = smooth(e * F(-1.f), e, bd + ow), on = smooth(e * F(-1.f), e, bd); F ov(q[14]); s.c = mix(s.c, V(ov, ov, ov * F(1.02f)), oc); s.c = mix(s.c, c2, on); ln = vmax(ln * (F(1.f) - oc), aline(vabs(bd + ow), F(.0004f), pw) * F(.6f)); s.black = s.black + on * F(.25f); }
      }
      s.tex = ln; break; }
    case 15: { // cloth with woven or printed bands: q0 spacing along, q1 width, q2 spacing around
      F a = fract(p.A[0] * F(q[0])); s.c = mix(s.c, c1, smooth(F(q[1]) + pw * F(q[0]), F(q[1]) - pw * F(q[0]), vabs(a - F(.5f)))); if (q[2] > 0) { F b = fract(p.A[1] * F(q[2])); s.c = mix(s.c, c2, smooth(F(q[3] + .02f), F(q[3] - .02f), vabs(b - F(.5f)))); } break; }
    case 16: { // mirror: a picture seen by reflection
      V r = p.N * (F(2.f) * dot(p.N, p.Vw)) - p.Vw; F al; if (m[M_TEX] < 0) { F hz = (vnoise(V(r.x * F(5.f) + F(3.f), r.z * F(5.f), F(1.f))) - F(.5f)) * F(.16f); F y = r.y - hz; s.c = mix(c2, c3, smooth(F(-.05f), F(-.5f), y)); s.c = mix(s.c, c1, smooth(F(-.01f), F(.01f), y)); s.c = mix(s.c, c0, smooth(F(.30f), F(.33f), y)); F dg = fract((r.x + r.y * F(.55f)) * F(1.1f) + F(.3f)); s.c = mix(s.c, V(F(1.f), F(1.f), F(1.f)), (smooth(F(.42f), F(.43f), dg) * smooth(F(.52f), F(.51f), dg) + smooth(F(.56f), F(.565f), dg) * smooth(F(.59f), F(.585f), dg)) * F(.75f)); s.black = F(-5.f); s.emit = F(.8f); break; } const Tex& T = C.tex[(int)m[M_TEX]]; F u = dot(r, V(F(q[0]), F(q[1]), F(q[2]))) * F(.5f) + F(.5f), v = r.y * F(.5f) + F(.5f); s.c = tex3(T, clamp(u, F(.002f), F(.998f)), v, &al) * F(.9f) + V(F(.05f), F(.05f), F(.06f)); s.black = F(-5.f); s.emit = F(.85f); break; }
    case 17: { // foliage, wheat, thatch: vertical blades
      F u, v; M fl; planar(p, u, v, fl); F st = tri01(u * F(q[0]) + (vnoise(V(u * F(q[0] * .3f), v * F(q[1]), F(1.f))) - F(.5f)) * F(2.5f)); F far = smooth(F(.1f), F(.5f), pw * F(q[0])); s.tex = aline(st, F(.22f) * vnoise(V(u * F(q[0] * .5f), v * F(q[1] * 1.7f), F(6.f))), pw * F(q[0] * 2.f)) * (F(1.f) - far) * F(q[2]); s.c = mix(s.c, c1, smooth(F(.42f), F(.6f), fbm(p.R * F(q[3]), 3))); break; }
    default: break;
  }
  // folds: ink that follows the garment, stronger where the joints bend (mask A7)
  if (m[M_FOLD] > 0 && kind != 1 && kind != 12) {
    // drapery: ridges across the thread of the garment, slanted, each only part of the way round. A7 (how much the cloth is pushed together here, now) raises them; the light then draws them
    const float ff = m[M_FOLDF] / 9.f; F K = clamp(p.A[7], F(0.f), F(1.35f)) * F(m[M_FOLD]); if (K > F(.03f)) { F al = p.A[0], c = p.R.x + p.R.z * F(.8f), d = p.R.z - p.R.x * F(.8f); const float sg[2] = {.42f, -.52f}, q[2] = {21.f * ff, 16.f * ff}, am[2] = {1.f, .75f}; F far = smooth(F(.0025f), F(.012f), pw);
      for (int i = 0; i < 2; i++) { F w = vnoise(V(al * F(8.f * ff), c * F(7.f * ff), d * F(7.f * ff) + F(i * 9.f))) - F(.5f); F ph = (al + c * F(sg[i])) * F(q[i]) + w * F(2.6f) + F(sg[i] * 5.f); F id = vfloor(ph), fr = ph - id; F mk = smooth(F(.40f), F(.66f), vnoise(V(id * F(3.7f) + F(.5f + i * 31), c * F(10.f * ff), d * F(10.f * ff)))) * F(am[i]) * K;
        F slope = (F(1.f) - fr * F(2.f)) * (F(1.f) - vabs(F(1.f) - fr * F(2.f)) * F(.25f)); s.N = s.N - p.T * (slope * mk * F(.62f) * (F(1.f) - far * F(.6f)));
        F dv = vmin(fr, F(1.f) - fr) * F(1.f / q[i]); F th = F(.0021f) * mk * (F(.4f) + F(1.2f) * vnoise(V(al * F(23.f), c * F(19.f), d * F(19.f) + F(4.f)))) * smooth(F(.35f), F(.8f), mk); s.tex = vmax(s.tex, aline(dv, th, pw) * smooth(F(.0002f), F(.0008f), th)); }
      s.N = norm(s.N); }
  }
  if (m[M_ALPHA] > 0) s.c = s.c; 
  (void)S;
}

static V skyColor(const Ctx& C, V d, F sx, F sy, F& ink, V& glow) {
  const float* m = C.sky; V z = K3(1), h = K3(4), g = K3(7), sd = K3(10), sc = K3(13); F up = d.y; F w(m[28]); F k = sat(up / w); k = vsqrt(k); if (m[30] > 0) { F n((float)m[30]); F kk = k * n; F f = fract(kk); k = (vfloor(kk) + smooth(F(.35f), F(.65f), f + (vnoise(V(sx * F(.012f), sy * F(.05f), F(3.f))) - F(.5f)) * F(.7f))) / n; }
  V c = mix(h, z, k); c = mix(c, g, smooth(F(0.f), F(-.02f), up)); F s = dot(d, sd); glow = V(F(0.f), F(0.f), F(0.f));
  if (m[16] > 0) { F disc = smooth(F(m[16] - .00004f), F(m[16] + .00004f), s); F halo = vpow(sat(s), F(m[31])) * F(m[32]); c = mix(c, sc, sat(halo)); c = mix(c, V(F(1.f), F(.99f), F(.94f)), disc); glow = sc * disc * F(1.2f); }
  if (m[17] > 0) { // clouds: flat shapes with a lit side
    F yy = vmax(up, F(.0f)) + F(.10f); F u = d.x / yy * F(m[18]) + F(m[25]), v = d.z / yy * F(m[18] * m[33]); F n = fbm(V(u, v, F(m[25] * .15f)), 5); F n2 = fbm(V(u + F(m[10] * .10f), v + F(m[12] * .10f), F(m[25] * .15f)), 5); F cv(1.f - m[17]); F e(m[26]); F on = smooth(cv, cv + e, n) * smooth(F(.0f), F(.09f), up); V cl = K3(19), cs = K3(22); F li = smooth(F(-.012f), F(.012f), n - n2); V cc = mix(cs, cl, li); c = mix(c, cc, on * F(m[34])); ink = aline(vabs(n - cv - e * F(.5f)), F(.0028f), F(.003f)) * F(m[27]) * smooth(F(.02f), F(.12f), up); }
  if (m[35] > 0) { // low haze, always in the same place (the smoke in the east)
    F az = dot(V(d.x, F(0.f), d.z), V(F(m[36]), F(0.f), F(m[37]))); F n = fbm(V(d.x * F(3.f), d.y * F(26.f), d.z * F(3.f)), 4); F on = smooth(F(m[38]), F(m[38] + .28f), az) * smooth(F(.05f), F(.09f), up) * smooth(F(.24f), F(.15f), up); c = mix(c, K3(39), on * smooth(F(.42f), F(.60f), n) * F(m[35])); }
  return c;
}

static void paint(Ctx& C) {
  const int W = C.W, H = C.H; const Cam& K = C.cam; const float* S = C.sty; const F R = ramp(); V O(F(K.o[0]), F(K.o[1]), F(K.o[2])), X(F(K.R[0]), F(K.R[1]), F(K.R[2])), Y(F(K.R[3]), F(K.R[4]), F(K.R[5])), Z(F(K.R[6]), F(K.R[7]), F(K.R[8]));
  float up = W / 1920.f; V LT(S + S_LT), MT(S + S_MT), ST(S + S_ST), RC(S + S_RIM), RD(S + S_RDIR), FC(S + S_FOGC); const float* L0 = C.lights;
  for (int y = 0; y < H; y++) for (int x0 = 0; x0 < W; x0 += 16) {
    size_t o = (size_t)y * W + x0; I dd = loadu(&C.d[o]); F iz = loadu(&C.z[o]); F sx = R + F(x0 + .5f), sy(y + .5f); F vx = (sx - F(K.cx)) * F(1.f / K.fx), vy = (F(K.cy) - sy) * F(1.f / K.fy); V dir = X * vx + Y * vy + Z; M hit = iz > F(0.f); V col, glow(F(0.f), F(0.f), F(0.f)); F ink(0.f), lw(0.f); I oid(0); V Nn(F(0.f), F(0.f), F(0.f)); F dotp = F(0.f);
    { F r = dot(dir, dir); (void)r; }
    if (hit != 0xFFFF) { F si(0.f); V sg; col = skyColor(C, norm(dir), sx * F(1.f / up), sy * F(1.f / up), si, sg); ink = si * F(S[S_FARLINE]); glow = sg; if (S[S_DOT] > 0 && C.sky[29] > 0) { F u = (sx * F(S[S_DC]) + sy * F(S[S_DS])) / F(S[S_DOTPX] * up), v = (sy * F(S[S_DC]) - sx * F(S[S_DS])) / F(S[S_DOTPX] * up); F a = fract(u) - F(.5f), b = fract(v) - F(.5f), rr = vsqrt(a * a + b * b); F lvl = sat(F(1.f) - lum(col)) * F(C.sky[29]); F dt = sat((lvl * F(.62f) - rr) * F(S[S_DOTPX] * up) + F(.5f)); col = col * (F(1.f) - dt * F(.22f)); } }
    if (hit) {
      F z = F(1.f) / sel(hit, iz, F(1.f)); Px p; p.m = hit; p.P = O + dir * z; p.Vw = norm(dir * F(-1.f)); p.z = z; p.sx = sx; p.sy = sy; I T = loadu(&C.t[o]); I mat(0); I flg(0); V N, Ng, Rr, Tg(F(0.f), F(1.f), F(0.f)); F A[8]; V tint(F(1.f), F(1.f), F(1.f)); F tk(0.f); M todo = hit;
      while (todo) {
        int i0 = __builtin_ctz(todo); int di = ((int*)&dd)[i0]; M m = ieq(dd, I(di)) & todo; todo &= ~m; const Draw& D = C.dr[di];
        I t3 = T * I(3); const __m512i zi = _mm512_setzero_si512();
#define GI(base, idx) I(_mm512_mask_i32gather_epi32(zi, m, (idx).v, base, 4))
#define GF(base, idx) F(_mm512_mask_i32gather_ps(_mm512_setzero_ps(), m, (idx).v, base, 4))
        I a = GI(D.T, t3), b = GI(D.T + 1, t3), c = GI(D.T + 2, t3); I a3 = a * I(3), b3 = b * I(3), c3 = c * I(3); V Q = p.P; if (!D.ident) { const float* x = D.ix; Q = V(fma(p.P.x, F(x[0]), fma(p.P.y, F(x[1]), fma(p.P.z, F(x[2]), F(x[3])))), fma(p.P.x, F(x[4]), fma(p.P.y, F(x[5]), fma(p.P.z, F(x[6]), F(x[7])))), fma(p.P.x, F(x[8]), fma(p.P.y, F(x[9]), fma(p.P.z, F(x[10]), F(x[11]))))); }
        V v0(GF(D.P, a3), GF(D.P + 1, a3), GF(D.P + 2, a3)), v1(GF(D.P, b3), GF(D.P + 1, b3), GF(D.P + 2, b3)), v2(GF(D.P, c3), GF(D.P + 1, c3), GF(D.P + 2, c3)); V e1 = v1 - v0, e2 = v2 - v0, n = cross(e1, e2), w = Q - v0; F inn = F(1.f) / vmax(dot(n, n), F(1e-30f)); F u = clamp(dot(cross(w, e2), n) * inn, F(0.f), F(1.f)), v = clamp(dot(cross(e1, w), n) * inn, F(0.f), F(1.f)); F su = vmax(u + v, F(1.f)); u = u / su; v = v / su; F t = F(1.f) - u - v;
#define LERP(arr, off, ia, ib, ic) (GF(arr + off, ia) * t + GF(arr + off, ib) * u + GF(arr + off, ic) * v)
        V nn(LERP(D.N, 0, a3, b3, c3), LERP(D.N, 1, a3, b3, c3), LERP(D.N, 2, a3, b3, c3)); if (!D.ident) { const float* q = D.nx; nn = V(nn.x * F(q[0]) + nn.y * F(q[1]) + nn.z * F(q[2]), nn.x * F(q[3]) + nn.y * F(q[4]) + nn.z * F(q[5]), nn.x * F(q[6]) + nn.y * F(q[7]) + nn.z * F(q[8])); n = V(n.x * F(q[0]) + n.y * F(q[1]) + n.z * F(q[2]), n.x * F(q[3]) + n.y * F(q[4]) + n.z * F(q[5]), n.x * F(q[6]) + n.y * F(q[7]) + n.z * F(q[8])); }
        V rr = D.R ? V(LERP(D.R, 0, a3, b3, c3), LERP(D.R, 1, a3, b3, c3), LERP(D.R, 2, a3, b3, c3)) : Q; N = sel(m, nn, N); Ng = sel(m, n, Ng); Rr = sel(m, rr, Rr);
        if (D.A) { I a8 = a * I(8), b8 = b * I(8), c8 = c * I(8); if (D.flags & FIG) { V n0 = cross(e1, e2); F g0 = GF(D.A, a8), g1 = GF(D.A, b8) - g0, g2 = GF(D.A, c8) - g0; Tg = sel(m, cross(e2, n0) * g1 + cross(n0, e1) * g2, Tg); } for (int k = 0; k < 8; k++) A[k] = sel(m, LERP(D.A, k, a8, b8, c8), A[k]); } else { const float df[8] = {0, 0, 1, 0, 1, 1, 1, 0}; for (int k = 0; k < 8; k++) A[k] = sel(m, F(df[k]), A[k]); }
        I mm = D.TM ? GI(D.TM, T) : I(D.mat); mat = sel(m, mm, mat); oid = sel(m, I(D.oid), oid); flg = sel(m, I(D.flags), flg); tint = sel(m, V(F(D.tint[0]), F(D.tint[1]), F(D.tint[2])), tint); tk = sel(m, F(D.tint[3]), tk);
      }
      p.T = norm(Tg + V(F(0.f), F(1e-12f), F(0.f))); p.N = norm(N); p.Ng = norm(Ng); M bf = dot(p.Ng, p.Vw) < F(0.f); p.Ng = sel(bf, p.Ng * F(-1.f), p.Ng); M nf = dot(p.N, p.Ng) < F(0.f); p.N = sel(nf, p.N * F(-1.f), p.N); p.face = sel(bf, F(1.f), F(0.f)); p.R = Rr; for (int k = 0; k < 8; k++) p.A[k] = A[k]; F nv = sat(dot(p.Ng, p.Vw)); p.pw = z * F(1.f / K.fx) / vmax(nv, F(.25f));
      V L; F sh(1.f); { if (L0[0] < .5f) L = V(F(L0[1]), F(L0[2]), F(L0[3])); else L = norm(V(F(L0[1]), F(L0[2]), F(L0[3])) - p.P); int fs = (int)L0[8], ns = (int)L0[9]; if (fs >= 0) sh = shadowAt(C, fs, ns, p.P, p.Ng); } F att(1.f); if (L0[0] > .5f) { V dl = V(F(L0[1]), F(L0[2]), F(L0[3])) - p.P; F q = sat(F(1.f) - dot(dl, dl) * F(1.f / (L0[7] * L0[7]))); att = q; }
      M figm = hit & (M)_mm512_test_epi32_mask(flg.v, _mm512_set1_epi32(FIG)); const F figs = sel(figm, F(S[S_FKS]), F(0.f)); V FKd(S + S_FK), FLt(S + S_FLT), FDk(S + S_FDK); F shf(1.f); if (figm && S[S_FKS] > 0 && S[S_FSH] >= 0) shf = shadowAt(C, (int)S[S_FSH], 1, p.P, p.Ng);
      todo = hit; V fc = V(F(0.f), F(0.f), F(0.f)); F fi(0.f), fl(0.f); V fg(F(0.f), F(0.f), F(0.f)); V Nb = p.N;
      while (todo) {
        int i0 = __builtin_ctz(todo); int mi = ((int*)&mat)[i0]; M m = ieq(mat, I(mi)) & todo; todo &= ~m; const float* mt = C.mats + (size_t)mi * MAT; Surf s; s.flatn = F(0.f); surface(C, mt, p, s, S); s.c = mix(s.c, tint * lum(s.c) * F(1.6f), tk); V Ns = s.N; F ndl = dot(Ns, L);
        F pa = mt[M_PAINT] >= 0 ? F(mt[M_PAINT]) : F(S[S_PAINT]); F pn(0.f); if (mt[M_PAINT] > 0 || (mt[M_PAINT] < 0 && S[S_PAINT] > 0)) { pn = (fbm(p.R * F(S[S_PSC]), 3) - F(.5f)); }
        F shk = mt[M_NOSH] > 0 ? F(1.f) : sh; F k = ndl * att + (att - F(1.f)) * F(.35f) + pn * pa * F(.9f) - F(mt[M_SUB]); F e(S[S_SOFT] + .004f); F t1(S[S_T1]); F lit = smooth(t1 - e, t1 + e, k) * shk, half = smooth(t1 + F(S[S_HB]) - e * F(1.4f), t1 + F(S[S_HB]) + e * F(1.4f), k) * shk; half = mix(F(1.f), half, F(S[S_HBK]));
        // ambient: a little sky from above, a little ground from below, so shadows are not dead
        F hemi = Ns.y * F(.5f) + F(.5f); V shT = ST * (F(1.f - S[S_AMB]) + hemi * F(2.f * S[S_AMB])); F lf(0.f), kf(0.f);
        if (S[S_FKS] > 0 && (figm & m)) { kf = dot(Ns, FKd) + pn * pa * F(.5f) - F(mt[M_SUB]); lf = smooth(F(S[S_FT]) - e, F(S[S_FT]) + e, kf) * shf; F dp = smooth(F(-.60f), F(-.30f), kf); V ne = V(F(1.03f), F(1.f), F(.97f)) * lum(shT); V s2 = mix(shT, ne, F(S[S_FNT])); s2 = s2 * mix(FDk * mix(F(.84f), F(1.f), dp), FLt, lf); shT = mix(shT, s2, figs); }
        V tone = mix(shT, mix(MT, LT, half), lit); tone = mix(tone, V(F(1.f), F(1.f), F(1.f)), s.emit); V c = s.c * tone; if (mt[M_PAINT] != 0) c = c * (F(1.f) + pn * pa * F(.55f));
        // the other lights
        for (int i = 1; i < C.nl; i++) { const float* Lp = C.lights + i * LGT; V l; F a(1.f); if (Lp[0] < .5f) l = V(F(Lp[1]), F(Lp[2]), F(Lp[3])); else { V dl = V(F(Lp[1]), F(Lp[2]), F(Lp[3])) - p.P; F d2 = dot(dl, dl); a = sat(F(1.f) - d2 * F(1.f / (Lp[7] * Lp[7]))); if (!(a > F(0.f))) continue; l = dl * rsqrt(vmax(d2, F(1e-8f))); } F nd = dot(Ns, l) * F(.8f) + F(.2f); F q = nd * a; F ss(1.f); if (Lp[8] >= 0) ss = shadowAt(C, (int)Lp[8], (int)Lp[9], p.P, p.Ng); F st = (smooth(F(.10f) - e, F(.10f) + e, q) * F(.45f) + smooth(F(.42f) - e, F(.42f) + e, q) * F(.35f) + smooth(F(.68f) - e, F(.68f) + e, q) * F(.20f)) * ss; V add = V(F(Lp[4]), F(Lp[5]), F(Lp[6])) * st; c = c + (s.c * F(.85f) + V(F(.10f), F(.10f), F(.10f))) * add * (F(1.f) - s.emit); s.black = s.black - st * F(Lp[10]); }
        // a face near a window stays a face: past the knee the colour grows no more, and keeps its hue
        if (figm & m) { F mx = vmax(c.x, vmax(c.y, c.z)); F ov = vmax(mx - F(.86f), F(0.f)); F nm = vmin(mx, F(.86f)) + F(.125f) * (F(1.f) - vexp2(ov * F(-9.f))); F q = sel(figm & (mx > F(.86f)), nm / vmax(mx, F(1e-4f)), F(1.f)); c = c * q; }
        // highlight
        if (mt[M_GLOSS] > 0 ) { V h = norm(L + p.Vw); F sp = vpow(sat(dot(Ns, h)), s.gpow); F g = smooth(F(.50f), F(.56f), sp) * lit; c = c + (V(F(1.f), F(.98f), F(.94f)) - c) * (g * s.gloss); }
        // spotted blacks: solid in the dark, feathered with tapering strokes towards the light
        F cav = p.A[3], ao = p.A[2]; if (mt[M_FOLD] > 0 || (int)mt[M_KIND] == 18) ao = sel(p.face > F(.5f), vmin(ao, F(.30f)), ao); /* the inside of a sleeve, of a collar */ F kb = k - (F(1.f) - ao) * F(S[S_AO]) - s.black - (F(1.f) - shk) * F(S[S_CAST]); if (S[S_FKS] > 0) { F k2 = sel(lf > F(.5f), F(.55f), kf * F(.55f) + F(.16f)) - (F(1.f) - ao) * F(S[S_AO] * .8f) - s.black; kb = mix(kb, vmax(kb, k2), figs); } F fw(S[S_FW]), tb(S[S_TB]); F bk(0.f);
        if (mt[M_HATCH] >= 0 && S[S_HK] > 0) {
          F sp(S[S_HSP] * up); F lf = vlog2(F(1.f) / vmax(s.hpw * sp, F(1e-9f))); F oc = vfloor(lf), fr = lf - oc; F fq = vexp2(oc); F un = s.hu + (vnoise(p.R * F(7.f) * vmin(fq * F(.02f), F(1.f))) - F(.5f)) * F(S[S_HNOISE]) / fq; F u1 = un * fq; F ln = vfloor(u1); F rnd = hash1(ln, F(S[S_BOIL]), F(2.f)); F th = (tb + fw * (F(.55f) + F(.75f) * rnd) - kb) / fw; F tr = tri01(u1); F aa = s.hpw * fq * F(2.f); F l1 = sat((sat(th) - tr) / aa + F(.5f)) * smooth(F(0.f), F(.08f), th);
          F u2 = un * fq * F(2.f); F ln2 = vfloor(u2); F rn2 = hash1(ln2, F(S[S_BOIL]), F(5.f)); F th2 = (tb + fw * (F(.40f) + F(.6f) * rn2) - kb) / fw; F l2 = sat((sat(th2) - tri01(u2)) / (aa * F(2.f)) + F(.5f)) * smooth(F(0.f), F(.08f), th2); F hk = mix(l1, l2, smooth(F(.35f), F(.85f), fr)); F solid = smooth(tb + F(.02f), tb - F(.02f), kb); F hh = F(S[S_HK]) * (F(1.f) + F(mt[M_HATCH])); bk = vmax(solid, hk * sat(hh)); }
        F cv = smooth(F(.30f), F(.62f), cav - (F(1.f) - (F(1.f) - lit)) * F(.10f)); F tx = vmax(sat(s.tex), cv); 
        // rim light cuts into the blacks
        F rv = F(1.f) - sat(dot(Ns, p.Vw)); F rd = sat(dot(Ns, RD) * F(.75f) + F(.35f)); F rm = smooth(F(S[S_RTHR]) - F(.03f), F(S[S_RTHR]) + F(.03f), rv * rd) * s.rim * smooth(F(.30f), F(.62f), ao); c = mix(c, c * F(.35f) + RC * F(.9f), sat(rm)); bk = bk * (F(1.f) - sat(rm));
        // halftone in the shadows and in the half-lights
        if (S[S_DOT] > 0 && mt[M_DOT] >= 0) { F u = (sx * F(S[S_DC]) + sy * F(S[S_DS])) / F(S[S_DOTPX] * up), v = (sy * F(S[S_DC]) - sx * F(S[S_DS])) / F(S[S_DOTPX] * up); F a = fract(u) - F(.5f), b = fract(v) - F(.5f), rr = vsqrt(a * a + b * b); F lv = sat((t1 + F(.55f) - k) * F(.9f)) * lit * F(.55f) + (F(1.f) - lit) * F(.42f) * (F(1.f) - lf * figs * F(.85f)); F dt = sat((lv * F(.62f) - rr) * F(S[S_DOTPX] * up) + F(.5f)) * F(S[S_DOT]) * (F(1.f) - s.emit); c = c * (F(1.f) - dt * F(.30f)); }
        F ii = F(1.f) - (F(1.f) - bk) * (F(1.f) - tx); F wv = F(mt[M_LINE]) * mix(F(1.35f), F(.62f), smooth(F(-.35f), F(.75f), ndl)) * (F(.72f) + F(.56f) * vnoise(p.R * F(11.f) + V(F(S[S_BOIL] * 3.1f), F(0.f), F(0.f)))); 
        fc = sel(m, c, fc); fi = sel(m, ii, fi); fl = sel(m, wv, fl); fg = sel(m, s.glow, fg); if (mt[M_PART] != 0) oid = sel(m, oid + I((int)mt[M_PART]), oid);
      }
      // air between us and things
      F f = sat((z - F(S[S_FOG0])) / F(std::max(1e-3f, S[S_FOG1] - S[S_FOG0]))); f = (F(1.f) - (F(1.f) - f) * (F(1.f) - f)) * F(S[S_FOGM]); if (S[S_FOGH] > 0) { F hy = vexp2(vmax(p.P.y, F(0.f)) * F(-1.f / S[S_FOGH])); f = vmax(f, sat((z - F(S[S_FOG0])) / F(std::max(1e-3f, S[S_FOG1] - S[S_FOG0]))) * hy * F(S[S_FOGHC])); } fc = mix(fc, FC, f); fg = fg * (F(1.f) - f); F fa = F(1.f) - f * F(.85f);
      col = sel(hit, fc, col); ink = sel(hit, fi * fa, ink); lw = sel(hit, fl * fa, F(0.f)); glow = sel(hit, fg, glow); Nn = sel(hit, Nb, Nn); M nl = _mm512_test_epi32_mask(flg.v, _mm512_set1_epi32(NOLINE)); lw = sel(nl, F(0.f), lw); lw = sel(figm, lw, lw * F(S[S_BGLW])); storeu(&C.fig[o], sel(figm, F(1.f), F(0.f)));
    }
    if (!hit) storeu(&C.fig[o], F(0.f));
    storeu(&C.c[0][o], col.x); storeu(&C.c[1][o], col.y); storeu(&C.c[2][o], col.z); storeu(&C.ink[o], ink); storeu(&C.lw[o], lw); storeu(&C.oid[o], sel(hit, oid, I(0))); storeu(&C.n[0][o], Nn.x); storeu(&C.n[1][o], Nn.y); storeu(&C.n[2][o], Nn.z); (void)dotp;
    if (C.gl[0].size()) { storeu(&C.gl[0][o], glow.x); storeu(&C.gl[1][o], glow.y); storeu(&C.gl[2][o], glow.z); }
  }
}

// ================================================================ 4 · ink
static void contours(Ctx& C) {
  const int W = C.W, H = C.H; const float* S = C.sty; float up = W / 1920.f; const Cam& K = C.cam; std::fill(C.er.begin(), C.er.end(), 0.f); F base(S[S_LINE] * up), lmin(S[S_LMIN] * up), wld(S[S_LWORLD] * K.fx);
  for (int y = 1; y < H - 1; y++) for (int x = 0; x < W; x += 16) {
    size_t o = (size_t)y * W + x; F z = loadu(&C.z[o]); I id = loadu(&C.oid[o]); F nx = loadu(&C.n[0][o]), ny = loadu(&C.n[1][o]), nz = loadu(&C.n[2][o]), lw = loadu(&C.lw[o]); F rad = clamp(wld * z, lmin, base) * lw; F r(0.f); F iz = F(1.f) / vmax(z, F(1e-9f)); const F fgk = F(1.25f) * (F(1.f) + loadu(&C.fig[o]) * F(S[S_FSIL] - 1.f));
    // in view space: position of a pixel is ray * depth; compare with the plane through this one
    F vx = (ramp() + F(x + .5f - K.cx)) * F(1.f / K.fx), vy(( K.cy - y - .5f) / K.fy); V nv(nx * F(K.R[0]) + ny * F(K.R[1]) + nz * F(K.R[2]), nx * F(K.R[3]) + ny * F(K.R[4]) + nz * F(K.R[5]), nx * F(K.R[6]) + ny * F(K.R[7]) + nz * F(K.R[8])); F pd = (nv.x * vx + nv.y * vy + nv.z) * iz;
    const int ox[4] = {1, 0, -1, 0}, oy[4] = {0, 1, 0, -1};
    for (int k = 0; k < 4; k++) {
      if (x == 0 && ox[k] < 0) { } size_t q = o + oy[k] * W + ox[k]; if (q + 16 > C.z.size()) continue; F z2 = loadu(&C.z[q]); I id2 = loadu(&C.oid[q]); F iz2 = F(1.f) / vmax(z2, F(1e-9f)); M front = z >= z2; 
      M sil = _mm512_cmpneq_epi32_mask(shr(id, 8).v, shr(id2, 8).v) & front, prt = _mm512_cmpneq_epi32_mask(id.v, id2.v) & front & ~sil; F qx = vx + F(ox[k] / K.fx), qy = vy - F(oy[k] / K.fy); F d2 = (nv.x * qx + nv.y * qy + nv.z) * iz2; F gap = vabs(d2 - pd); M dep = (gap > iz * F(.012f)) & (z2 < z * F(.995f)) & ~sil & ~prt;
      F dn = nx * loadu(&C.n[0][q]) + ny * loadu(&C.n[1][q]) + nz * loadu(&C.n[2][q]); M cr = (dn < F(.62f)) & ~sil & ~prt & ~dep & (z2 > F(0.f)); r = vmax(r, sel(sil, rad * fgk, sel(prt, rad * F(.72f), sel(dep, rad * F(.86f), sel(cr, rad * F(.52f), F(0.f))))));
    }
    storeu(&C.er[o], r);
  }
  // grow each edge pixel into a round nib
  int Rm = (int)std::ceil(S[S_LINE] * up * 2.2f) + 1; if (Rm > 7) Rm = 7; std::fill(C.tmp.begin(), C.tmp.end(), 0.f); std::fill(C.tf.begin(), C.tf.end(), 0.f);
  const int Nb = 2 * Rm + 1; vector<float> nib((size_t)Nb * 16); vector<M> nm(Nb); for (int j = 0; j < Nb; j++) { nm[j] = 0; for (int i = 0; i < 16; i++) { float d = std::sqrt((float)((i - Rm) * (i - Rm) + (j - Rm) * (j - Rm))); nib[j * 16 + i] = d - .5f; if (i < Nb && d <= Rm) nm[j] |= (M)(1u << i); } }
  for (int y = 0; y < H; y++) {
    const float* e = &C.er[(size_t)y * W]; const float* fgp = &C.fig[(size_t)y * W]; const int j0 = std::max(0, Rm - y), j1 = std::min(Nb - 1, H - 1 - y + Rm);
    for (int x0 = 0; x0 < W; x0 += 16) { unsigned on = (M)(loadu(e + x0) > F(0.f)); while (on) {
      const int x = x0 + __builtin_ctz(on); on &= on - 1; const F r(e[x]), k(std::min(1.f, e[x] * 8.f)); M side = 0xFFFF; int xl = x - Rm; if (xl < 0) side = (M)(0xFFFFu << -xl); if (xl + 16 > W) side &= (M)(0xFFFFu >> std::min(15, xl + 16 - W));
      for (int j = j0; j <= j1; j++) { M m = nm[j] & side; float* t = (fgp[x] > .5f ? &C.tf[0] : &C.tmp[0]) + ((ptrdiff_t)(y - Rm + j) * W + xl); F v = sat(r - loadu(&nib[j * 16])) * k; _mm512_mask_storeu_ps(t, m, vmax(_mm512_maskz_loadu_ps(m, t), v).v); }
    } }
  }
  // smooth the stair-steps and pull the edge tight again
  vector<float>& KF = C.er; // from here on: whose ink it is (1 = a figure's)
  auto pull = [&](const float* p, int x, int l) { const float *a = p - W, *c = p + W; F q = (loadu(a + x + l) + loadu(a + x + 1) + loadu(c + x + l) + loadu(c + x + 1)) + F(2.f) * (loadu(a + x) + loadu(c + x) + loadu(p + x + l) + loadu(p + x + 1)) + F(4.f) * loadu(p + x); return smooth(F(.22f), F(.78f), q * F(1.f / 16.f)); };
  for (int y = 0; y < H; y++) { float *k = &C.ink[(size_t)y * W], *kf = &KF[(size_t)y * W]; const float* g = &C.fig[(size_t)y * W]; const bool in = y > 0 && y < H - 1; for (int x = 0; x < W; x += 16) { int l = x ? -1 : 0; F s1(0.f), s2(0.f); if (in) { s1 = pull(&C.tmp[(size_t)y * W], x, l); s2 = pull(&C.tf[(size_t)y * W], x, l); } F i0 = loadu(k + x), fo = loadu(g + x), t = F(1.f) - (F(1.f) - i0) * (F(1.f) - s1) * (F(1.f) - s2); storeu(kf + x, sat((s2 + i0 * fo * (F(1.f) - s2)) / vmax(t, F(1e-3f)))); storeu(k + x, t); } }
}

/** brush strokes: a tapering line through points in space, hidden by whatever stands in front */
static void strokes(Ctx& C, bool late) {
  const Cam& K = C.cam; int W = C.W, H = C.H; float up = W / 1920.f; const F R = ramp();
  for (auto& s : C.st) {
    if ((s.glow >= 2) != late) continue; const float* q = &C.sp[(size_t)s.a * 5]; vector<float> X(s.n), Y(s.n), Z(s.n), Rr(s.n), Al(s.n);
    for (int i = 0; i < s.n; i++) { float d[3] = {q[i * 5] - K.o[0], q[i * 5 + 1] - K.o[1], q[i * 5 + 2] - K.o[2]}; float vx = K.R[0] * d[0] + K.R[1] * d[1] + K.R[2] * d[2], vy = K.R[3] * d[0] + K.R[4] * d[1] + K.R[5] * d[2], vz = K.R[6] * d[0] + K.R[7] * d[1] + K.R[8] * d[2]; Z[i] = vz; if (vz > K.zn) { X[i] = K.cx + K.fx * vx / vz; Y[i] = K.cy - K.fy * vy / vz; } float w = q[i * 5 + 3]; Rr[i] = w >= 0 ? std::min(w * K.fx / std::max(vz, K.zn), q[i * 5 + 4] * up) : -w * up; Al[i] = 1; }
    for (int i = 0; i + 1 < s.n; i++) {
      if (Z[i] <= K.zn || Z[i + 1] <= K.zn) continue; float x0 = X[i], y0 = Y[i], x1 = X[i + 1], y1 = Y[i + 1], r0 = Rr[i], r1 = Rr[i + 1], rm = std::max(r0, r1) + 1.f; if (rm < 1.05f && s.glow == 0) { }
      int ix0 = std::max(0, (int)(std::min(x0, x1) - rm)), ix1 = std::min(W - 1, (int)(std::max(x0, x1) + rm + 1)), iy0 = std::max(0, (int)(std::min(y0, y1) - rm)), iy1 = std::min(H - 1, (int)(std::max(y0, y1) + rm + 1)); if (ix0 > ix1 || iy0 > iy1 || ix1 - ix0 > 3 * W) continue;
      float dx = x1 - x0, dy = y1 - y0, l2 = std::max(dx * dx + dy * dy, 1e-6f), iz0 = 1 / Z[i], iz1 = 1 / Z[i + 1], len = std::sqrt(l2);
      for (int y = iy0; y <= iy1; y++) {
        int xa = ix0, xb = ix1; if (len > 24 && std::fabs(dy) > 1e-3f) { float t0 = (y - y0 - rm) / dy, t1 = (y + 1 - y0 + rm) / dy; if (t0 > t1) std::swap(t0, t1); t0 = std::max(0.f, t0); t1 = std::min(1.f, t1); if (t0 > t1) { t0 = std::max(0.f, std::min(1.f, t0)); t1 = t0; } float ex = rm * len / std::fabs(dy); ex = std::min(ex, len + rm); float a = x0 + dx * t0, b = x0 + dx * t1; xa = std::max(ix0, (int)(std::min(a, b) - ex - 1)); xb = std::min(ix1, (int)(std::max(a, b) + ex + 1)); }
        for (int x = xa; x <= xb; x += 16) {
          int n = std::min(16, xb - x + 1); M m = n == 16 ? 0xFFFF : (M)((1u << n) - 1); size_t o = (size_t)y * W + x; F px = R + F(x + .5f - x0), py(y + .5f - y0); F t = sat((px * F(dx) + py * F(dy)) * F(1.f / l2)); F ex = px - t * F(dx), ey = py - t * F(dy); F d = vsqrt(ex * ex + ey * ey), r = mix(F(r0), F(r1), t); F cov = sat(r - d + F(.5f)) * sat(r * F(2.f)); F iz = mix(F(iz0), F(iz1), t); F zb = _mm512_maskz_loadu_ps(m, &C.z[o]); m &= (iz * F(1.f + s.bias) > zb) & (cov > F(0.f)); if (!m) continue; cov = cov * F(s.alpha);
          if (s.glow == 0) { F i0 = _mm512_maskz_loadu_ps(m, &C.ink[o]); i0 = F(1.f) - (F(1.f) - i0) * (F(1.f) - cov); _mm512_mask_storeu_ps(&C.ink[o], m, i0.v); }
          else { for (int k = 0; k < 3; k++) { F c = _mm512_maskz_loadu_ps(m, &C.c[k][o]); c = mix(c, F(s.col[k]), cov); _mm512_mask_storeu_ps(&C.c[k][o], m, c.v); if (s.glow & 1 && C.gl[0].size()) { F g = _mm512_maskz_loadu_ps(m, &C.gl[k][o]); _mm512_mask_storeu_ps(&C.gl[k][o], m, vmax(g, cov * F(s.col[k])).v); } } if (s.glow < 2) { F i0 = _mm512_maskz_loadu_ps(m, &C.ink[o]); _mm512_mask_storeu_ps(&C.ink[o], m, (i0 * (F(1.f) - cov)).v); } }
        }
      }
    }
  }
}

// ================================================================ 5 · effects, light spilling over the page
struct FxOut { V c; F a; V g; bool add; };
static void fxShade(const Ctx& C, const float* m, F u, F v, const F* A, V R, F sx, F sy, F pw, FxOut& o, V N, V Vw) {
  int kind = (int)m[M_KIND]; F t(m[M_TIME]); V c0 = K3(M_C0), c1 = K3(M_C1), c2 = K3(M_C2), c3 = K3(M_C3); const float* q = m + M_P0; o.add = false; o.g = V(F(0.f), F(0.f), F(0.f)); F al(m[M_ALPHA]); float up = C.W / 1920.f;
  switch (kind) {
    case 100: { // curtain of green light: hanging folds, crisp steps, dots at the hem. u along, v height 0..1
      F n = fbm(V(u * F(q[0]), t * F(.25f), F(1.f)), 3), n2 = vnoise(V(u * F(q[0] * 6.f), v * F(.6f) - t * F(.4f), t * F(.3f))); F top = F(.55f) + n * F(.7f); F b = smooth(F(0.f), F(.03f), v) * smooth(top, top * F(.35f), v); F ray = F(.45f) + F(.55f) * n2; F k = b * ray; F s = smooth(F(.10f), F(.14f), k) * F(.32f) + smooth(F(.26f), F(.30f), k) * F(.30f) + smooth(F(.46f), F(.50f), k) * F(.30f); F hem = smooth(F(.045f), F(.015f), v) * smooth(F(0.f), F(.008f), v); V c = mix(c0, c1, smooth(F(.2f), F(.6f), k)); c = mix(c, c2, hem); o.c = c; o.a = sat(s + hem * F(.8f)) * al; o.g = c * o.a * F(.55f); F dx = (sx * F(.966f) + sy * F(.259f)) / F(6.f * up), dy = (sy * F(.966f) - sx * F(.259f)) / F(6.f * up); F a = fract(dx) - F(.5f), bb = fract(dy) - F(.5f); F dt = sat((k * F(.75f) - vsqrt(a * a + bb * bb)) * F(6.f * up) + F(.5f)); o.a = o.a * (F(.72f) + F(.28f) * dt); break; }
    case 101: { // a tongue of flame: u across (-1..1), v up (0..1)
      F s = A[2]; F w = (fbm(V(u * F(1.3f) + s * F(17.f), v * F(2.2f) - t * F(q[0]), s * F(9.f)), 3) - F(.5f)) * F(1.7f) * (F(.25f) + v); F x = vabs(u + w); F body = (F(1.f) - v) * vsqrt(sat(v * F(6.f) + F(.12f))) * F(1.05f); F k = body - x; F e = F(.03f); F out = smooth(F(0.f) - e, F(0.f) + e, k); V c = mix(c3, c2, smooth(F(.08f) - e, F(.08f) + e, k)); c = mix(c, c1, smooth(F(.24f) - e, F(.24f) + e, k)); c = mix(c, c0, smooth(F(.44f) - e, F(.44f) + e, k)); F ln = smooth(F(.075f), F(.045f), k) * F(q[1]); o.c = mix(c, V(F(.10f), F(.03f), F(.02f)), ln); o.a = out * al * A[3]; o.g = c * o.a * F(q[2]); break; }
    case 102: { // smoke and steam: billows with a lit side. u,v in -1..1
      F s = A[2]; F r = vsqrt(u * u + v * v); F n = fbm(V(u * F(1.7f) + s * F(31.f), v * F(1.7f) - t * F(.35f), t * F(.22f) + s * F(7.f)), 4); F k = F(1.f) - r + (n - F(.5f)) * F(1.15f); F e(q[0]); F on = smooth(F(.22f), F(.22f) + e, k); F li = fbm(V(u * F(1.7f) + s * F(31.f) + F(q[1] * .16f), v * F(1.7f) - t * F(.35f) + F(q[2] * .16f), t * F(.22f) + s * F(7.f)), 4); F lt = smooth(F(-.015f), F(.03f), (n - li) + (u * F(-q[1]) + v * F(-q[2])) * F(-.10f)); o.c = mix(c1, c0, lt); F ed = smooth(F(.22f) + e + F(.05f), F(.22f) + e, k) * F(q[3]); o.c = mix(o.c, c2, ed); o.a = on * al * A[3]; break; }
    case 103: { // a shaft of light: v 0 at the source
      F e = smooth(F(1.f), F(.55f), vabs(u)); F dust = F(.75f) + F(.25f) * vnoise(R * F(3.f) + V(t * F(.2f), t * F(-.1f), F(0.f))); o.c = c0; o.a = e * (F(1.f) - v * F(q[0])) * dust * al; o.add = true; break; }
    case 104: { // round glow with a printed edge
      F r = vsqrt(u * u + v * v); F k = sat(F(1.f) - r); F a = fract((sx * F(.8f) + sy * F(.6f)) / F(7.f * up)) - F(.5f), b = fract((sy * F(.8f) - sx * F(.6f)) / F(7.f * up)) - F(.5f); F dt = sat((k * F(1.15f) - vsqrt(a * a + b * b) * F(1.1f)) * F(7.f * up) + F(.5f)); o.c = mix(c1, c0, k); o.a = (k * k * F(.6f) + dt * k * F(.6f)) * al; o.add = true; o.g = o.c * o.a * F(q[0]); break; }
    case 105: { // Kirby's energy: clusters of black dots eating a field of light
      V w(u * F(q[0]) + A[2] * F(13.f), v * F(q[0]) - t * F(q[1]), A[2] * F(5.f)); F b, id; V of; worley(V(w.x, w.y, F(.5f) + vfloor(t * F(q[2])) * F(3.f)), b, id, of); F r = vsqrt(of.x * of.x + of.y * of.y); F env = sat(F(1.f) - vsqrt(u * u + v * v)); F fld = sat(env * F(1.7f) + (fbm(w * F(.45f), 3) - F(.5f)) * F(1.5f)); F lit = smooth(F(.28f), F(.33f), fld); F rad = F(.14f) + id * F(.42f); F dk = smooth(rad, rad - F(.05f), r) * smooth(F(.88f), F(.40f), fld); o.c = mix(mix(c1, c0, smooth(F(.55f), F(.62f), fld)), V(F(.03f), F(.05f), F(.04f)), dk); o.a = vmax(lit, dk * smooth(F(.10f), F(.16f), fld)) * al * A[3]; o.g = mix(c1, c0, fld) * lit * (F(1.f) - dk) * al * F(q[3]); break; }
    case 106: { F a; const Tex& T = C.tex[(int)m[M_TEX]]; V c = tex3(T, u, v, &a); o.c = c * c0 * V(A[4], A[5], A[6]); o.a = a * al; o.g = o.c * o.a * F(m[M_GLOW]); break; }
    case 107: { // ribbon of pure light with an inked edge: u -1..1 across, v along
      F k = F(1.f) - vabs(u); F e = pw * F(q[0]) + F(.03f); o.c = mix(c1, c0, smooth(F(.35f), F(.45f), k)); o.a = smooth(F(0.f), e, k) * al * A[3]; o.g = c1 * o.a * F(q[1]); break; }
    case 108: { // glass, water seen through
      F f = F(1.f) - sat(vabs(dot(N, Vw))); F st = smooth(F(.62f), F(.65f), vnoise(V((u + v) * F(q[0]), F(1.f), F(4.f)))); o.c = mix(c0, c1, sat(f * f + st * F(q[1]))); o.a = sat(F(m[M_ALPHA]) + f * f * F(q[2]) + st * F(q[3])); break; }
    default: o.c = c0 * V(A[4], A[5], A[6]); o.a = al * A[3]; o.g = o.c * o.a * F(m[M_GLOW]); o.add = q[0] > .5f; break;
  }
}
static void effects(Ctx& C) {
  const Cam& K = C.cam; int W = C.W, H = C.H; const F Rm = ramp(); V O(F(K.o[0]), F(K.o[1]), F(K.o[2])), X(F(K.R[0]), F(K.R[1]), F(K.R[2])), Y(F(K.R[3]), F(K.R[4]), F(K.R[5])), Zz(F(K.R[6]), F(K.R[7]), F(K.R[8]));
  for (auto& D : C.dr) {
    if (!(D.flags & FXPASS)) continue; const float* m = C.mats + (size_t)D.mat * MAT; float soft = m[M_WET];
    for (int t = 0; t < D.nt; t++) {
      const int* id = D.T + t * 3; double vx[3], vy[3], vz[3]; bool bad = false; for (int i = 0; i < 3; i++) { const float* p = D.P + (size_t)id[i] * 3; float w[3]; if (D.ident) { w[0] = p[0]; w[1] = p[1]; w[2] = p[2]; } else for (int r = 0; r < 3; r++) w[r] = D.xf[r * 4] * p[0] + D.xf[r * 4 + 1] * p[1] + D.xf[r * 4 + 2] * p[2] + D.xf[r * 4 + 3]; double d[3] = {w[0] - K.o[0], w[1] - K.o[1], w[2] - K.o[2]}; vx[i] = K.R[0] * d[0] + K.R[1] * d[1] + K.R[2] * d[2]; vy[i] = K.R[3] * d[0] + K.R[4] * d[1] + K.R[5] * d[2]; vz[i] = K.R[6] * d[0] + K.R[7] * d[1] + K.R[8] * d[2]; if (vz[i] < K.zn) bad = true; } if (bad) continue;
      double x[3], y[3], iz[3]; for (int i = 0; i < 3; i++) { iz[i] = 1 / vz[i]; x[i] = K.cx + K.fx * vx[i] * iz[i]; y[i] = K.cy - K.fy * vy[i] * iz[i]; } int i1 = 1, i2 = 2; double ar = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0]); if (std::fabs(ar) < 1e-9) continue; if ((D.flags & CULL) && ar > 0) continue; if (ar < 0) { std::swap(i1, i2); ar = -ar; }
      double x0 = x[0], y0 = y[0], x1 = x[i1], y1 = y[i1], x2 = x[i2], y2 = y[i2]; int o3[3] = {0, i1, i2}; double mx = std::min(x0, std::min(x1, x2)), Mx = std::max(x0, std::max(x1, x2)), my = std::min(y0, std::min(y1, y2)), My = std::max(y0, std::max(y1, y2)); if (Mx < 0 || My < 0 || mx > W || my > H) continue; int ix0 = std::max(0, (int)std::ceil(mx - .5)), ix1 = std::min(W - 1, (int)std::floor(Mx - .5)), iy0 = std::max(0, (int)std::ceil(my - .5)), iy1 = std::min(H - 1, (int)std::floor(My - .5)); if (ix0 > ix1 || iy0 > iy1) continue;
      double a0 = -(y2 - y1), b0 = x2 - x1, a1 = -(y0 - y2), b1 = x0 - x2, a2 = -(y1 - y0), b2 = x1 - x0, ia = 1 / ar; float at[3][8], rp[3][3], nn[3][3]; for (int i = 0; i < 3; i++) { int v = id[o3[i]]; for (int k = 0; k < 8; k++) at[i][k] = D.A ? D.A[(size_t)v * 8 + k] : (k >= 2 ? 1.f : 0.f); for (int k = 0; k < 3; k++) { rp[i][k] = (D.R ? D.R : D.P)[(size_t)v * 3 + k]; nn[i][k] = D.N ? D.N[(size_t)v * 3 + k] : (k == 1); } }
      for (int yy = iy0; yy <= iy1; yy++) {
        double e0 = b0 * (yy + .5 - y1) + a0 * (ix0 + .5 - x1), e1 = b1 * (yy + .5 - y2) + a1 * (ix0 + .5 - x2), e2 = b2 * (yy + .5 - y0) + a2 * (ix0 + .5 - x0); int s = 0, e = ix1 - ix0; { double lo = 0, hi = e; const double ea[3] = {a0, a1, a2}, ee[3] = {e0, e1, e2}; for (int i = 0; i < 3; i++) { if (ea[i] > 1e-9) lo = std::max(lo, -ee[i] / ea[i]); else if (ea[i] < -1e-9) hi = std::min(hi, -ee[i] / ea[i]); else if (ee[i] < 0) hi = -1; } if (hi < lo) continue; s = std::max(0, (int)lo - 1); e = std::min(e, (int)hi + 1); }
        for (int xx = s; xx <= e; xx += 16) {
          M mk = (e - xx >= 15) ? (M)0xFFFF : (M)((1u << (e - xx + 1)) - 1); F q0 = Rm * F((float)a0) + F((float)(e0 + a0 * xx)), q1 = Rm * F((float)a1) + F((float)(e1 + a1 * xx)), q2 = Rm * F((float)a2) + F((float)(e2 + a2 * xx)); mk &= (q0 >= F(0.f)) & (q1 >= F(0.f)) & (q2 > F(0.f)); if (!mk) continue; F w0 = q0 * F((float)(ia * iz[o3[0]])), w1 = q1 * F((float)(ia * iz[o3[1]])), w2 = q2 * F((float)(ia * iz[o3[2]])); F iZ = w0 + w1 + w2; size_t o = (size_t)yy * W + ix0 + xx; F zb = _mm512_maskz_loadu_ps(mk, &C.z[o]); mk &= iZ > zb; if (!mk) continue; F z = F(1.f) / iZ; w0 = w0 * z; w1 = w1 * z; w2 = w2 * z; F A[8]; for (int k = 0; k < 8; k++) A[k] = w0 * F(at[0][k]) + w1 * F(at[1][k]) + w2 * F(at[2][k]); V R(w0 * F(rp[0][0]) + w1 * F(rp[1][0]) + w2 * F(rp[2][0]), w0 * F(rp[0][1]) + w1 * F(rp[1][1]) + w2 * F(rp[2][1]), w0 * F(rp[0][2]) + w1 * F(rp[1][2]) + w2 * F(rp[2][2])); V N(w0 * F(nn[0][0]) + w1 * F(nn[1][0]) + w2 * F(nn[2][0]), w0 * F(nn[0][1]) + w1 * F(nn[1][1]) + w2 * F(nn[2][1]), w0 * F(nn[0][2]) + w1 * F(nn[1][2]) + w2 * F(nn[2][2])); F sx = Rm + F(ix0 + xx + .5f), sy(yy + .5f); V dir = X * ((sx - F(K.cx)) * F(1.f / K.fx)) + Y * F((K.cy - yy - .5f) / K.fy) + Zz; FxOut f; fxShade(C, m, A[0], A[1], A, R, sx, sy, z * F(1.f / K.fx), f, norm(N), norm(dir)); F al = sat(f.a); if (soft > 0) { F zz = F(1.f) / vmax(zb, F(1e-9f)); al = al * sat((zz - z) * F(1.f / soft)); } const float* S = C.sty; if (m[M_FLAT] <= 0 && S[S_FOGM] > 0) { F fg = sat((z - F(S[S_FOG0])) / F(std::max(1e-3f, S[S_FOG1] - S[S_FOG0]))) * F(S[S_FOGM]); f.c = mix(f.c, V(S + S_FOGC), fg * F(.8f)); }
          const F cc[3] = {f.c.x, f.c.y, f.c.z}, gg[3] = {f.g.x, f.g.y, f.g.z}; for (int k = 0; k < 3; k++) { F c = _mm512_maskz_loadu_ps(mk, &C.c[k][o]); F n = f.add ? c + cc[k] * al * (F(1.f) - c * F(.35f)) : mix(c, cc[k], al); _mm512_mask_storeu_ps(&C.c[k][o], mk, n.v); if (C.gl[0].size()) { F g = _mm512_maskz_loadu_ps(mk, &C.gl[k][o]); _mm512_mask_storeu_ps(&C.gl[k][o], mk, (f.add ? g + gg[k] : mix(g, gg[k], al)).v); } }
        }
      }
    }
  }
}
static void boxblur(vector<float>& a, int w, int h, int r) { vector<float> t(std::max(w, h) + 1); vector<float> b(a.size()); float k = 1.f / (2 * r + 1); for (int y = 0; y < h; y++) { float* p = &a[(size_t)y * w]; float s = 0; for (int i = -r; i <= r; i++) s += p[std::max(0, std::min(w - 1, i))]; for (int x = 0; x < w; x++) { b[(size_t)y * w + x] = s * k; s += p[std::min(w - 1, x + r + 1)] - p[std::max(0, x - r)]; } } vector<float> s(w); for (int x = 0; x < w; x++) s[x] = 0; for (int i = -r; i <= r; i++) { const float* p = &b[(size_t)std::max(0, std::min(h - 1, i)) * w]; for (int x = 0; x < w; x++) s[x] += p[x]; } for (int y = 0; y < h; y++) { const float *p = &b[(size_t)std::min(h - 1, y + r + 1) * w], *q = &b[(size_t)std::max(0, y - r) * w]; float* d = &a[(size_t)y * w]; for (int x = 0; x < w; x++) { d[x] = s[x] * k; s[x] += p[x] - q[x]; } } }
static void glow(Ctx& C) {
  float K = C.sty[S_GLOWK]; if (K <= 0) return; const int D = 4, w = C.W / D, h = C.H / D; float up = C.W / 1920.f;
  for (int k = 0; k < 3; k++) { vector<float> a((size_t)w * h); float mx = 0; for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { float s = 0; for (int j = 0; j < D; j++) for (int i = 0; i < D; i++) s += C.gl[k][(size_t)(y * D + j) * C.W + x * D + i]; a[(size_t)y * w + x] = s / (D * D); mx = std::max(mx, s); } if (mx <= 0) continue; vector<float> b = a; int r1 = std::max(1, (int)(3 * up)), r2 = std::max(2, (int)(12 * up)); boxblur(a, w, h, r1); boxblur(a, w, h, r1); boxblur(b, w, h, r2); boxblur(b, w, h, r2); boxblur(b, w, h, r2);
    for (int y = 0; y < C.H; y++) { float fy = std::min(h - 1.001f, std::max(0.f, (y + .5f) / D - .5f)); int y0 = (int)fy; float ty = fy - y0; int y1 = std::min(h - 1, y0 + 1); for (int x = 0; x < C.W; x += 16) { F fx = clamp((ramp() + F(x + .5f)) * F(1.f / D) - F(.5f), F(0.f), F(w - 1.001f)); I x0 = toi(fx); F tx = fx - tof(x0); I x1 = x0 + I(1); const float *A0 = &a[(size_t)y0 * w], *A1 = &a[(size_t)y1 * w], *B0 = &b[(size_t)y0 * w], *B1 = &b[(size_t)y1 * w]; F ga = mix(mix(gather(A0, x0), gather(A0, x1), tx), mix(gather(A1, x0), gather(A1, x1), tx), F(ty)), gb = mix(mix(gather(B0, x0), gather(B0, x1), tx), mix(gather(B1, x0), gather(B1, x1), tx), F(ty)); F g = (ga * F(.55f) + gb * F(.85f)) * F(K); size_t o = (size_t)y * C.W + x; F c = loadu(&C.c[k][o]); storeu(&C.c[k][o], c + g * (F(1.f) - sat(c) * F(.75f))); } } }
}

// ================================================================ 6 · print
static void compose(Ctx& C) { // ink over colour, with the colour plates slightly out of register
  const float* S = C.sty; int W = C.W, H = C.H; float up = W / 1920.f; float r = S[S_REG] * up; V K(S + S_INK);
  if (r > 0.05f) { const int dx[3] = {(int)std::lround(r), 0, -(int)std::lround(r)}, dy[3] = {0, (int)std::lround(r * .5f), 0}; for (int k = 0; k < 3; k++) { if (!dx[k] && !dy[k]) continue; C.tmp = C.c[k]; for (int y = 0; y < H; y++) { int yy = std::min(H - 1, std::max(0, y + dy[k])); const float* s = &C.tmp[(size_t)yy * W]; float* d = &C.c[k][(size_t)y * W]; for (int x = 0; x < W; x++) d[x] = s[std::min(W - 1, std::max(0, x + dx[k]))]; } } }
  const F bi(S[S_BGINK]); for (size_t o = 0; o < (size_t)W * H; o += 16) { F i = sat(loadu(&C.ink[o])), wf = loadu(&C.er[o]); V c(loadu(&C.c[0][o]), loadu(&C.c[1][o]), loadu(&C.c[2][o])); V kk = mix(mix(K, c * F(.34f) + K * F(.12f), bi), K, wf); c = mix(c, kk, i); storeu(&C.c[0][o], c.x); storeu(&C.c[1][o], c.y); storeu(&C.c[2][o], c.z); if (C.gl[0].size()) for (int k = 0; k < 3; k++) storeu(&C.gl[k][o], loadu(&C.gl[k][o]) * (F(1.f) - i)); }
}
/** what is far behind (or right in front of) the one we look at goes out of focus: two blurs, each kept inside its own layer, so the figure never bleeds into the air around it */
static void focus(Ctx& C) {
  const float* S = C.sty; if (S[S_DFR] < .4f) return; const int D = 2, W = C.W, H = C.H, w = W / D, h = H / D; const float up = W / 1920.f, zf = S[S_DFZ], n = std::max(.05f, S[S_DFN]);
  auto coc = [&](F iz) { F q = F(1.f) - F(zf) * iz; return vmax(smooth(F(.16f), F(.16f + .46f / n), q), smooth(F(.30f), F(1.1f), q * F(-1.f)) * F(.8f)); };
  vector<float> A[4], B[4], K((size_t)W * H + 32); for (int k = 0; k < 4; k++) A[k].assign((size_t)w * h + 32, 0.f);
  for (size_t o = 0; o < (size_t)W * H; o += 16) storeu(&K[o], coc(loadu(&C.z[o])));
  for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { float q[4] = {0, 0, 0, 0}; for (int j = 0; j < D; j++) for (int i = 0; i < D; i++) { size_t o = (size_t)(y * D + j) * W + x * D + i; float v = K[o]; v = v > .22f ? 1.f : v * 4.5f; v += 1e-4f; for (int k = 0; k < 3; k++) q[k] += C.c[k][o] * v; q[3] += v; } for (int k = 0; k < 4; k++) A[k][(size_t)y * w + x] = q[k] * .25f; }
  for (int k = 0; k < 4; k++) { B[k] = A[k]; A[k].resize((size_t)w * h); B[k].resize((size_t)w * h); int r1 = std::max(1, (int)std::lround(S[S_DFR] * .32f * up / D)), r2 = std::max(2, (int)std::lround(S[S_DFR] * up / D)); boxblur(A[k], w, h, r1); boxblur(A[k], w, h, r1); boxblur(B[k], w, h, r2); boxblur(B[k], w, h, r2); }
  const float ms = S[S_MIS] * up; const float off[3] = {ms, 0.f, -ms};
  for (int y = 0; y < H; y++) { float fy = std::min(h - 1.001f, std::max(0.f, (y + .5f) / D - .5f)); int y0 = (int)fy; F ty(fy - y0); int y1 = std::min(h - 1, y0 + 1); for (int x = 0; x < W; x += 16) { size_t o = (size_t)y * W + x; F k = loadu(&K[o]); if (!(k > F(.004f))) continue; F ka = sat(k * F(2.f)), kb = sat(k * F(2.f) - F(1.f)); for (int c = 0; c < 3; c++) { F fx = clamp((ramp() + F(x + .5f) + k * F(off[c])) * F(1.f / D) - F(.5f), F(0.f), F(w - 1.001f)); I x0 = toi(fx); F tx = fx - tof(x0); I x1 = x0 + I(1); auto bl = [&](const vector<float>& a) { const float *p = &a[(size_t)y0 * w], *q = &a[(size_t)y1 * w]; return mix(mix(gather(p, x0), gather(p, x1), tx), mix(gather(q, x0), gather(q, x1), tx), ty); }; F s1 = bl(A[c]) / vmax(bl(A[3]), F(1e-5f)), s2 = bl(B[c]) / vmax(bl(B[3]), F(1e-5f)); F v = loadu(&C.c[c][o]); storeu(&C.c[c][o], mix(mix(v, s1, ka), s2, kb)); } } }
}
static void grade(Ctx& C, int seed) {
  const float* S = C.sty; int W = C.W, H = C.H; float up = W / 1920.f; V lift(S + S_LIFT), gain(S + S_GAIN);
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x += 16) { size_t o = (size_t)y * W + x; V c(loadu(&C.c[0][o]), loadu(&C.c[1][o]), loadu(&C.c[2][o])); c = c * F(S[S_EXPO]); F l = lum(c); c = mix(V(l, l, l), c, F(S[S_SAT])); c = (c - V(F(.5f), F(.5f), F(.5f))) * F(S[S_CON]) + V(F(.5f), F(.5f), F(.5f)); c = lift + c * (gain - lift); F sx = (ramp() + F(x + .5f)) * F(1.f / up), sy((y + .5f) / up); F g = vnoise(V(sx * F(.55f), sy * F(.55f), F(seed * 1.37f))) - F(.5f), g2 = vnoise(V(sx * F(.035f), sy * F(.05f), F(4.f))) - F(.5f); c = c * (F(1.f) + g * F(S[S_GRAIN]) + g2 * F(S[S_GRAIN] * .55f)); F ux = (sx - F(960.f)) * F(1.f / 960.f), uy = (sy - F(H / up * .5f)) * F(1.f / 960.f); F vg = F(1.f) - F(S[S_VIG]) * smooth(F(.55f), F(1.45f), ux * ux + uy * uy * F(1.6f)); c = c * vg; storeu(&C.c[0][o], c.x); storeu(&C.c[1][o], c.y); storeu(&C.c[2][o], c.z); }
}
static void reduce(Ctx& C, unsigned char* out, int w, int h) { // area average to the final size
  float kx = C.W / (float)w, ky = C.H / (float)h; vector<float> acc((size_t)w * 3); vector<int> xa(w), xb(w); vector<float> fa(w), fb(w); for (int x = 0; x < w; x++) { float a = x * kx, b = (x + 1) * kx; xa[x] = (int)a; xb[x] = std::min(C.W - 1, (int)std::ceil(b) - 1); fa[x] = xa[x] + 1 - a; fb[x] = b - xb[x]; if (xa[x] == xb[x]) { fa[x] = b - a; } }
  for (int y = 0; y < h; y++) { std::fill(acc.begin(), acc.end(), 0.f); float a = y * ky, b = (y + 1) * ky; int y0 = (int)a, y1 = std::min(C.H - 1, (int)std::ceil(b) - 1); float tw = 0; for (int j = y0; j <= y1; j++) { float wy = (y0 == y1) ? b - a : (j == y0 ? y0 + 1 - a : (j == y1 ? b - y1 : 1.f)); tw += wy; for (int k = 0; k < 3; k++) { const float* s = &C.c[k][(size_t)j * C.W]; for (int x = 0; x < w; x++) { float v; if (xa[x] == xb[x]) v = s[xa[x]] * fa[x]; else { v = s[xa[x]] * fa[x] + s[xb[x]] * fb[x]; for (int i = xa[x] + 1; i < xb[x]; i++) v += s[i]; } acc[x * 3 + k] += v * wy; } } } float n = 255.f / (tw * kx); unsigned char* d = out + (size_t)y * w * 3; for (int x = 0; x < w * 3; x++) { float v = acc[x] * n; d[x] = (unsigned char)(v < 0 ? 0 : v > 255 ? 255 : v + .5f); } }
}

// ================================================================ the door to Python
extern "C" {
Ctx* ink_new(int W, int H) { return new Ctx(W, H); }
void ink_free(Ctx* C) { delete C; }
void ink_begin(Ctx* C) { C->dr.clear(); C->tex.clear(); C->st.clear(); C->sp.clear(); C->nsh = 0; C->nl = 0; }
void ink_camera(Ctx* C, const float* R, const float* o, float fx, float fy, float cx, float cy, float zn) { memcpy(C->cam.R, R, 36); memcpy(C->cam.o, o, 12); C->cam.fx = fx; C->cam.fy = fy; C->cam.cx = cx; C->cam.cy = cy; C->cam.zn = zn; }
void ink_materials(Ctx* C, const float* m, int n) { C->mats = m; C->nmat = n; }
int ink_texture(Ctx* C, const float* d, int w, int h) { C->tex.push_back({d, w, h, 4}); return (int)C->tex.size() - 1; }
void ink_draw(Ctx* C, int nv, const float* P, const float* N, const float* R, const float* A, int nt, const int* T, const int* TM, int mat, int oid, int flags, const float* xf, const float* tint) {
  Draw D; D.nv = nv; D.P = P; D.N = N; D.R = R; D.A = A; D.nt = nt; D.T = T; D.TM = TM; D.mat = mat; D.oid = oid << 8; D.flags = flags; D.ident = xf == 0; for (int i = 0; i < 4; i++) D.tint[i] = tint ? tint[i] : (i < 3 ? 1.f : 0.f);
  if (xf) { memcpy(D.xf, xf, 48); const float* a = xf; double d = a[0] * (double)(a[5] * a[10] - a[6] * a[9]) - a[1] * (double)(a[4] * a[10] - a[6] * a[8]) + a[2] * (double)(a[4] * a[9] - a[5] * a[8]); double i = d != 0 ? 1 / d : 0; float* q = D.ix; q[0] = (a[5] * a[10] - a[6] * a[9]) * i; q[1] = (a[2] * a[9] - a[1] * a[10]) * i; q[2] = (a[1] * a[6] - a[2] * a[5]) * i; q[4] = (a[6] * a[8] - a[4] * a[10]) * i; q[5] = (a[0] * a[10] - a[2] * a[8]) * i; q[6] = (a[2] * a[4] - a[0] * a[6]) * i; q[8] = (a[4] * a[9] - a[5] * a[8]) * i; q[9] = (a[1] * a[8] - a[0] * a[9]) * i; q[10] = (a[0] * a[5] - a[1] * a[4]) * i; for (int r = 0; r < 3; r++) q[r * 4 + 3] = -(q[r * 4] * a[3] + q[r * 4 + 1] * a[7] + q[r * 4 + 2] * a[11]); float sg = d < 0 ? -1.f : 1.f; for (int r = 0; r < 3; r++) for (int c = 0; c < 3; c++) D.nx[r * 3 + c] = q[c * 4 + r] * sg; }
  C->dr.push_back(D);
}
/** many copies of one mesh: x holds n rows of 12 (transform) + 4 (tint) */
void ink_draw_many(Ctx* C, int nv, const float* P, const float* N, const float* R, const float* A, int nt, const int* T, const int* TM, int mat, int oid, int flags, const float* x, int n, int oidstep) { for (int i = 0; i < n; i++) ink_draw(C, nv, P, N, R, A, nt, T, TM, mat, oid + i * oidstep, flags, x + i * 16, x + i * 16 + 12); }
void ink_strokes(Ctx* C, int ns, const int* len, const float* pts, const float* col, const float* bias, const int* glow) { int a = (int)C->sp.size() / 5; size_t tot = 0; for (int i = 0; i < ns; i++) { Stroke s; s.a = a; s.n = len[i]; a += len[i]; tot += len[i]; memcpy(s.col, col + i * 4, 12); s.alpha = col[i * 4 + 3]; s.bias = bias[i]; s.glow = glow[i]; C->st.push_back(s); } C->sp.insert(C->sp.end(), pts, pts + tot * 5); }
void ink_style(Ctx* C, const float* s, const float* sky) { memcpy(C->sty, s, sizeof(C->sty)); memcpy(C->sky, sky, sizeof(C->sky)); }
void ink_lights(Ctx* C, const float* l, int n) { C->nl = n; memcpy(C->lights, l, n * LGT * 4); }
/** f: pixels per unit (parallel) or focal length in texels (perspective) */
void ink_shadow(Ctx* C, int S, const float* R, const float* o, float f, float zn, float zr, int persp, float bias) { if (C->nsh >= (int)C->sh.size()) C->sh.emplace_back(); Shadow& s = C->sh[C->nsh++]; s.S = S; memcpy(s.R, R, 36); memcpy(s.o, o, 12); s.f = f; s.zn = zn; s.zr = zr; s.only = persp & 2; persp &= 1; s.persp = persp; s.texel = persp ? 0.012f : 1.f / f; s.bias = bias; }
void ink_render(Ctx* C, unsigned char* out, int w, int h, int seed, int wantGlow) {
  double t0 = now(); size_t N = (size_t)C->W * C->H; std::fill(C->z.begin(), C->z.end(), 0.f); std::fill(C->d.begin(), C->d.end(), -1);
  for (int k = 0; k < 3; k++) { if (wantGlow) C->gl[k].assign(N + 64, 0.f); else C->gl[k].clear(); }
  Proj P; memcpy(P.R, C->cam.R, 36); memcpy(P.o, C->cam.o, 12); P.fx = C->cam.fx; P.fy = C->cam.fy; P.cx = C->cam.cx; P.cy = C->cam.cy; P.zn = C->cam.zn; P.izr = 0; P.persp = true; P.W = C->W; P.H = C->H;
  for (size_t i = 0; i < C->dr.size(); i++) if (!(C->dr[i].flags & (SHADOWONLY | FXPASS))) rasterDraw<true>(*C, C->dr[i], (int)i, P, C->z.data(), C->t.data(), C->d.data());
  double t1 = now(); if ((int)C->still.size() < C->nsh) C->still.resize(C->nsh); vector<size_t> who; for (auto& D : C->dr) if ((D.flags & STATIC) && !(D.flags & (NOCAST | FXPASS))) { size_t q = 1469598103934665603ull; auto mixin = [&](size_t v) { q = (q ^ v) * 1099511628211ull; q ^= q >> 29; }; mixin((size_t)D.P); mixin((size_t)D.nt); if (!D.ident) for (int i = 0; i < 12; i++) { unsigned v; memcpy(&v, D.xf + i, 4); mixin(v); } who.push_back(q); }
  for (int s = 0; s < C->nsh; s++) {
    Shadow& S = C->sh[s]; Still& K = C->still[s]; size_t NS = (size_t)S.S * S.S + 64; Proj Q; memcpy(Q.R, S.R, 36); memcpy(Q.o, S.o, 12); Q.fx = Q.fy = S.f; Q.cx = Q.cy = S.S * .5f; Q.zn = S.zn; Q.izr = 1.f / S.zr; Q.persp = S.persp; Q.W = Q.H = S.S;
    auto cast = [&](bool st) { for (auto& D : C->dr) if (!(D.flags & (NOCAST | FXPASS)) && ((D.flags & STATIC) != 0) == st && (!S.only || (D.flags & FIG))) { Draw E = D; E.flags &= ~CULL; rasterDraw<false>(*C, E, 0, Q, S.z.data(), 0, 0); } };
    vector<float> key = {(float)S.S, S.f, S.zn, S.zr, (float)S.persp}; key.insert(key.end(), S.R, S.R + 9); key.insert(key.end(), S.o, S.o + 3); S.z.resize(NS);
    if (who.size() && K.key == key && K.who == who) memcpy(S.z.data(), K.z.data(), NS * 4); else { std::fill(S.z.begin(), S.z.end(), 0.f); cast(true); if (who.size()) { K.key = key; K.who = who; K.z = S.z; } }
    cast(false);
  }
  double t2 = now(); paint(*C); double t3 = now(); contours(*C); strokes(*C, false); double t4 = now(); compose(*C); effects(*C); strokes(*C, true); focus(*C); if (wantGlow && C->sty[S_BLOOM] > 0) for (int k = 0; k < 3; k++) for (size_t o = 0; o < N; o += 16) storeu(&C->gl[k][o], loadu(&C->gl[k][o]) + vmax(F(0.f), loadu(&C->c[k][o]) - F(.80f)) * F(C->sty[S_BLOOM])); if (wantGlow) glow(*C); double t5 = now(); grade(*C, seed); reduce(*C, out, w, h); double t6 = now(); C->ms[0] = t1 - t0; C->ms[1] = t2 - t1; C->ms[2] = t3 - t2; C->ms[3] = t4 - t3; C->ms[4] = t5 - t4; C->ms[5] = t6 - t5;
}
/** the same drawing seen from a camera that moved a hair: every pixel follows its own depth. -> stat: largest move (px), largest tear between neighbours (px of the final page) */
void ink_warp(Ctx* C, const float* Rn, const float* on, float fx, float fy, float cx, float cy, unsigned char* out, int w, int h, float* stat) {
  const Cam& K = C->cam; const int W = C->W, H = C->H; const float kx = W / (float)w, ky = H / (float)h; float A[9], b[3]; // old view -> new view
  for (int r = 0; r < 3; r++) { for (int c = 0; c < 3; c++) A[r * 3 + c] = Rn[r * 3] * K.R[c * 3] + Rn[r * 3 + 1] * K.R[c * 3 + 1] + Rn[r * 3 + 2] * K.R[c * 3 + 2]; b[r] = Rn[r * 3] * (K.o[0] - on[0]) + Rn[r * 3 + 1] * (K.o[1] - on[1]) + Rn[r * 3 + 2] * (K.o[2] - on[2]); }
  F big(0.f), tear(0.f); const F R = ramp(); vector<float> px((size_t)w + 32), py((size_t)w + 32), lx((size_t)w + 32, 0.f), ly((size_t)w + 32, 0.f); vector<float> row[3]; for (auto& q : row) q.resize((size_t)w + 32); const F hx(kx * .5f), hy(ky * .5f), X1(W - 1.001f), Y1(H - 1.001f);
  for (int y = 0; y < h; y++) {
    F ty((y + .5f) * ky);
    for (int x = 0; x < w; x += 16) {
      F tx = (R + F(x + .5f)) * F(kx), ux = tx, uy = ty;
      for (int it = 0; it < 3; it++) { // where was, in the old drawing, what now stands here
        I o = toi(clamp(uy, F(0.f), Y1)) * I(W) + toi(clamp(ux, F(0.f), X1)); F iz = gather(C->z.data(), o); F vx = (ux - F(K.cx)) * F(1.f / K.fx), vy = (F(K.cy) - uy) * F(1.f / K.fy); F X = vx * F(A[0]) + vy * F(A[1]) + F(A[2]) + iz * F(b[0]), Y = vx * F(A[3]) + vy * F(A[4]) + F(A[5]) + iz * F(b[1]), Z = vmax(vx * F(A[6]) + vy * F(A[7]) + F(A[8]) + iz * F(b[2]), F(1e-4f)); F iZ = F(1.f) / Z; ux = ux + (tx - (F(cx) + F(fx) * X * iZ)); uy = uy + (ty - (F(cy) - F(fy) * Y * iZ)); }
      storeu(&px[x], ux); storeu(&py[x], uy);
    }
    for (int x = 0; x < w; x += 16) {
      M in = w - x >= 16 ? (M)0xFFFF : (M)((1u << (w - x)) - 1); F tx = (R + F(x + .5f)) * F(kx), ux = loadu(&px[x]), uy = loadu(&py[x]), mx = ux - tx, my = uy - ty; big = _mm512_mask_max_ps(big.v, in, big.v, vmax(vabs(mx), vabs(my)).v); if (y) tear = _mm512_mask_max_ps(tear.v, in, tear.v, vmax(vabs(mx - loadu(&lx[x])), vabs(my - loadu(&ly[x]))).v); storeu(&lx[x], mx); storeu(&ly[x], my);
      F ax = clamp(ux - hx, F(0.f), F(W - kx - .001f)), ay = clamp(uy - hy, F(0.f), F(H - ky - .001f)); F fxl = vfloor(ax), fyl = vfloor(ay); F bx = ax + F(kx), by = ay + F(ky); const F wx[3] = {fxl + F(1.f) - ax, vmin(F(1.f), vmax(F(0.f), bx - fxl - F(1.f))), vmax(F(0.f), bx - fxl - F(2.f))}, wy[3] = {fyl + F(1.f) - ay, vmin(F(1.f), vmax(F(0.f), by - fyl - F(1.f))), vmax(F(0.f), by - fyl - F(2.f))}; I o0 = toi(fyl) * I(W) + toi(fxl); F s[3] = {F(0.f), F(0.f), F(0.f)};
      for (int j = 0; j < 3; j++) for (int i = 0; i < 3; i++) { F q = wx[i] * wy[j]; M m = q > F(0.f); m &= in; if (!m) continue; I o = o0 + I(j * W + i); for (int k = 0; k < 3; k++) s[k] = s[k] + q * F(_mm512_mask_i32gather_ps(_mm512_setzero_ps(), m, o.v, C->c[k].data(), 4)); }
      for (int k = 0; k < 3; k++) storeu(&row[k][x], clamp(s[k] * F(255.f / (kx * ky)) + F(.5f), F(0.f), F(255.f)));
    }
    unsigned char* d = out + (size_t)y * w * 3; for (int x = 0; x < w; x++) { d[x * 3] = (unsigned char)row[0][x]; d[x * 3 + 1] = (unsigned char)row[1][x]; d[x * 3 + 2] = (unsigned char)row[2][x]; }
  }
  stat[0] = _mm512_reduce_max_ps(big.v) / kx; stat[1] = _mm512_reduce_max_ps(tear.v) / kx;
}
void ink_times(Ctx* C, float* o) { memcpy(o, C->ms, 24); }
void ink_ids(Ctx* C, int* o) { memcpy(o, C->oid.data(), (size_t)C->W * C->H * 4); }
void ink_depth(Ctx* C, float* o) { memcpy(o, C->z.data(), (size_t)C->W * C->H * 4); }

/** skinning: up to 8 bones a vertex */
void ink_skin(int nv, const float* P, const float* N, const int* bi, const float* bw, int nb, const float* M4, float* oP, float* oN) {
  for (int i = 0; i < nv; i++) { float m[12] = {0}; for (int k = 0; k < nb; k++) { float w = bw[i * nb + k]; if (w <= 0) continue; const float* b = M4 + (size_t)bi[i * nb + k] * 12; for (int j = 0; j < 12; j++) m[j] += w * b[j]; } const float *p = P + i * 3, *n = N + i * 3; for (int r = 0; r < 3; r++) { oP[i * 3 + r] = m[r * 4] * p[0] + m[r * 4 + 1] * p[1] + m[r * 4 + 2] * p[2] + m[r * 4 + 3]; oN[i * 3 + r] = m[r * 4] * n[0] + m[r * 4 + 1] * n[1] + m[r * 4 + 2] * n[2]; } }
}
/** cloth that wrinkles where the body presses it: every triangle knows how much shorter it has become along the thread (A0); there the ridges rise, where it is pulled they lie flat.
    n0: vertices of the cloth proper, the others (the hem) go where own[] says. oP, oN come in skinned and go out draped; oA: cavity (the ink in the valleys) and mask are written */
void ink_drape(int nv, int n0, const float* R, const float* A, const float* pat, const float* val, const int* own, int nt, const int* T, float amp, float base, float gain, float* P, float* N, float* oA) {
  vector<float> c(nv, 0.f), w(nv, 1e-9f), q(nv);
  for (int t = 0; t < nt; t++) { const int *v = T + t * 3; if (v[0] >= n0 || v[1] >= n0 || v[2] >= n0) continue; const float *r0 = R + v[0] * 3, *r1 = R + v[1] * 3, *r2 = R + v[2] * 3, *p0 = P + v[0] * 3, *p1 = P + v[1] * 3, *p2 = P + v[2] * 3; float g11 = 0, g12 = 0, g22 = 0; for (int k = 0; k < 3; k++) { float a = r1[k] - r0[k], b = r2[k] - r0[k]; g11 += a * a; g12 += a * b; g22 += b * b; }
    float dt = g11 * g22 - g12 * g12; if (dt < 1e-16f) continue; float f1 = A[v[1] * 8] - A[v[0] * 8], f2 = A[v[2] * 8] - A[v[0] * 8], a = (g22 * f1 - g12 * f2) / dt, b = (g11 * f2 - g12 * f1) / dt, g2 = a * f1 + b * f2; if (g2 < 1e-9f) continue; float l = 0; for (int k = 0; k < 3; k++) { float d = a * (p1[k] - p0[k]) + b * (p2[k] - p0[k]); l += d * d; } float s = 1.f - std::sqrt(l / g2), ar = std::sqrt(dt); s = std::max(-.5f, std::min(.8f, s)); for (int k = 0; k < 3; k++) { c[v[k]] += s * ar; w[v[k]] += ar; } }
  for (int i = 0; i < n0; i++) c[i] /= w[i];
  for (int it = 0; it < 4; it++) { std::fill(q.begin(), q.end(), 0.f); std::fill(w.begin(), w.end(), 1e-9f); for (int t = 0; t < nt; t++) { const int* v = T + t * 3; if (v[0] >= n0 || v[1] >= n0 || v[2] >= n0) continue; float m = (c[v[0]] + c[v[1]] + c[v[2]]) / 3; for (int k = 0; k < 3; k++) { q[v[k]] += m; w[v[k]] += 1; } } for (int i = 0; i < n0; i++) c[i] = q[i] / w[i]; }
  vector<float> mk(nv); memcpy(oA, A, (size_t)nv * 32);
  for (int i = 0; i < n0; i++) { float k = base * A[i * 8 + 7] + gain * std::max(0.f, c[i] - .015f) - 2.2f * std::max(0.f, -c[i] - .03f); k = std::max(0.f, std::min(1.35f, k)) * pat[i]; mk[i] = k; float d = amp * k; for (int j = 0; j < 3; j++) P[i * 3 + j] += N[i * 3 + j] * d; oA[i * 8 + 7] = k; }
  for (int i = n0; i < nv; i++) { int o = own[i]; float d = amp * mk[o]; for (int j = 0; j < 3; j++) P[i * 3 + j] += N[o * 3 + j] * d; oA[i * 8 + 7] = 0; }
}
/** how much sky each vertex sees (cosine weighted), from n directions */
void ink_ao(int nv, const float* P, const float* N, int nt, const int* T, int n, int S, float bias, float* out) {
  Ctx C(16, 16); float lo[3] = {1e30f, 1e30f, 1e30f}, hi[3] = {-1e30f, -1e30f, -1e30f}; for (int i = 0; i < nv; i++) for (int k = 0; k < 3; k++) { lo[k] = std::min(lo[k], P[i * 3 + k]); hi[k] = std::max(hi[k], P[i * 3 + k]); } float c[3], r = 0; for (int k = 0; k < 3; k++) { c[k] = (lo[k] + hi[k]) * .5f; r += (hi[k] - lo[k]) * (hi[k] - lo[k]); } r = std::sqrt(r) * .5f + 1e-4f; vector<float> z((size_t)S * S + 64); vector<float> acc(nv, 0.f), tot(nv, 1e-6f); Draw D; memset(&D, 0, sizeof D); D.P = P; D.N = N; D.T = T; D.nv = nv; D.nt = nt; D.ident = true;
  for (int i = 0; i < n; i++) { float y = 1 - 2 * (i + .5f) / n, q = std::sqrt(std::max(0.f, 1 - y * y)), a = i * 2.39996323f; float d[3] = {q * std::cos(a), y, q * std::sin(a)}; float f[3] = {-d[0], -d[1], -d[2]}, u0[3] = {0, 1, 0}; if (std::fabs(d[1]) > .9f) { u0[1] = 0; u0[2] = 1; } float x[3] = {f[1] * u0[2] - f[2] * u0[1], f[2] * u0[0] - f[0] * u0[2], f[0] * u0[1] - f[1] * u0[0]}; float l = std::sqrt(x[0] * x[0] + x[1] * x[1] + x[2] * x[2]); for (float& e : x) e /= l; float v[3] = {x[1] * f[2] - x[2] * f[1], x[2] * f[0] - x[0] * f[2], x[0] * f[1] - x[1] * f[0]};
    Proj Q; memcpy(Q.R, x, 12); memcpy(Q.R + 3, v, 12); memcpy(Q.R + 6, f, 12); for (int k = 0; k < 3; k++) Q.o[k] = c[k] + d[k] * r * 1.01f; Q.fx = Q.fy = S * .5f / r; Q.cx = Q.cy = S * .5f; Q.zn = 0; Q.izr = 1 / (r * 2.05f); Q.persp = false; Q.W = Q.H = S; std::fill(z.begin(), z.end(), 0.f); rasterDraw<false>(C, D, 0, Q, z.data(), 0, 0);
    for (int j = 0; j < nv; j++) { const float *p = P + j * 3, *m = N + j * 3; float w = m[0] * d[0] + m[1] * d[1] + m[2] * d[2]; if (w <= 0) continue; float e[3]; for (int k = 0; k < 3; k++) e[k] = p[k] + m[k] * bias - Q.o[k]; float X = e[0] * x[0] + e[1] * x[1] + e[2] * x[2], Y = e[0] * v[0] + e[1] * v[1] + e[2] * v[2], Z = e[0] * f[0] + e[1] * f[1] + e[2] * f[2]; int ix = (int)(Q.cx + Q.fx * X), iy = (int)(Q.cy - Q.fy * Y); ix = std::max(0, std::min(S - 1, ix)); iy = std::max(0, std::min(S - 1, iy)); tot[j] += w; if (z[(size_t)iy * S + ix] <= 1 - Z * Q.izr + bias * Q.izr) acc[j] += w; } }
  for (int j = 0; j < nv; j++) out[j] = acc[j] / tot[j];
}
void ink_normals(int nv, const float* P, int nt, const int* T, float* N) {
  memset(N, 0, (size_t)nv * 12); for (int t = 0; t < nt; t++) { const float *a = P + T[t * 3] * 3, *b = P + T[t * 3 + 1] * 3, *c = P + T[t * 3 + 2] * 3; float u[3] = {b[0] - a[0], b[1] - a[1], b[2] - a[2]}, v[3] = {c[0] - a[0], c[1] - a[1], c[2] - a[2]}, n[3] = {u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]}; for (int k = 0; k < 3; k++) { float* q = N + T[t * 3 + k] * 3; q[0] += n[0]; q[1] += n[1]; q[2] += n[2]; } }
  for (int i = 0; i < nv; i++) { float* q = N + i * 3; float l = std::sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2]); if (l > 1e-20f) { l = 1 / l; q[0] *= l; q[1] *= l; q[2] *= l; } else q[1] = 1; }
}
}
