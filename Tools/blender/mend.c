/* mend.py's sums: the shortest way from one lot of triangles to another. */
#include <stdlib.h>
static float dot3(const float *a, const float *b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
static float clamp1(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
/* the point of triangle a b c nearest to p, and how far off it is (squared) */
static float pt_tri(const float *p, const float *a, const float *b, const float *c, float *at) {
    float ab[3], ac[3], ap[3], bp[3], cp[3], q[3]; int i;
    for (i = 0; i < 3; i++) { ab[i] = b[i] - a[i]; ac[i] = c[i] - a[i]; ap[i] = p[i] - a[i]; bp[i] = p[i] - b[i]; cp[i] = p[i] - c[i]; }
    float d1 = dot3(ab, ap), d2 = dot3(ac, ap), d3 = dot3(ab, bp), d4 = dot3(ac, bp), d5 = dot3(ab, cp), d6 = dot3(ac, cp), v, w, s;
    if (d1 <= 0 && d2 <= 0) { v = w = 0; }
    else if (d3 >= 0 && d4 <= d3) { v = 1; w = 0; }
    else if (d6 >= 0 && d5 <= d6) { v = 0; w = 1; }
    else {
        float vc = d1 * d4 - d3 * d2, vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4;
        if (vc <= 0 && d1 >= 0 && d3 <= 0) { v = d1 / (d1 - d3 + 1e-20f); w = 0; }
        else if (vb <= 0 && d2 >= 0 && d6 <= 0) { v = 0; w = d2 / (d2 - d6 + 1e-20f); }
        else if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { w = (d4 - d3) / (d4 - d3 + d5 - d6 + 1e-20f); v = 1 - w; }
        else { s = va + vb + vc; if (s < 1e-20f && s > -1e-20f) return 1e9f; v = vb / s; w = vc / s; }
    }
    for (i = 0; i < 3; i++) { at[i] = a[i] + v * ab[i] + w * ac[i]; q[i] = p[i] - at[i]; }
    return dot3(q, q);
}
static float seg_seg(const float *p1, const float *q1, const float *p2, const float *q2, float *a1, float *a2) {
    float d1[3], d2[3], r[3], c[3], s, t; int i;
    for (i = 0; i < 3; i++) { d1[i] = q1[i] - p1[i]; d2[i] = q2[i] - p2[i]; r[i] = p1[i] - p2[i]; }
    float a = dot3(d1, d1), e = dot3(d2, d2), f = dot3(d2, r);
    if (a < 1e-14f && e < 1e-14f) { s = t = 0; }
    else if (a < 1e-14f) { s = 0; t = clamp1(f / e); }
    else {
        float cc = dot3(d1, r);
        if (e < 1e-14f) { t = 0; s = clamp1(-cc / a); }
        else {
            float b = dot3(d1, d2), den = a * e - b * b;
            s = den > 1e-14f ? clamp1((b * f - cc * e) / den) : 0; t = (b * s + f) / e;
            if (t < 0) { t = 0; s = clamp1(-cc / a); } else if (t > 1) { t = 1; s = clamp1((b - cc) / a); }
        }
    }
    for (i = 0; i < 3; i++) { a1[i] = p1[i] + d1[i] * s; a2[i] = p2[i] + d2[i] * t; c[i] = a1[i] - a2[i]; }
    return dot3(c, c);
}
static void box_of(const float *t, float *b) { int k; for (k = 0; k < 3; k++) { float x = t[k], y = t[3 + k], z = t[6 + k]; b[k] = x < y ? (x < z ? x : z) : (y < z ? y : z); b[3 + k] = x > y ? (x > z ? x : z) : (y > z ? y : z); } }
static float gap2(const float *a, const float *b) { float s = 0; int k; for (k = 0; k < 3; k++) { float d = a[k] - b[3 + k] > b[k] - a[3 + k] ? a[k] - b[3 + k] : b[k] - a[3 + k]; if (d > 0) s += d * d; } return s; }
/* the shortest way from any of A's triangles to any of B's: out gets the point on A and the point on B; returns how far (squared). whose, if given, says whose each of B's is, and *who gets the winner's. */
float nearest(const float *A, int na, const float *B, int nb, float *out, const int *whose, int *who) {
    float best = 1e18f, *bb = malloc(sizeof(float) * 6 * (nb + 1)), ba[6], p[3], q[3], d; int i, j, k, l;
    for (j = 0; j < nb; j++) box_of(B + j * 9, bb + j * 6);
    for (i = 0; i < na; i++) {
        const float *a = A + i * 9; box_of(a, ba);
        for (j = 0; j < nb; j++) {
            const float *b = B + j * 9; if (gap2(ba, bb + j * 6) >= best) continue;
#define WON(P, Q) { best = d; for (l = 0; l < 3; l++) { out[l] = (P)[l]; out[3 + l] = (Q)[l]; } if (who) *who = whose ? whose[j] : j; }
            for (k = 0; k < 3; k++) { d = pt_tri(a + k * 3, b, b + 3, b + 6, q); if (d < best) WON(a + k * 3, q) d = pt_tri(b + k * 3, a, a + 3, a + 6, p); if (d < best) WON(p, b + k * 3) }
            for (k = 0; k < 3; k++) for (l = 0; l < 3; l++) { int m = l; d = seg_seg(a + k * 3, a + (k + 1) % 3 * 3, b + m * 3, b + (m + 1) % 3 * 3, p, q); if (d < best) { WON(p, q) l = m; } }
        }
    }
    free(bb); return best;
}
