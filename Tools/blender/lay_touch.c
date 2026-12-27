/* lay_touch.py's sums, over every triangle of a layout: what's under a place, and which pieces touch which. */
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef struct { float lo[3], hi[3]; int a, n; } Node;
static Node *N; static int *ID, NN, NT; static float *T; static int *OF; static float *BL, *BH, *CEN;
static float half(const float *lo, const float *hi) { float x = hi[0] - lo[0], y = hi[1] - lo[1], z = hi[2] - lo[2]; return x < 0 ? 0 : x * y + y * z + z * x; }
static void split(int at, int a, int n) {
    Node *q = N + at; int k, i, j, m; float cl[3] = {1e30f, 1e30f, 1e30f}, ch[3] = {-1e30f, -1e30f, -1e30f}; for (k = 0; k < 3; k++) { q->lo[k] = 1e30f; q->hi[k] = -1e30f; }
    for (i = a; i < a + n; i++) { int t = ID[i]; for (k = 0; k < 3; k++) { float c = CEN[t * 3 + k]; if (BL[t * 3 + k] < q->lo[k]) q->lo[k] = BL[t * 3 + k]; if (BH[t * 3 + k] > q->hi[k]) q->hi[k] = BH[t * 3 + k]; if (c < cl[k]) cl[k] = c; if (c > ch[k]) ch[k] = c; } }
    q->a = a; q->n = n; if (n <= 6) return; int ax = 0; for (k = 1; k < 3; k++) if (ch[k] - cl[k] > ch[ax] - cl[ax]) ax = k; if (ch[ax] - cl[ax] < 1e-6f) { if (n <= 24) return; m = a + n / 2; }
    else {          /* (sixteen bins along its longest way, and the cheapest cut between them) */
        enum { B = 16 }; float lo[B][3], hi[B][3], s = B / (ch[ax] - cl[ax]) * .9999f, la[B], best = 1e30f; int c[B] = {0}, ln[B], cut = 0, t = 0; for (i = 0; i < B; i++) for (k = 0; k < 3; k++) { lo[i][k] = 1e30f; hi[i][k] = -1e30f; }
        for (i = a; i < a + n; i++) { int u = ID[i]; j = (int)((CEN[u * 3 + ax] - cl[ax]) * s); c[j]++; for (k = 0; k < 3; k++) { if (BL[u * 3 + k] < lo[j][k]) lo[j][k] = BL[u * 3 + k]; if (BH[u * 3 + k] > hi[j][k]) hi[j][k] = BH[u * 3 + k]; } }
        float l[3] = {1e30f, 1e30f, 1e30f}, h[3] = {-1e30f, -1e30f, -1e30f}; for (j = 0; j < B - 1; j++) { for (k = 0; k < 3; k++) { if (lo[j][k] < l[k]) l[k] = lo[j][k]; if (hi[j][k] > h[k]) h[k] = hi[j][k]; } t += c[j]; la[j] = half(l, h); ln[j] = t; }
        for (k = 0; k < 3; k++) { l[k] = 1e30f; h[k] = -1e30f; } t = 0; for (j = B - 1; j > 0; j--) { for (k = 0; k < 3; k++) { if (lo[j][k] < l[k]) l[k] = lo[j][k]; if (hi[j][k] > h[k]) h[k] = hi[j][k]; } t += c[j]; if (t && ln[j - 1] && la[j - 1] * ln[j - 1] + half(l, h) * t < best) { best = la[j - 1] * ln[j - 1] + half(l, h) * t; cut = j; } }
        i = a; j = a + n - 1; while (i <= j) { int u = ID[i]; if ((int)((CEN[u * 3 + ax] - cl[ax]) * s) < cut) i++; else { ID[i] = ID[j]; ID[j--] = u; } } m = i; if (m == a || m == a + n) m = a + n / 2;
    }
    int c = NN; NN += 2; q->a = c; q->n = 0; split(c, a, m - a); split(c + 1, m, a + n - m);
}
void plant(const float *tris, const int *of, int nt) {
    free(N); free(ID); free(T); free(OF); NT = nt; T = malloc((size_t)nt * 36); memcpy(T, tris, (size_t)nt * 36); OF = malloc((size_t)nt * 4); memcpy(OF, of, (size_t)nt * 4); N = malloc(sizeof(Node) * (2 * (size_t)nt + 2)); ID = malloc((size_t)nt * 4); BL = malloc((size_t)nt * 12); BH = malloc((size_t)nt * 12); CEN = malloc((size_t)nt * 12); int i, k;
    for (i = 0; i < nt; i++) { ID[i] = i; for (k = 0; k < 3; k++) { float x = T[i * 9 + k], y = T[i * 9 + 3 + k], z = T[i * 9 + 6 + k]; BL[i * 3 + k] = fminf(x, fminf(y, z)); BH[i * 3 + k] = fmaxf(x, fmaxf(y, z)); CEN[i * 3 + k] = (BL[i * 3 + k] + BH[i * 3 + k]) * .5f; } }
    NN = 1; split(0, 0, nt); free(BL); free(BH); free(CEN);
}
/* from each of n places p along d: how far to the nearest triangle that isn't its own piece's (far: nothing), and whose that is */
void look(const float *p, const float *d, const int *own, int n, float far, float *out, int *who) {
    #pragma omp parallel for schedule(dynamic, 64)
    for (int i = 0; i < n; i++) {
        const float *o = p + i * 3, *w = d + i * 3; float inv[3], best = far; int st[96], sp = 0, k, hit = -1; for (k = 0; k < 3; k++) inv[k] = 1.f / (fabsf(w[k]) < 1e-9f ? 1e-9f : w[k]); st[sp++] = 0;
        while (sp) { const Node *q = N + st[--sp]; float t0 = 0, t1 = best; for (k = 0; k < 3; k++) { float a = (q->lo[k] - o[k]) * inv[k], c = (q->hi[k] - o[k]) * inv[k]; if (a > c) { float x = a; a = c; c = x; } if (a > t0) t0 = a; if (c < t1) t1 = c; } if (t0 > t1) continue; if (!q->n) { st[sp++] = q->a; st[sp++] = q->a + 1; continue; }
            for (int j = q->a; j < q->a + q->n; j++) { int t = ID[j]; if (OF[t] == own[i]) continue; const float *A = T + (size_t)t * 9; float e1[3], e2[3], h[3], s[3], c[3]; for (k = 0; k < 3; k++) { e1[k] = A[3 + k] - A[k]; e2[k] = A[6 + k] - A[k]; s[k] = o[k] - A[k]; }
                h[0] = w[1] * e2[2] - w[2] * e2[1]; h[1] = w[2] * e2[0] - w[0] * e2[2]; h[2] = w[0] * e2[1] - w[1] * e2[0]; float a = e1[0] * h[0] + e1[1] * h[1] + e1[2] * h[2]; if (fabsf(a) < 1e-12f) continue; float f = 1 / a, u = f * (s[0] * h[0] + s[1] * h[1] + s[2] * h[2]); if (u < -1e-5f || u > 1.00001f) continue;
                c[0] = s[1] * e1[2] - s[2] * e1[1]; c[1] = s[2] * e1[0] - s[0] * e1[2]; c[2] = s[0] * e1[1] - s[1] * e1[0]; float v = f * (w[0] * c[0] + w[1] * c[1] + w[2] * c[2]); if (v < -1e-5f || u + v > 1.00001f) continue; float r = f * (e2[0] * c[0] + e2[1] * c[1] + e2[2] * c[2]); if (r > 0 && r < best) { best = r; hit = OF[t]; } } }
        out[i] = best; who[i] = hit;
    }
}
static float dot3(const float *a, const float *b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
static float clamp1(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
static float pt_tri(const float *p, const float *a, const float *b, const float *c, float *at) {
    float ab[3], ac[3], ap[3], bp[3], cp[3], q[3]; int i; for (i = 0; i < 3; i++) { ab[i] = b[i] - a[i]; ac[i] = c[i] - a[i]; ap[i] = p[i] - a[i]; bp[i] = p[i] - b[i]; cp[i] = p[i] - c[i]; }
    float d1 = dot3(ab, ap), d2 = dot3(ac, ap), d3 = dot3(ab, bp), d4 = dot3(ac, bp), d5 = dot3(ab, cp), d6 = dot3(ac, cp), v, w, s;
    if (d1 <= 0 && d2 <= 0) { v = w = 0; } else if (d3 >= 0 && d4 <= d3) { v = 1; w = 0; } else if (d6 >= 0 && d5 <= d6) { v = 0; w = 1; }
    else { float vc = d1 * d4 - d3 * d2, vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4; if (vc <= 0 && d1 >= 0 && d3 <= 0) { v = d1 / (d1 - d3 + 1e-20f); w = 0; } else if (vb <= 0 && d2 >= 0 && d6 <= 0) { v = 0; w = d2 / (d2 - d6 + 1e-20f); } else if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { w = (d4 - d3) / (d4 - d3 + d5 - d6 + 1e-20f); v = 1 - w; } else { s = va + vb + vc; if (s < 1e-20f && s > -1e-20f) return 1e9f; v = vb / s; w = vc / s; } }
    for (i = 0; i < 3; i++) { at[i] = a[i] + v * ab[i] + w * ac[i]; q[i] = p[i] - at[i]; } return dot3(q, q);
}
static float seg_seg(const float *p1, const float *q1, const float *p2, const float *q2, float *a1, float *a2) {
    float d1[3], d2[3], r[3], c[3], s, t; int i; for (i = 0; i < 3; i++) { d1[i] = q1[i] - p1[i]; d2[i] = q2[i] - p2[i]; r[i] = p1[i] - p2[i]; } float a = dot3(d1, d1), e = dot3(d2, d2), f = dot3(d2, r);
    if (a < 1e-14f && e < 1e-14f) { s = t = 0; } else if (a < 1e-14f) { s = 0; t = clamp1(f / e); } else { float cc = dot3(d1, r); if (e < 1e-14f) { t = 0; s = clamp1(-cc / a); } else { float b = dot3(d1, d2), den = a * e - b * b; s = den > 1e-14f ? clamp1((b * f - cc * e) / den) : 0; t = (b * s + f) / e; if (t < 0) { t = 0; s = clamp1(-cc / a); } else if (t > 1) { t = 1; s = clamp1((b - cc) / a); } } }
    for (i = 0; i < 3; i++) { a1[i] = p1[i] + d1[i] * s; a2[i] = p2[i] + d2[i] * t; c[i] = a1[i] - a2[i]; } return dot3(c, c);
}
static int seg_tri(const float *p, const float *q, const float *a, const float *b, const float *c) {
    float d[3], ab[3], ac[3], h[3], s[3], k[3]; int i; for (i = 0; i < 3; i++) { d[i] = q[i] - p[i]; ab[i] = b[i] - a[i]; ac[i] = c[i] - a[i]; s[i] = p[i] - a[i]; }
    h[0] = d[1] * ac[2] - d[2] * ac[1]; h[1] = d[2] * ac[0] - d[0] * ac[2]; h[2] = d[0] * ac[1] - d[1] * ac[0]; float e = dot3(ab, h); if (e > -1e-12f && e < 1e-12f) return 0; float u = dot3(s, h) / e; if (u < 0 || u > 1) return 0;
    k[0] = s[1] * ab[2] - s[2] * ab[1]; k[1] = s[2] * ab[0] - s[0] * ab[2]; k[2] = s[0] * ab[1] - s[1] * ab[0]; float v = dot3(d, k) / e; if (v < 0 || u + v > 1) return 0; float t = dot3(ac, k) / e; return t >= 0 && t <= 1;
}
static float tri_tri(const float *A, const float *B, float *pa, float *pb) {
    float best = 1e18f, p[3], q[3], d; int i, j, k; for (i = 0; i < 3; i++) if (seg_tri(A + i * 3, A + (i + 1) % 3 * 3, B, B + 3, B + 6) || seg_tri(B + i * 3, B + (i + 1) % 3 * 3, A, A + 3, A + 6)) { for (k = 0; k < 3; k++) pa[k] = pb[k] = (A[k] + A[3 + k] + A[6 + k]) / 3; return 0; }
    for (i = 0; i < 3; i++) { d = pt_tri(A + i * 3, B, B + 3, B + 6, q); if (d < best) { best = d; memcpy(pa, A + i * 3, 12); memcpy(pb, q, 12); } d = pt_tri(B + i * 3, A, A + 3, A + 6, p); if (d < best) { best = d; memcpy(pa, p, 12); memcpy(pb, B + i * 3, 12); } }
    for (i = 0; i < 3; i++) for (j = 0; j < 3; j++) { d = seg_seg(A + i * 3, A + (i + 1) % 3 * 3, B + j * 3, B + (j + 1) % 3 * 3, p, q); if (d < best) { best = d; memcpy(pa, p, 12); memcpy(pb, q, 12); } } return best;
}
static int top(int *r, int a) { while (r[a] != a) { r[a] = r[r[a]]; a = r[a]; } return a; }
/* np pieces, their triangles in a row (first[i] .. first[i + 1] of the planted ones): clump[i] gets the number of the lot of pieces that hang together (each within 'near' of the next) */
void clumps(const int *first, int np, float near, int *clump) {
    for (int i = 0; i < np; i++) clump[i] = i; float near2 = near * near;
    #pragma omp parallel for schedule(dynamic, 16)
    for (int L = 0; L < np; L++) { int mine[96], nm = 0; for (int i = first[L]; i < first[L + 1]; i++) { const float *A = T + (size_t)i * 9; float lo[3], hi[3]; for (int k = 0; k < 3; k++) { lo[k] = fminf(A[k], fminf(A[3 + k], A[6 + k])) - near; hi[k] = fmaxf(A[k], fmaxf(A[3 + k], A[6 + k])) + near; }
            int st[96], sp = 0; st[sp++] = 0; while (sp) { const Node *q = N + st[--sp]; if (q->lo[0] > hi[0] || q->lo[1] > hi[1] || q->lo[2] > hi[2] || q->hi[0] < lo[0] || q->hi[1] < lo[1] || q->hi[2] < lo[2]) continue; if (!q->n) { st[sp++] = q->a; st[sp++] = q->a + 1; continue; }
                for (int j = q->a; j < q->a + q->n; j++) { int o = OF[ID[j]], known = o == L; for (int k = 0; k < nm && !known; k++) known = mine[k] == o; if (known) continue; float pa[3], pb[3]; if (tri_tri(A, T + (size_t)ID[j] * 9, pa, pb) <= near2) { if (nm < 96) mine[nm++] = o;
                        #pragma omp critical
                        { int x = top(clump, L), y = top(clump, o); if (x != y) clump[x] = y; } } } } } }
    for (int i = 0; i < np; i++) clump[i] = top(clump, i);
}
/* the shortest way from each piece to any piece of another lot than its own (skip: pieces not looked from): gap, way (3), whose */
void ways(const int *first, int np, const int *clump, const int *skip, float far, float *gap, float *way, int *who) {
    #pragma omp parallel for schedule(dynamic, 8)
    for (int L = 0; L < np; L++) { float best = far * far; gap[L] = 1e9f; who[L] = -1; if (skip[L]) continue; for (int i = first[L]; i < first[L + 1]; i++) { const float *A = T + (size_t)i * 9; float lo[3], hi[3]; for (int k = 0; k < 3; k++) { lo[k] = fminf(A[k], fminf(A[3 + k], A[6 + k])); hi[k] = fmaxf(A[k], fmaxf(A[3 + k], A[6 + k])); }
            int st[96], sp = 0; st[sp++] = 0; while (sp) { const Node *q = N + st[--sp]; float s = 0; for (int k = 0; k < 3; k++) { float d = fmaxf(q->lo[k] - hi[k], lo[k] - q->hi[k]); if (d > 0) s += d * d; } if (s >= best) continue; if (!q->n) { st[sp++] = q->a; st[sp++] = q->a + 1; continue; }
                for (int j = q->a; j < q->a + q->n; j++) { int o = OF[ID[j]]; if (clump[o] == clump[L]) continue; float pa[3], pb[3], d = tri_tri(A, T + (size_t)ID[j] * 9, pa, pb); if (d < best) { best = d; gap[L] = sqrtf(d); who[L] = o; for (int k = 0; k < 3; k++) way[L * 3 + k] = pb[k] - pa[k]; } } } } }
}
