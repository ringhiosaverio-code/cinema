// INCHIOSTRO · cloth: position based dynamics against a body made of tapered capsules
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstring>
extern "C" {
/** X, V: n x 3. w: inverse mass (0 pinned, target in T). C: m x 2 indices, L rest, K stiffness. caps: nc x 8 (a, ra, b, rb) now, and pc before.
 *  one frame = sub steps; pinned points travel from their old place to T; capsules too */
void cloth_step(int n, float* X, float* V, const float* w, const float* T, int m, const int* C, const float* L, const float* K, int nc, const float* pc, const float* cc, float floorY, const float* g, const float* wind, float gust, float t, float drag, float thick, float fric, float dt, int sub, int iters, int nq, const int* Q) {
  std::vector<float> P(n * 3), X0(X, X + n * 3), N(n * 3), cap(nc * 8); float h = dt / sub;
  for (int s = 0; s < sub; s++) {
    float a = (s + 1.f) / sub; for (int i = 0; i < nc * 8; i++) cap[i] = pc[i] + (cc[i] - pc[i]) * a;
    if (nq) { std::fill(N.begin(), N.end(), 0.f); for (int q = 0; q < nq; q++) { const int* k = Q + q * 3; const float *A = X + k[0] * 3, *B = X + k[1] * 3, *D = X + k[2] * 3; float u[3] = {B[0] - A[0], B[1] - A[1], B[2] - A[2]}, v[3] = {D[0] - A[0], D[1] - A[1], D[2] - A[2]}, r[3] = {u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]}; for (int c = 0; c < 3; c++) for (int d = 0; d < 3; d++) N[k[c] * 3 + d] += r[d]; } }
    for (int i = 0; i < n; i++) {
      float *x = X + i * 3, *v = V + i * 3, *p = &P[i * 3]; if (w[i] <= 0) { for (int k = 0; k < 3; k++) p[k] = X0[i * 3 + k] + (T[i * 3 + k] - X0[i * 3 + k]) * a; continue; }
      float f = 1.f + gust * (std::sin(t * 2.1f + s * h * 2.1f + x[0] * 1.3f + x[2] * .7f) * .6f + std::sin(t * 5.3f + x[1] * 2.1f + x[0] * 2.7f) * .4f); float rel[3] = {wind[0] * f - v[0], wind[1] * f - v[1], wind[2] * f - v[2]}, acc[3]; const float* q = &N[i * 3]; float l = std::sqrt(q[0] * q[0] + q[1] * q[1] + q[2] * q[2]) + 1e-9f, d = nq ? (rel[0] * q[0] + rel[1] * q[1] + rel[2] * q[2]) / l : 0;
      for (int k = 0; k < 3; k++) { acc[k] = g[k] + (nq ? d * q[k] / l * drag * 6.f : 0.f) + rel[k] * drag; v[k] = (v[k] + acc[k] * h); p[k] = x[k] + v[k] * h; }
    }
    for (int it = 0; it < iters; it++) {
      for (int j = 0; j < m; j++) { int a = C[j * 2], b = C[j * 2 + 1]; float wa = w[a], wb = w[b], W = wa + wb; if (W <= 0) continue; float *p = &P[a * 3], *q = &P[b * 3]; float dx = q[0] - p[0], dy = q[1] - p[1], dz = q[2] - p[2], l = std::sqrt(dx * dx + dy * dy + dz * dz) + 1e-9f, e = l - L[j]; float k = K[j]; if (k < 0) { if (e < 0) continue; k = -k; } float c = e / l * k / W; p[0] += dx * c * wa; p[1] += dy * c * wa; p[2] += dz * c * wa; q[0] -= dx * c * wb; q[1] -= dy * c * wb; q[2] -= dz * c * wb; }
      if (it % 2 == 1 || it == iters - 1) for (int i = 0; i < n; i++) {
        if (w[i] <= 0) continue; float* p = &P[i * 3]; const float* x = X + i * 3;
        for (int c = 0; c < nc; c++) { const float* q = &cap[c * 8]; float ax = q[4] - q[0], ay = q[5] - q[1], az = q[6] - q[2], ll = ax * ax + ay * ay + az * az + 1e-9f, u = ((p[0] - q[0]) * ax + (p[1] - q[1]) * ay + (p[2] - q[2]) * az) / ll; u = u < 0 ? 0 : u > 1 ? 1 : u; float R = q[3] + (q[7] - q[3]) * u + thick; float dx = p[0] - q[0] - ax * u, dy = p[1] - q[1] - ay * u, dz = p[2] - q[2] - az * u, d2 = dx * dx + dy * dy + dz * dz; if (d2 >= R * R) continue; float d = std::sqrt(d2) + 1e-9f, k = (R - d) / d; p[0] += dx * k; p[1] += dy * k; p[2] += dz * k;
          const float *o = pc + c * 8, *e = cc + c * 8; float mv[3]; for (int r = 0; r < 3; r++) mv[r] = ((e[r] - o[r]) * (1 - u) + (e[4 + r] - o[4 + r]) * u) / sub; float tx = p[0] - x[0] - mv[0], ty = p[1] - x[1] - mv[1], tz = p[2] - x[2] - mv[2], nd = (tx * dx + ty * dy + tz * dz) / d2; tx -= dx * nd; ty -= dy * nd; tz -= dz * nd; p[0] -= tx * fric; p[1] -= ty * fric; p[2] -= tz * fric; }
        if (p[1] < floorY + thick) { p[1] = floorY + thick; p[0] -= (p[0] - x[0]) * .7f; p[2] -= (p[2] - x[2]) * .7f; }
      }
    }
    for (int i = 0; i < n; i++) for (int k = 0; k < 3; k++) { int o = i * 3 + k; float v = (P[o] - X[o]) / h; V[o] = v * .992f; X[o] = P[o]; }
  }
}
}
