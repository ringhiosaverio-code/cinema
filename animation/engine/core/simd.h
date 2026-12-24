// INCHIOSTRO · sixteen pixels at a time (AVX-512)
#pragma once
#if defined(__AVX512F__) && !defined(OTTO)
#include <immintrin.h>
#else
#include "simd8.h"
#endif
#include <cmath>
#include <cstdint>
#include <algorithm>

struct F { __m512 v; F() {} F(__m512 a) : v(a) {} F(float a) : v(_mm512_set1_ps(a)) {} };
struct I { __m512i v; I() {} I(__m512i a) : v(a) {} I(int a) : v(_mm512_set1_epi32(a)) {} };
typedef __mmask16 M;

inline F operator+(F a, F b) { return _mm512_add_ps(a.v, b.v); }
inline F operator-(F a, F b) { return _mm512_sub_ps(a.v, b.v); }
inline F operator*(F a, F b) { return _mm512_mul_ps(a.v, b.v); }
inline F operator/(F a, F b) { return _mm512_div_ps(a.v, b.v); }
inline F operator-(F a) { return _mm512_xor_ps(a.v, _mm512_set1_ps(-0.f)); }
inline F& operator+=(F& a, F b) { a = a + b; return a; }
inline F& operator-=(F& a, F b) { a = a - b; return a; }
inline F& operator*=(F& a, F b) { a = a * b; return a; }
inline M operator<(F a, F b) { return _mm512_cmp_ps_mask(a.v, b.v, _CMP_LT_OQ); }
inline M operator>(F a, F b) { return _mm512_cmp_ps_mask(a.v, b.v, _CMP_GT_OQ); }
inline M operator<=(F a, F b) { return _mm512_cmp_ps_mask(a.v, b.v, _CMP_LE_OQ); }
inline M operator>=(F a, F b) { return _mm512_cmp_ps_mask(a.v, b.v, _CMP_GE_OQ); }
inline I operator+(I a, I b) { return _mm512_add_epi32(a.v, b.v); }
inline I operator-(I a, I b) { return _mm512_sub_epi32(a.v, b.v); }
inline I operator*(I a, I b) { return _mm512_mullo_epi32(a.v, b.v); }
inline I operator^(I a, I b) { return _mm512_xor_si512(a.v, b.v); }
inline I operator&(I a, I b) { return _mm512_and_si512(a.v, b.v); }
inline I shr(I a, int n) { return _mm512_srli_epi32(a.v, n); }
inline M ieq(I a, I b) { return _mm512_cmpeq_epi32_mask(a.v, b.v); }

inline F sel(M m, F a, F b) { return _mm512_mask_blend_ps(m, b.v, a.v); }          // m ? a : b
inline I sel(M m, I a, I b) { return _mm512_mask_blend_epi32(m, b.v, a.v); }
inline F vmin(F a, F b) { return _mm512_min_ps(a.v, b.v); }
inline F vmax(F a, F b) { return _mm512_max_ps(a.v, b.v); }
inline F clamp(F a, F lo, F hi) { return vmin(vmax(a, lo), hi); }
inline F sat(F a) { return vmin(vmax(a, F(0.f)), F(1.f)); }
inline F vabs(F a) { return _mm512_abs_ps(a.v); }
inline F vsqrt(F a) { return _mm512_sqrt_ps(vmax(a, F(0.f)).v); }
inline F rsqrt(F a) { F r = _mm512_rsqrt14_ps(a.v); return r * (F(1.5f) - F(0.5f) * a * r * r); }
inline F vfloor(F a) { return _mm512_roundscale_ps(a.v, _MM_FROUND_TO_NEG_INF | _MM_FROUND_NO_EXC); }
inline F vround(F a) { return _mm512_roundscale_ps(a.v, _MM_FROUND_TO_NEAREST_INT | _MM_FROUND_NO_EXC); }
inline F fract(F a) { return a - vfloor(a); }
inline F fma(F a, F b, F c) { return _mm512_fmadd_ps(a.v, b.v, c.v); }
inline F mix(F a, F b, F t) { return fma(b - a, t, a); }
inline I toi(F a) { return _mm512_cvttps_epi32(a.v); }
inline F tof(I a) { return _mm512_cvtepi32_ps(a.v); }
inline F asf(I a) { return _mm512_castsi512_ps(a.v); }
inline I asi(F a) { return _mm512_castps_si512(a.v); }
inline F step01(F e0, F e1, F x) { return sat((x - e0) / (e1 - e0)); }
inline F smooth(F e0, F e1, F x) { F t = step01(e0, e1, x); return t * t * (F(3.f) - F(2.f) * t); }
inline F loadu(const float* p) { return _mm512_loadu_ps(p); }
inline void storeu(float* p, F a) { _mm512_storeu_ps(p, a.v); }
inline I loadu(const int* p) { return _mm512_loadu_si512(p); }
inline void storeu(int* p, I a) { _mm512_storeu_si512(p, a.v); }
inline F gather(const float* base, I i) { return _mm512_i32gather_ps(i.v, base, 4); }
inline I gatheri(const int* base, I i) { return _mm512_i32gather_epi32(i.v, base, 4); }
inline F ramp() { return _mm512_setr_ps(0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15); }
inline F vexp2(F x) { x = clamp(x, F(-60.f), F(60.f)); F f = fract(x); return _mm512_scalef_ps((F(1.f) + f * (F(0.6951786f) + f * (F(0.2244948f) + f * F(0.0800912f)))).v, vfloor(x).v); }
inline F vlog2(F x) { F e = _mm512_getexp_ps(x.v), m = _mm512_getmant_ps(x.v, _MM_MANT_NORM_1_2, _MM_MANT_SIGN_zero); return e + F(-2.7868f) + m * (F(4.0463f) + m * (F(-1.5820f) + m * F(0.3233f))); }
inline F vpow(F a, F b) { return vexp2(vlog2(vmax(a, F(1e-9f))) * b); }
/** sine of x turns */
inline F sint(F x) { F t = fract(x) * F(2.f) - F(1.f); F y = t * (F(1.f) - vabs(t)) * F(-4.f); return y * (F(0.775f) + F(0.225f) * vabs(y)); }
inline F cost(F x) { return sint(x + F(0.25f)); }

struct V { F x, y, z; V() {} V(F a, F b, F c) : x(a), y(b), z(c) {} V(const float* p) : x(p[0]), y(p[1]), z(p[2]) {} };
inline V operator+(V a, V b) { return V(a.x + b.x, a.y + b.y, a.z + b.z); }
inline V operator-(V a, V b) { return V(a.x - b.x, a.y - b.y, a.z - b.z); }
inline V operator*(V a, F k) { return V(a.x * k, a.y * k, a.z * k); }
inline V operator*(V a, V b) { return V(a.x * b.x, a.y * b.y, a.z * b.z); }
inline F dot(V a, V b) { return fma(a.x, b.x, fma(a.y, b.y, a.z * b.z)); }
inline V norm(V a) { return a * rsqrt(vmax(dot(a, a), F(1e-20f))); }
inline V mix(V a, V b, F t) { return V(mix(a.x, b.x, t), mix(a.y, b.y, t), mix(a.z, b.z, t)); }
inline V sel(M m, V a, V b) { return V(sel(m, a.x, b.x), sel(m, a.y, b.y), sel(m, a.z, b.z)); }
inline V cross(V a, V b) { return V(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
inline F lum(V c) { return c.x * F(.299f) + c.y * F(.587f) + c.z * F(.114f); }
inline V satv(V c) { return V(sat(c.x), sat(c.y), sat(c.z)); }

// ---- noise
inline I ihash(I x, I y, I z) { I h = x * I(374761393) + y * I(668265263) + z * I(1274126177); h = (h ^ shr(h, 13)) * I(1103515245); return h ^ shr(h, 16); }
inline F h01(I h) { return tof(h & I(0xFFFFFF)) * F(1.f / 16777215.f); }
inline F hash1(F x, F y, F z) { return h01(ihash(toi(vfloor(x)), toi(vfloor(y)), toi(vfloor(z)))); }
/** value noise 0..1 */
inline F vnoise(V p) {
  F fx = vfloor(p.x), fy = vfloor(p.y), fz = vfloor(p.z), u = p.x - fx, v = p.y - fy, w = p.z - fz; I x = toi(fx), y = toi(fy), z = toi(fz), o(1);
  u = u * u * (F(3.f) - F(2.f) * u); v = v * v * (F(3.f) - F(2.f) * v); w = w * w * (F(3.f) - F(2.f) * w);
  F a = mix(h01(ihash(x, y, z)), h01(ihash(x + o, y, z)), u), b = mix(h01(ihash(x, y + o, z)), h01(ihash(x + o, y + o, z)), u);
  F c = mix(h01(ihash(x, y, z + o)), h01(ihash(x + o, y, z + o)), u), d = mix(h01(ihash(x, y + o, z + o)), h01(ihash(x + o, y + o, z + o)), u);
  return mix(mix(a, b, v), mix(c, d, v), w);
}
inline F fbm(V p, int n) { F s(0.f); float a = .5f, t = 0; for (int i = 0; i < n; i++) { s += vnoise(p) * F(a); t += a; a *= .5f; p = p * F(2.03f) + V(F(17.1f), F(3.7f), F(9.2f)); } return s * F(1.f / t); }
