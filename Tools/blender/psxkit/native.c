/* The slow parts of the model kit, in C: a ray tree for ambient occlusion, the texture layout filler and a small
   software renderer lit the way Shaders/PSX.shader lights things (at the vertex), for looking at models without Unity.
   Built on first use by native.py. */
#include <math.h>
#include <stdlib.h>
#include <string.h>

typedef struct { float lo[3], hi[3]; int left, right, first, count; } Node;
typedef struct { const float *t; int n; int *idx; Node *nodes; int used; } Tree;

static void tribox(const float *t, float *lo, float *hi) {
    for (int k = 0; k < 3; k++) {
        lo[k] = fminf(t[k], fminf(t[3 + k], t[6 + k]));
        hi[k] = fmaxf(t[k], fmaxf(t[3 + k], t[6 + k]));
    }
}

static int grow(Tree *T, int first, int count) {
    int me = T->used++;
    Node *n = &T->nodes[me];
    float clo[3] = {1e9f, 1e9f, 1e9f}, chi[3] = {-1e9f, -1e9f, -1e9f};
    for (int k = 0; k < 3; k++) { n->lo[k] = 1e9f; n->hi[k] = -1e9f; }
    for (int i = first; i < first + count; i++) {
        float lo[3], hi[3];
        tribox(T->t + 9 * T->idx[i], lo, hi);
        for (int k = 0; k < 3; k++) {
            n->lo[k] = fminf(n->lo[k], lo[k]); n->hi[k] = fmaxf(n->hi[k], hi[k]);
            float c = (lo[k] + hi[k]) * 0.5f;
            clo[k] = fminf(clo[k], c); chi[k] = fmaxf(chi[k], c);
        }
    }
    n->first = first; n->count = count; n->left = n->right = -1;
    if (count <= 4) return me;
    int ax = 0;
    for (int k = 1; k < 3; k++) if (chi[k] - clo[k] > chi[ax] - clo[ax]) ax = k;
    float mid = (clo[ax] + chi[ax]) * 0.5f;
    int i = first, j = first + count - 1;
    while (i <= j) {
        const float *t = T->t + 9 * T->idx[i];
        float lo = fminf(t[ax], fminf(t[3 + ax], t[6 + ax])), hi = fmaxf(t[ax], fmaxf(t[3 + ax], t[6 + ax]));
        if ((lo + hi) * 0.5f < mid) i++;
        else { int s = T->idx[i]; T->idx[i] = T->idx[j]; T->idx[j] = s; j--; }
    }
    int nl = i - first;
    if (nl == 0 || nl == count) nl = count / 2;
    int l = grow(T, first, nl), r = grow(T, first + nl, count - nl);
    T->nodes[me].left = l; T->nodes[me].right = r;
    return me;
}

static float hit(const Tree *T, const float *o, const float *d, float far) {
    int stack[64], sp = 0;
    float inv[3], best = far;
    for (int k = 0; k < 3; k++) inv[k] = 1.0f / (fabsf(d[k]) < 1e-9f ? 1e-9f : d[k]);
    stack[sp++] = 0;
    while (sp) {
        const Node *n = &T->nodes[stack[--sp]];
        float a = 0, b = best;
        for (int k = 0; k < 3; k++) {
            float t0 = (n->lo[k] - o[k]) * inv[k], t1 = (n->hi[k] - o[k]) * inv[k];
            if (t0 > t1) { float s = t0; t0 = t1; t1 = s; }
            a = fmaxf(a, t0); b = fminf(b, t1);
        }
        if (a > b) continue;
        if (n->left >= 0) { stack[sp++] = n->left; stack[sp++] = n->right; continue; }
        for (int i = n->first; i < n->first + n->count; i++) {
            const float *t = T->t + 9 * T->idx[i];
            float e1[3], e2[3], p[3], s[3], q[3];
            for (int k = 0; k < 3; k++) { e1[k] = t[3 + k] - t[k]; e2[k] = t[6 + k] - t[k]; s[k] = o[k] - t[k]; }
            p[0] = d[1] * e2[2] - d[2] * e2[1]; p[1] = d[2] * e2[0] - d[0] * e2[2]; p[2] = d[0] * e2[1] - d[1] * e2[0];
            float det = e1[0] * p[0] + e1[1] * p[1] + e1[2] * p[2];
            if (fabsf(det) < 1e-12f) continue;
            float f = 1.0f / det, u = f * (s[0] * p[0] + s[1] * p[1] + s[2] * p[2]);
            if (u < 0 || u > 1) continue;
            q[0] = s[1] * e1[2] - s[2] * e1[1]; q[1] = s[2] * e1[0] - s[0] * e1[2]; q[2] = s[0] * e1[1] - s[1] * e1[0];
            float v = f * (d[0] * q[0] + d[1] * q[1] + d[2] * q[2]);
            if (v < 0 || u + v > 1) continue;
            float w = f * (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]);
            if (w > 1e-4f && w < best) best = w;
        }
    }
    return best;
}

/* How open the sky is above each point (1 = open), over rays up to 'reach' long; 'ground' (if > -1e8) is a floor. */
void open_sky(const float *tris, int nt, const float *pts, const float *nrm, int np, int rays, float reach, float ground, float *out) {
    Tree T = { tris, nt, malloc(sizeof(int) * (nt + 1)), malloc(sizeof(Node) * (2 * nt + 2)), 0 };
    for (int i = 0; i < nt; i++) T.idx[i] = i;
    if (nt > 0) grow(&T, 0, nt);
    for (int i = 0; i < np; i++) {
        const float *n = nrm + 3 * i;
        float t[3], b[3];
        if (fabsf(n[1]) < 0.9f) { t[0] = n[2]; t[1] = 0; t[2] = -n[0]; } else { t[0] = 0; t[1] = -n[2]; t[2] = n[1]; }
        float m = sqrtf(t[0] * t[0] + t[1] * t[1] + t[2] * t[2]) + 1e-9f;
        for (int k = 0; k < 3; k++) t[k] /= m;
        b[0] = n[1] * t[2] - n[2] * t[1]; b[1] = n[2] * t[0] - n[0] * t[2]; b[2] = n[0] * t[1] - n[1] * t[0];
        float sum = 0, o[3];
        for (int k = 0; k < 3; k++) o[k] = pts[3 * i + k] + n[k] * reach * 0.012f;
        for (int r = 0; r < rays; r++) {
            float u = (r + 0.5f) / rays, a = r * 2.39996323f, s = sqrtf(u), c = sqrtf(1 - u * 0.98f), d[3];
            for (int k = 0; k < 3; k++) d[k] = t[k] * s * cosf(a) + b[k] * s * sinf(a) + n[k] * c;
            float far = reach;
            if (ground > -1e8f && d[1] < -1e-4f) { float g = (ground - o[1]) / d[1]; if (g > 0 && g < far) far = g; }
            float h = nt > 0 ? hit(&T, o, d, far) : far;
            sum += h >= reach ? 1.0f : 0.15f + 0.85f * (h / reach) * (h / reach);
        }
        out[i] = sum / rays;
    }
    free(T.idx); free(T.nodes);
}

/* How many of 'rays' looks from each point (over the side its normal is on) get away to the open; those that meet the ground don't. */
void escapes(const float *tris, int nt, const float *pts, const float *nrm, int np, int rays, float ground, float *out) {
    Tree T = { tris, nt, malloc(sizeof(int) * (nt + 1)), malloc(sizeof(Node) * (2 * nt + 2)), 0 };
    for (int i = 0; i < nt; i++) T.idx[i] = i;
    if (nt > 0) grow(&T, 0, nt);
    for (int i = 0; i < np; i++) {
        const float *n = nrm + 3 * i;
        float t[3], b[3];
        if (fabsf(n[1]) < 0.9f) { t[0] = n[2]; t[1] = 0; t[2] = -n[0]; } else { t[0] = 0; t[1] = -n[2]; t[2] = n[1]; }
        float m = sqrtf(t[0] * t[0] + t[1] * t[1] + t[2] * t[2]) + 1e-9f;
        for (int k = 0; k < 3; k++) t[k] /= m;
        b[0] = n[1] * t[2] - n[2] * t[1]; b[1] = n[2] * t[0] - n[0] * t[2]; b[2] = n[0] * t[1] - n[1] * t[0];
        int away = 0;
        for (int r = 0; r < rays; r++) {
            float c = 0.02f + 0.98f * (r + 0.5f) / rays, a = r * 2.39996323f + i, s = sqrtf(1 - c * c), d[3];     /* (as many near the horizon as overhead) */
            for (int k = 0; k < 3; k++) d[k] = t[k] * s * cosf(a) + b[k] * s * sinf(a) + n[k] * c;
            if (ground > -1e8f && d[1] < 0) { float g = (ground - pts[3 * i + 1]) / d[1]; if (g < 6.0f) continue; }
            if (nt == 0 || hit(&T, pts + 3 * i, d, 60.0f) >= 59.9f) away++;
        }
        out[i] = away;
    }
    free(T.idx); free(T.nodes);
}

/* Pairs of triangles that lie in one plane (within 'gap'), look the same way and cover each other: drawn, they'd flicker through each other.
   out, five a pair: how much is covered, how far the second lies in front of the first, where (3). Returns how many there are (it writes no more than 'most'). */
int flats(const float *tris, int nt, float gap, float cosang, float least, int most, int *pair, float *out) {
    Tree T = { tris, nt, malloc(sizeof(int) * (nt + 1)), malloc(sizeof(Node) * (2 * nt + 2)), 0 };
    double (*N)[4] = malloc(sizeof(double) * 4 * (nt + 1));
    int found = 0;
    for (int i = 0; i < nt; i++) {
        const float *t = tris + 9 * i; double a[3], b[3], *n = N[i];
        T.idx[i] = i;
        for (int k = 0; k < 3; k++) { a[k] = (double)t[3 + k] - t[k]; b[k] = (double)t[6 + k] - t[k]; }
        n[0] = a[1] * b[2] - a[2] * b[1]; n[1] = a[2] * b[0] - a[0] * b[2]; n[2] = a[0] * b[1] - a[1] * b[0];
        double l = sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2]); n[3] = l / 2;
        for (int k = 0; k < 3; k++) n[k] = l > 0 ? n[k] / l : 0;
    }
    if (nt > 0) grow(&T, 0, nt);
    for (int a = 0; a < nt; a++) {
        const float *t = tris + 9 * a; const double *na = N[a]; double u[3], v[3], A[3][2], l = 0; float lo[3], hi[3];
        if (na[3] < least) continue;
        for (int k = 0; k < 3; k++) { u[k] = (double)t[3 + k] - t[k]; l += u[k] * u[k]; }
        l = sqrt(l); if (l < 1e-6) continue;
        for (int k = 0; k < 3; k++) u[k] /= l;
        v[0] = na[1] * u[2] - na[2] * u[1]; v[1] = na[2] * u[0] - na[0] * u[2]; v[2] = na[0] * u[1] - na[1] * u[0];
        for (int i = 0; i < 3; i++) { A[i][0] = A[i][1] = 0; for (int k = 0; k < 3; k++) { double q = (double)t[3 * i + k] - t[k]; A[i][0] += q * u[k]; A[i][1] += q * v[k]; } }
        double turn = (A[1][0] - A[0][0]) * (A[2][1] - A[0][1]) - (A[2][0] - A[0][0]) * (A[1][1] - A[0][1]) > 0 ? 1 : -1;
        tribox(t, lo, hi);
        for (int k = 0; k < 3; k++) { lo[k] -= gap; hi[k] += gap; }
        int stack[64], sp = 0; stack[sp++] = 0;
        while (sp) {
            const Node *q = &T.nodes[stack[--sp]];
            if (q->lo[0] > hi[0] || q->hi[0] < lo[0] || q->lo[1] > hi[1] || q->hi[1] < lo[1] || q->lo[2] > hi[2] || q->hi[2] < lo[2]) continue;
            if (q->left >= 0) { stack[sp++] = q->left; stack[sp++] = q->right; continue; }
            for (int j = q->first; j < q->first + q->count; j++) {
                int b = T.idx[j]; const double *nb = N[b]; const float *s = tris + 9 * b;
                if (b <= a || nb[3] < least || na[0] * nb[0] + na[1] * nb[1] + na[2] * nb[2] < cosang) continue;
                double P[12][2], Q[12][2], C[3], area = 0, cx = 0, cy = 0, d = 0; int m = 3;
                for (int i = 0; i < 3; i++) { P[i][0] = P[i][1] = 0; for (int k = 0; k < 3; k++) { double w = (double)s[3 * i + k] - t[k]; P[i][0] += w * u[k]; P[i][1] += w * v[k]; } }
                for (int e = 0; e < 3 && m; e++) {               /* what they share, on the first one's plane */
                    double ax = A[e][0], ay = A[e][1], dx = A[(e + 1) % 3][0] - ax, dy = A[(e + 1) % 3][1] - ay; int w = 0;
                    for (int i = 0; i < m; i++) {
                        double *p = P[i], *r = P[(i + 1) % m], fp = ((p[1] - ay) * dx - (p[0] - ax) * dy) * turn, fr = ((r[1] - ay) * dx - (r[0] - ax) * dy) * turn;
                        if (fp >= 0) { Q[w][0] = p[0]; Q[w][1] = p[1]; w++; }
                        if ((fp >= 0) != (fr >= 0)) { double k = fp / (fp - fr); Q[w][0] = p[0] + (r[0] - p[0]) * k; Q[w][1] = p[1] + (r[1] - p[1]) * k; w++; }
                    }
                    m = w; memcpy(P, Q, sizeof(double) * 2 * m);
                }
                if (m < 3) continue;
                for (int i = 1; i < m - 1; i++) {
                    double k = ((P[i][0] - P[0][0]) * (P[i + 1][1] - P[0][1]) - (P[i + 1][0] - P[0][0]) * (P[i][1] - P[0][1])) / 2;
                    area += k; cx += k * (P[0][0] + P[i][0] + P[i + 1][0]) / 3; cy += k * (P[0][1] + P[i][1] + P[i + 1][1]) / 3;
                }
                if (fabs(area) < least) continue;
                cx /= area; cy /= area;
                for (int k = 0; k < 3; k++) { C[k] = t[k] + u[k] * cx + v[k] * cy; d += (s[k] - C[k]) * nb[k]; }
                if (fabs(d) > gap) continue;
                if (found < most) { float *o = out + 5 * found; pair[2 * found] = a; pair[2 * found + 1] = b; o[0] = fabs(area); o[1] = d; o[2] = C[0]; o[3] = C[1]; o[4] = C[2]; }
                found++;
            }
        }
    }
    free(T.idx); free(T.nodes); free(N);
    return found;
}

/* The first thing a look meets: which triangle (-1: none), how far off, and whether its back. */
static const int *whose; static int not_mine;                     /* (whose each triangle is, and who's looking: it doesn't meet itself) */
static int meet(const Tree *T, const float *o, const float *d, float far, float *dist, int *back) {
    float inv[3], best = far; int stack[64], sp = 0, got = -1;
    for (int k = 0; k < 3; k++) inv[k] = 1.0f / (fabsf(d[k]) < 1e-9f ? 1e-9f : d[k]);
    if (T->n > 0) stack[sp++] = 0;
    while (sp) {
        const Node *n = &T->nodes[stack[--sp]]; float a = 0, b = best;
        for (int k = 0; k < 3; k++) { float t0 = (n->lo[k] - o[k]) * inv[k], t1 = (n->hi[k] - o[k]) * inv[k]; a = fmaxf(a, fminf(t0, t1)); b = fminf(b, fmaxf(t0, t1)); }
        if (a > b + 1e-5f) continue;
        if (n->left >= 0) { stack[sp++] = n->left; stack[sp++] = n->right; continue; }
        for (int j = n->first; j < n->first + n->count; j++) {
            if (whose && whose[T->idx[j]] == not_mine) continue;
            const float *t = T->t + 9 * T->idx[j]; double e1[3], e2[3], h[3], s[3], q[3], det = 0, u = 0, v = 0, w = 0;
            for (int k = 0; k < 3; k++) { e1[k] = (double)t[3 + k] - t[k]; e2[k] = (double)t[6 + k] - t[k]; s[k] = (double)o[k] - t[k]; }
            h[0] = d[1] * e2[2] - d[2] * e2[1]; h[1] = d[2] * e2[0] - d[0] * e2[2]; h[2] = d[0] * e2[1] - d[1] * e2[0];
            for (int k = 0; k < 3; k++) det += e1[k] * h[k];
            if (fabs(det) < 1e-14) continue;
            for (int k = 0; k < 3; k++) u += s[k] * h[k];
            u /= det; if (u < 0 || u > 1) continue;
            q[0] = s[1] * e1[2] - s[2] * e1[1]; q[1] = s[2] * e1[0] - s[0] * e1[2]; q[2] = s[0] * e1[1] - s[1] * e1[0];
            for (int k = 0; k < 3; k++) { v += d[k] * q[k]; w += e2[k] * q[k]; }
            v /= det; if (v < 0 || u + v > 1) continue;
            w /= det; if (w > 1e-4 && w < best) { best = w; *back = det < 0; got = T->idx[j]; }
        }
    }
    *dist = best; return got;
}

static Tree tree(const float *tris, int nt) {
    Tree T = { tris, nt, malloc(sizeof(int) * (nt + 1)), malloc(sizeof(Node) * (2 * nt + 2)), 0 };
    for (int i = 0; i < nt; i++) T.idx[i] = i;
    if (nt > 0) grow(&T, 0, nt);
    return T;
}

/* From each place, a look along each of 'nd' ways: how many first meet the front of something, and how many its back. */
void sides(const float *tris, int nt, const float *pts, int np, const float *dirs, int nd, float far, float *out) {
    Tree T = tree(tris, nt);
    for (int i = 0; i < np; i++) {
        out[2 * i] = out[2 * i + 1] = 0;
        for (int r = 0; r < nd; r++) { float t; int back = 0; if (meet(&T, pts + 3 * i, dirs + 3 * r, far, &t, &back) >= 0) out[2 * i + back] += 1; }
    }
    free(T.idx); free(T.nodes);
}

/* One look from each place along a way of its own: which triangle it meets first (-1: none), and how far off. */
void cast(const float *tris, int nt, const float *pts, const float *dirs, int np, float far, int *who, float *dist, const int *owner, const int *mine) {
    Tree T = tree(tris, nt);
    whose = mine ? owner : 0;
    for (int i = 0; i < np; i++) { int back; if (mine) not_mine = mine[i]; who[i] = meet(&T, pts + 3 * i, dirs + 3 * i, far, dist + i, &back); }
    whose = 0;
    free(T.idx); free(T.nodes);
}

/* Which triangle covers each texel of a w x h sheet, and where in it. uv in texels; -1 = none. 'fat' (texels) also takes
   texels whose centre is just outside, so thin slivers and edges are painted by their own triangle. */
void lay_out(const float *uv, int nt, int w, int h, float fat, int *id, float *bary) {
    float *miss = malloc(sizeof(float) * w * h);
    for (int i = 0; i < w * h; i++) { id[i] = -1; miss[i] = 1e9f; }
    for (int t = 0; t < nt; t++) {
        const float *a = uv + 6 * t, *b = a + 2, *c = a + 4;
        float area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
        if (fabsf(area) < 1e-9f) continue;
        int x0 = (int)floorf(fminf(a[0], fminf(b[0], c[0])) - fat - 1), x1 = (int)ceilf(fmaxf(a[0], fmaxf(b[0], c[0])) + fat + 1);
        int y0 = (int)floorf(fminf(a[1], fminf(b[1], c[1])) - fat - 1), y1 = (int)ceilf(fmaxf(a[1], fmaxf(b[1], c[1])) + fat + 1);
        if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 > w - 1) x1 = w - 1; if (y1 > h - 1) y1 = h - 1;
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
            float px = x + 0.5f, py = y + 0.5f;
            float wa = ((b[0] - px) * (c[1] - py) - (b[1] - py) * (c[0] - px)) / area;
            float wb = ((c[0] - px) * (a[1] - py) - (c[1] - py) * (a[0] - px)) / area;
            float wc = 1 - wa - wb;
            float out = 0;
            if (wa < 0 || wb < 0 || wc < 0) {       /* how far outside, to the nearest point of an edge (not along a sharp corner's mitre) */
                out = 1e9f;
                for (int e = 0; e < 3; e++) {
                    const float *p = uv + 6 * t + 2 * e, *q = uv + 6 * t + 2 * ((e + 1) % 3);
                    float ex = q[0] - p[0], ey = q[1] - p[1], u = ((px - p[0]) * ex + (py - p[1]) * ey) / (ex * ex + ey * ey + 1e-12f);
                    u = u < 0 ? 0 : u > 1 ? 1 : u;
                    out = fminf(out, hypotf(p[0] + u * ex - px, p[1] + u * ey - py));
                }
            }
            if (out > fat) continue;
            int i = y * w + x;
            if (out < miss[i]) { miss[i] = out; id[i] = t; bary[3 * i] = wa; bary[3 * i + 1] = wb; bary[3 * i + 2] = wc; }
        }
    }
    free(miss);
}

/* Draws triangles (already in pixels, z = depth with bigger further, w = 1/depth for perspective-right depth) with textures. */
void draw(const float *xyzw, const float *uv, const float *light, const float *tint, const int *tex, int nt,
          const unsigned char *const *sheets, const int *sizes, int w, int h, float *zbuf, float *rgb, int twosided, int glow) {
    for (int t = 0; t < nt; t++) {
        const float *a = xyzw + 12 * t, *b = a + 4, *c = a + 8;
        if (a[3] <= 0 || b[3] <= 0 || c[3] <= 0) continue;
        float area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
        if (fabsf(area) < 1e-9f || (!twosided && area < 0)) continue;
        int x0 = (int)fmaxf(0, floorf(fminf(a[0], fminf(b[0], c[0])))), x1 = (int)fminf(w - 1, ceilf(fmaxf(a[0], fmaxf(b[0], c[0]))));
        int y0 = (int)fmaxf(0, floorf(fminf(a[1], fminf(b[1], c[1])))), y1 = (int)fminf(h - 1, ceilf(fmaxf(a[1], fmaxf(b[1], c[1]))));
        const float *U = uv + 6 * t, *L = light + 9 * t, *K = tint + 3 * t;
        int s = tex[t], tw = s >= 0 ? sizes[2 * s] : 1, th = s >= 0 ? sizes[2 * s + 1] : 1;
        const unsigned char *S = s >= 0 ? sheets[s] : 0;
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
            float px = x + 0.5f, py = y + 0.5f;
            float wa = ((b[0] - px) * (c[1] - py) - (b[1] - py) * (c[0] - px)) / area;
            float wb = ((c[0] - px) * (a[1] - py) - (c[1] - py) * (a[0] - px)) / area;
            float wc = 1 - wa - wb;
            if (wa < -1e-5f || wb < -1e-5f || wc < -1e-5f) continue;
            float iw = wa * a[3] + wb * b[3] + wc * c[3], z = 1.0f / iw;
            int i = y * w + x;
            if (z >= zbuf[i]) continue;
            float pa = wa * a[3] * z, pb = wb * b[3] * z, pc = 1 - pa - pb;
            float r = 1, g = 1, bl = 1, self = 0;
            if (S) {
                float u = pa * U[0] + pb * U[2] + pc * U[4], v = pa * U[1] + pb * U[3] + pc * U[5];
                int tx = (int)floorf(u * tw) % tw, ty = (int)floorf((1 - v) * th) % th;
                if (tx < 0) tx += tw; if (ty < 0) ty += th;
                const unsigned char *q = S + 4 * (ty * tw + tx);
                r = q[0] / 255.0f; g = q[1] / 255.0f; bl = q[2] / 255.0f;
                if (glow) self = 1 - q[3] / 255.0f;
                else if (q[3] < 100) continue;
            }
            zbuf[i] = z;
            float l0 = pa * L[0] + pb * L[3] + pc * L[6], l1 = pa * L[1] + pb * L[4] + pc * L[7], l2 = pa * L[2] + pb * L[5] + pc * L[8];
            l0 += (1.25f - l0) * self; l1 += (1.25f - l1) * self; l2 += (1.25f - l2) * self;
            rgb[3 * i] = r * K[0] * l0; rgb[3 * i + 1] = g * K[1] * l1; rgb[3 * i + 2] = bl * K[2] * l2;
        }
    }
}

/* Packs charts into an n x n sheet, texel by texel. tri: triangles' uv in metres, each belonging to chart[t]; every chart keeps
   its own texels plus a skirt (so nothing bleeds into its neighbour) and is laid at a whole texel, upright or on its side.
   Tries the biggest scale first. Fills place[c] = (dx, dy, side) and returns the scale in texels a metre (0 = no fit). */
typedef unsigned long long u64;
static int near_tri(const float *p, float x, float y, float r) {
    float s = (p[2] - p[0]) * (p[5] - p[1]) - (p[3] - p[1]) * (p[4] - p[0]);
    int in = 1;
    float best = 1e9f;
    for (int k = 0; k < 3; k++) {
        const float *a = p + 2 * k, *b = p + 2 * ((k + 1) % 3);
        float ex = b[0] - a[0], ey = b[1] - a[1], cx = ex * (y - a[1]) - ey * (x - a[0]);
        if (cx * s < 0) in = 0;
        float t = ((x - a[0]) * ex + (y - a[1]) * ey) / (ex * ex + ey * ey + 1e-12f);
        t = t < 0 ? 0 : t > 1 ? 1 : t;
        float dx = a[0] + t * ex - x, dy = a[1] + t * ey - y, d = dx * dx + dy * dy;
        if (d < best) best = d;
    }
    return in || best <= r * r;
}

float pack(const float *tri, const int *chart, int nt, int nc, int n, float skirt, float first, int *place) {
    int W = (n + 63) / 64;
    int *order = malloc(sizeof(int) * nc), *from = calloc(nc + 1, sizeof(int)), *list = malloc(sizeof(int) * nt);
    float *lo = malloc(sizeof(float) * 2 * nc), *hi = malloc(sizeof(float) * 2 * nc);
    for (int c = 0; c < nc; c++) { lo[2 * c] = lo[2 * c + 1] = 1e9f; hi[2 * c] = hi[2 * c + 1] = -1e9f; order[c] = c; }
    for (int t = 0; t < nt; t++) {
        int c = chart[t]; from[c + 1]++;
        for (int k = 0; k < 3; k++) for (int j = 0; j < 2; j++) {
            float v = tri[6 * t + 2 * k + j];
            if (v < lo[2 * c + j]) lo[2 * c + j] = v; if (v > hi[2 * c + j]) hi[2 * c + j] = v;
        }
    }
    for (int c = 0; c < nc; c++) from[c + 1] += from[c];
    int *fill = malloc(sizeof(int) * (nc + 1)); memcpy(fill, from, sizeof(int) * (nc + 1));
    for (int t = 0; t < nt; t++) list[fill[chart[t]]++] = t;
    for (int i = 1; i < nc; i++) {                                  /* biggest first */
        int c = order[i], j = i; float w = hi[2 * c] - lo[2 * c], h = hi[2 * c + 1] - lo[2 * c + 1], a = w * h + 0.2f * (w > h ? w : h) * (w > h ? w : h);
        while (j > 0) { int d = order[j - 1]; float ww = hi[2 * d] - lo[2 * d], hh = hi[2 * d + 1] - lo[2 * d + 1], b = ww * hh + 0.2f * (ww > hh ? ww : hh) * (ww > hh ? ww : hh);
            if (b >= a) break; order[j] = d; j--; }
        order[j] = c;
    }
    u64 *used = malloc(sizeof(u64) * W * n), *mask = malloc(sizeof(u64) * 2 * W * n);
    float scale = first;
    int ok = 0, pad = (int)ceilf(skirt);
    for (int tries = 0; tries < 90 && !ok; tries++, scale *= 0.965f) {
        memset(used, 0, sizeof(u64) * W * n);
        ok = 1;
        int lastw[2] = {0, 0}, lasth[2] = {0, 0}, lasty = 0;
        for (int i = 0; i < nc && ok; i++) {
            int c = order[i], bx = -1, by = -1, bs = 0;
            for (int side = 0; side < 2; side++) {
                float w = (hi[2 * c + side] - lo[2 * c + side]) * scale, h = (hi[2 * c + 1 - side] - lo[2 * c + 1 - side]) * scale;
                int mw = (int)ceilf(w) + 2 * pad, mh = (int)ceilf(h) + 2 * pad;
                if (mw > n || mh > n) continue;
                u64 *m = mask + side * W * n;
                memset(m, 0, sizeof(u64) * W * mh);
                for (int q = from[c]; q < from[c + 1]; q++) {
                    float p[6]; const float *t = tri + 6 * list[q];
                    float x0 = 1e9f, x1 = -1e9f, y0 = 1e9f, y1 = -1e9f;
                    for (int k = 0; k < 3; k++) {
                        float a = (t[2 * k + side] - lo[2 * c + side]) * scale + pad, b = (t[2 * k + 1 - side] - lo[2 * c + 1 - side]) * scale + pad;
                        p[2 * k] = a; p[2 * k + 1] = b;
                        if (a < x0) x0 = a; if (a > x1) x1 = a; if (b < y0) y0 = b; if (b > y1) y1 = b;
                    }
                    for (int y = (int)fmaxf(0, y0 - skirt - 0.5f); y < mh && y <= y1 + skirt; y++)
                        for (int x = (int)fmaxf(0, x0 - skirt - 0.5f); x < mw && x <= x1 + skirt; x++)
                            if (!(m[y * W + x / 64] >> (x & 63) & 1) && near_tri(p, x + 0.5f, y + 0.5f, skirt)) m[y * W + x / 64] |= 1ull << (x & 63);
                }
                int stop = bx < 0 ? n - mh : (by < n - mh ? by : n - mh), found = 0;
                for (int y = 0; y <= stop && !found; y++) for (int x = 0; x + mw <= n; x++) {
                    int sh = x & 63, wd = x / 64, clash = 0, words = (mw + 63) / 64;
                    for (int r = 0; r < mh && !clash; r++) {
                        const u64 *u = used + (y + r) * W + wd, *mm = m + r * W;
                        for (int k = 0; k < words; k++) {
                            if (u[k] & (mm[k] << sh)) { clash = 1; break; }
                            if (sh && wd + k + 1 < W && (u[k + 1] & (mm[k] >> (64 - sh)))) { clash = 1; break; }
                        }
                    }
                    if (!clash) { if (bx < 0 || y < by) { bx = x; by = y; bs = side; } found = 1; break; }
                }
            }
            if (bx < 0) { ok = 0; break; }
            float h = (hi[2 * c + 1 - bs] - lo[2 * c + 1 - bs]) * scale, w = (hi[2 * c + bs] - lo[2 * c + bs]) * scale;
            int mw = (int)ceilf(w) + 2 * pad, mh = (int)ceilf(h) + 2 * pad, words = (mw + 63) / 64, sh = bx & 63, wd = bx / 64;
            u64 *m = mask + bs * W * n;
            for (int r = 0; r < mh; r++) for (int k = 0; k < words; k++) {
                used[(by + r) * W + wd + k] |= m[r * W + k] << sh;
                if (sh && wd + k + 1 < W) used[(by + r) * W + wd + k + 1] |= m[r * W + k] >> (64 - sh);
            }
            place[3 * c] = bx + pad; place[3 * c + 1] = by + pad; place[3 * c + 2] = bs;
        }
        if (ok) break;
    }
    free(order); free(from); free(list); free(lo); free(hi); free(fill); free(used); free(mask);
    return ok ? scale : 0;
}

/* ---- which pieces of a thing touch each other: nothing may hang in the air beside the rest of it */
static float dot3(const float *a, const float *b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
static float clamp1(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
static float pt_tri2(const float *p, const float *a, const float *b, const float *c) {
    float ab[3], ac[3], ap[3], bp[3], cp[3], q[3]; int i;
    for (i = 0; i < 3; i++) { ab[i] = b[i] - a[i]; ac[i] = c[i] - a[i]; ap[i] = p[i] - a[i]; bp[i] = p[i] - b[i]; cp[i] = p[i] - c[i]; }
    float d1 = dot3(ab, ap), d2 = dot3(ac, ap), d3 = dot3(ab, bp), d4 = dot3(ac, bp), d5 = dot3(ab, cp), d6 = dot3(ac, cp), v, w, s;
    if (d1 <= 0 && d2 <= 0) return dot3(ap, ap);
    if (d3 >= 0 && d4 <= d3) return dot3(bp, bp);
    if (d6 >= 0 && d5 <= d6) return dot3(cp, cp);
    float vc = d1 * d4 - d3 * d2, vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4;
    if (vc <= 0 && d1 >= 0 && d3 <= 0) { v = d1 / (d1 - d3 + 1e-20f); w = 0; }
    else if (vb <= 0 && d2 >= 0 && d6 <= 0) { v = 0; w = d2 / (d2 - d6 + 1e-20f); }
    else if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) { w = (d4 - d3) / (d4 - d3 + d5 - d6 + 1e-20f); v = 1 - w; }
    else { s = va + vb + vc; if (s < 1e-20f && s > -1e-20f) return 1e9f; v = vb / s; w = vc / s; }
    for (i = 0; i < 3; i++) q[i] = ap[i] - v * ab[i] - w * ac[i];
    return dot3(q, q);
}
static float seg_seg2(const float *p1, const float *q1, const float *p2, const float *q2) {
    float d1[3], d2[3], r[3], c[3], s, t; int i;
    for (i = 0; i < 3; i++) { d1[i] = q1[i] - p1[i]; d2[i] = q2[i] - p2[i]; r[i] = p1[i] - p2[i]; }
    float a = dot3(d1, d1), e = dot3(d2, d2), f = dot3(d2, r);
    if (a < 1e-14f && e < 1e-14f) return dot3(r, r);
    if (a < 1e-14f) { s = 0; t = clamp1(f / e); }
    else {
        float cc = dot3(d1, r);
        if (e < 1e-14f) { t = 0; s = clamp1(-cc / a); }
        else {
            float b = dot3(d1, d2), den = a * e - b * b;
            s = den > 1e-14f ? clamp1((b * f - cc * e) / den) : 0; t = (b * s + f) / e;
            if (t < 0) { t = 0; s = clamp1(-cc / a); } else if (t > 1) { t = 1; s = clamp1((b - cc) / a); }
        }
    }
    for (i = 0; i < 3; i++) c[i] = r[i] + d1[i] * s - d2[i] * t;
    return dot3(c, c);
}
static int seg_tri(const float *p, const float *q, const float *a, const float *b, const float *c) {
    float d[3], ab[3], ac[3], h[3], s[3], k[3]; int i;
    for (i = 0; i < 3; i++) { d[i] = q[i] - p[i]; ab[i] = b[i] - a[i]; ac[i] = c[i] - a[i]; s[i] = p[i] - a[i]; }
    h[0] = d[1] * ac[2] - d[2] * ac[1]; h[1] = d[2] * ac[0] - d[0] * ac[2]; h[2] = d[0] * ac[1] - d[1] * ac[0];
    float e = dot3(ab, h); if (e > -1e-12f && e < 1e-12f) return 0;
    float u = dot3(s, h) / e; if (u < 0 || u > 1) return 0;
    k[0] = s[1] * ab[2] - s[2] * ab[1]; k[1] = s[2] * ab[0] - s[0] * ab[2]; k[2] = s[0] * ab[1] - s[1] * ab[0];
    float v = dot3(d, k) / e; if (v < 0 || u + v > 1) return 0;
    float t = dot3(ac, k) / e; return t >= 0 && t <= 1;
}
static int tris_near(const float *A, const float *B, float near2) {
    int i, j;
    for (i = 0; i < 3; i++) { if (seg_tri(A + i * 3, A + (i + 1) % 3 * 3, B, B + 3, B + 6)) return 1; if (seg_tri(B + i * 3, B + (i + 1) % 3 * 3, A, A + 3, A + 6)) return 1; }
    for (i = 0; i < 3; i++) { if (pt_tri2(A + i * 3, B, B + 3, B + 6) <= near2) return 1; if (pt_tri2(B + i * 3, A, A + 3, A + 6) <= near2) return 1; }
    for (i = 0; i < 3; i++) for (j = 0; j < 3; j++) if (seg_seg2(A + i * 3, A + (i + 1) % 3 * 3, B + j * 3, B + (j + 1) % 3 * 3) <= near2) return 1;
    return 0;
}
static const float *sort_by; static int by_lo(const void *a, const void *b) { float x = sort_by[*(const int *)a * 6], y = sort_by[*(const int *)b * 6]; return x < y ? -1 : x > y; }
static int top_of(int *root, int a) { while (root[a] != a) { root[a] = root[root[a]]; a = root[a]; } return a; }
/* piece: whose each triangle is; root (a piece each, filled in): pieces with the same root hang together. pairs, if given, gets every pair that touches (up to most); returns how many. */
int touching(const float *tris, const int *piece, int nt, int np, float near, int *root, int *pairs, int most) {
    float *box = malloc(sizeof(float) * 6 * (nt + 1)), near2 = near * near; int *order = malloc(sizeof(int) * (nt + 1)), i, j, k, n = 0;
    for (i = 0; i < np; i++) root[i] = i;
    for (i = 0; i < nt; i++) { order[i] = i; for (k = 0; k < 3; k++) { float a = tris[i * 9 + k], b = tris[i * 9 + 3 + k], c = tris[i * 9 + 6 + k]; box[i * 6 + k] = (a < b ? (a < c ? a : c) : (b < c ? b : c)) - near; box[i * 6 + 3 + k] = a > b ? (a > c ? a : c) : (b > c ? b : c); } }
    sort_by = box; qsort(order, nt, sizeof(int), by_lo);
    for (i = 0; i < nt; i++) {
        const float *P = box + order[i] * 6; int a = piece[order[i]];
        for (j = i + 1; j < nt; j++) {
            const float *Q = box + order[j] * 6; if (Q[0] > P[3]) break;
            int b = piece[order[j]]; if (a == b || Q[1] > P[4] || Q[2] > P[5] || P[1] > Q[4] || P[2] > Q[5]) continue;
            int ra = top_of(root, a), rb = top_of(root, b); if (ra == rb) continue;
            if (tris_near(tris + order[i] * 9, tris + order[j] * 9, near2)) { root[ra] = rb; if (pairs && n < most) { pairs[n * 2] = a; pairs[n * 2 + 1] = b; } n++; }
        }
    }
    for (i = 0; i < np; i++) root[i] = top_of(root, i);
    free(box); free(order); return n;
}
