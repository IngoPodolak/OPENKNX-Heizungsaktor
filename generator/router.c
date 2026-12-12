// Simple 2-layer grid maze router (A*) with per-class clearance checks.
// Grid: owner[layer][y*nx+x] : 0 free, -1 blocked for all, >0 net id
//       ocls [layer][...]    : clearance class index of the owner (for pairwise clearance)
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>

typedef struct { int nx, ny; double pitch; int *owner[2]; unsigned char *ocls[2]; } Grid;

static Grid G;
static double CL[16];           // clearance per class (mm)
static int    NOFF;             // disk offsets
static int   *OFFX, *OFFY;
static float *OFFD;
static int   RMAX;

void rt_init(int nx, int ny, double pitch, int *own0, int *own1, unsigned char *c0, unsigned char *c1, double *cl, int ncl, double rmax_mm) {
    G.nx = nx; G.ny = ny; G.pitch = pitch;
    G.owner[0] = own0; G.owner[1] = own1; G.ocls[0] = c0; G.ocls[1] = c1;
    for (int i = 0; i < ncl; i++) CL[i] = cl[i];
    RMAX = (int)ceil(rmax_mm / pitch) + 1;
    int cap = (2 * RMAX + 1) * (2 * RMAX + 1);
    OFFX = malloc(cap * sizeof(int)); OFFY = malloc(cap * sizeof(int)); OFFD = malloc(cap * sizeof(float));
    NOFF = 0;
    for (int r = 0; r <= RMAX; r++)  // ordered roughly by distance (ring by ring)
        for (int dy = -r; dy <= r; dy++)
            for (int dx = -r; dx <= r; dx++) {
                if (abs(dx) != r && abs(dy) != r) continue;
                double d = sqrt(dx * dx + dy * dy) * pitch;
                if (d > rmax_mm + pitch) continue;
                OFFX[NOFF] = dx; OFFY[NOFF] = dy; OFFD[NOFF] = (float)d; NOFF++;
            }
}

// cache per routing call: 0 unknown, 1 ok, 2 blocked   (per layer)
static unsigned char *CACHE[2];
static int CACHE_N = 0;
long LAST_ITERS = 0;
long rt_iters(void) { return LAST_ITERS; }

static unsigned char *CACHEV[2];
static int cell_ok_c(unsigned char **CA, int L, int x, int y, int net, int ncls, double halfw);
static int cell_ok(int L, int x, int y, int net, int ncls, double halfw) { return cell_ok_c(CACHE, L, x, y, net, ncls, halfw); }
static int via_ok(int L, int x, int y, int net, int ncls, double halfw) { return cell_ok_c(CACHEV, L, x, y, net, ncls, halfw); }
static int cell_ok_c(unsigned char **CACHE, int L, int x, int y, int net, int ncls, double halfw) {
    int idx = y * G.nx + x;
    unsigned char c = CACHE[L][idx];
    if (c) return c == 1;
    int o = G.owner[L][idx];
    if (o == -1 || (o > 0 && o != net)) { CACHE[L][idx] = 2; return 0; }
    double cln = CL[ncls];
    for (int i = 0; i < NOFF; i++) {
        int xx = x + OFFX[i], yy = y + OFFY[i];
        if (xx < 0 || yy < 0 || xx >= G.nx || yy >= G.ny) { if (OFFD[i] < halfw + 0.3) { CACHE[L][idx] = 2; return 0; } continue; }
        int oo = G.owner[L][yy * G.nx + xx];
        if (oo == 0 || oo == net) continue;
        double need;
        if (oo == -1) need = halfw + 0.05;          // hard obstacle (edge/keepout): only copper itself
        else { double cc = CL[G.ocls[L][yy * G.nx + xx]]; need = (cc > cln ? cc : cln) + halfw; }
        if (OFFD[i] < need - 0.005) { CACHE[L][idx] = 2; return 0; }
    }
    CACHE[L][idx] = 1;
    return 1;
}

// binary heap
typedef struct { float f; int node; } HE;
static HE *H; static int HN, HCAP;
static void hpush(float f, int node) {
    if (HN >= HCAP) { HCAP = HCAP ? HCAP * 2 : 1 << 16; H = realloc(H, HCAP * sizeof(HE)); }
    int i = HN++; H[i].f = f; H[i].node = node;
    while (i > 0) { int p = (i - 1) / 2; if (H[p].f <= H[i].f) break; HE t = H[p]; H[p] = H[i]; H[i] = t; i = p; }
}
static HE hpop(void) {
    HE r = H[0]; H[0] = H[--HN]; int i = 0;
    for (;;) { int l = 2 * i + 1, rr = l + 1, m = i;
        if (l < HN && H[l].f < H[m].f) m = l; if (rr < HN && H[rr].f < H[m].f) m = rr;
        if (m == i) break; HE t = H[m]; H[m] = H[i]; H[i] = t; i = m; }
    return r;
}

// route from source cells to target cells (both given as node lists node = L*N + idx)
// returns path length in out (nodes), or -1
int rt_route(int net, int ncls, double halfw, double via_half, double via_cost, int *src, int nsrc, int *dst, int ndst,
             int *out, int maxout, int bx0, int by0, int bx1, int by1, double layer_bias) {
    int N = G.nx * G.ny;
    if (CACHE_N != N) { free(CACHE[0]); free(CACHE[1]); CACHE[0] = malloc(N); CACHE[1] = malloc(N); free(CACHEV[0]); free(CACHEV[1]); CACHEV[0] = malloc(N); CACHEV[1] = malloc(N); CACHE_N = N; }
    memset(CACHE[0], 0, N); memset(CACHE[1], 0, N); memset(CACHEV[0], 0, N); memset(CACHEV[1], 0, N);
    float *g = malloc(2 * N * sizeof(float)); int *prev = malloc(2 * N * sizeof(int));
    unsigned char *goal = calloc(2 * N, 1);
    for (int i = 0; i < 2 * N; i++) { g[i] = 1e30f; prev[i] = -1; }
    double tx = 0, ty = 0;
    for (int i = 0; i < ndst; i++) { goal[dst[i]] = 1; int idx = dst[i] % N; tx += idx % G.nx; ty += idx / G.nx; }
    tx /= ndst; ty /= ndst;
    HN = 0;
    int nok = 0;
    for (int i = 0; i < nsrc; i++) { int idx = src[i] % N, L = src[i] / N;
        if (!cell_ok(L, idx % G.nx, idx / G.nx, net, ncls, halfw)) continue;
        g[src[i]] = 0; nok++;
        double h = hypot(idx % G.nx - tx, idx / G.nx - ty); hpush((float)h, src[i]); }
    if (nok == 0) for (int i = 0; i < nsrc; i++) { g[src[i]] = 0; int idx = src[i] % N;
        double h = hypot(idx % G.nx - tx, idx / G.nx - ty); hpush((float)h, src[i]); }
    static const int DX[8] = {1, -1, 0, 0, 1, 1, -1, -1}, DY[8] = {0, 0, 1, -1, 1, -1, 1, -1};
    static const float DC[8] = {1, 1, 1, 1, 1.41421f, 1.41421f, 1.41421f, 1.41421f};
    int found = -1; long iters = 0; LAST_ITERS = 0;
    while (HN > 0) {
        HE e = hpop(); int nd = e.node; int L = nd / N, idx = nd % N; int x = idx % G.nx, y = idx / G.nx;
        if (++iters > 2500000) break; LAST_ITERS = iters;
        if (goal[nd]) { found = nd; break; }
        float gc = g[nd];
        if (e.f - (float)hypot(x - tx, y - ty) > gc + 1e-3f) continue;   // stale
        for (int k = 0; k < 8; k++) {
            int xx = x + DX[k], yy = y + DY[k];
            if (xx < bx0 || yy < by0 || xx > bx1 || yy > by1) continue;
            int ni = yy * G.nx + xx, nn = L * N + ni;
            // layer preference: top prefers horizontal, bottom vertical
            float pen = 0;
            if (layer_bias > 0) { if (L == 0 && DX[k] == 0) pen = (float)layer_bias; if (L == 1 && DY[k] == 0) pen = (float)layer_bias; }
            float ng = gc + DC[k] + pen;
            if (ng >= g[nn]) continue;
            if (!cell_ok(L, xx, yy, net, ncls, halfw)) continue;
            if (k >= 4) { // diagonal: also both orthogonal neighbours must be ok (no corner cutting)
                if (!cell_ok(L, x + DX[k], y, net, ncls, halfw) || !cell_ok(L, x, y + DY[k], net, ncls, halfw)) continue; }
            g[nn] = ng; prev[nn] = nd; hpush(ng + (float)hypot(xx - tx, yy - ty), nn);
        }
        // via
        int L2 = 1 - L, n2 = L2 * N + idx;
        float ng = gc + (float)via_cost;
        if (ng < g[n2] && via_ok(L2, x, y, net, ncls, via_half) && via_ok(L, x, y, net, ncls, via_half)) {
            g[n2] = ng; prev[n2] = nd; hpush(ng + (float)hypot(x - tx, y - ty), n2); }
    }
    int len = -1;
    if (found >= 0) {
        len = 0; int c = found;
        while (c >= 0 && len < maxout) { out[len++] = c; c = prev[c]; }
    }
    free(g); free(prev); free(goal);
    return len;
}

// mark copper of a routed path: disk of radius halfw around each node
void rt_mark(int net, int ncls, double halfw, int *nodes, int n, int *isvia, double via_half) {
    int N = G.nx * G.ny;
    int r = (int)ceil(halfw / G.pitch);
    for (int i = 0; i < n; i++) {
        int L = nodes[i] / N, idx = nodes[i] % N, x = idx % G.nx, y = idx / G.nx;
        int layers[2] = {L, L}; double hw = halfw + G.pitch * 0.6; int rr = r + 1; int nl = 1;
        if (isvia[i]) { layers[1] = 1 - L; nl = 2; hw = via_half + G.pitch * 0.6; rr = (int)ceil(via_half / G.pitch) + 1; }
        for (int q = 0; q < nl; q++) {
            int LL = layers[q];
            for (int dy = -rr; dy <= rr; dy++) for (int dx = -rr; dx <= rr; dx++) {
                if (hypot(dx, dy) * G.pitch > hw + 1e-6) continue;
                int xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= G.nx || yy >= G.ny) continue;
                int j = yy * G.nx + xx;
                if (G.owner[LL][j] == 0) { G.owner[LL][j] = net; G.ocls[LL][j] = (unsigned char)ncls; }
            }
        }
    }
}

void rt_unmark(int net, int *mask0, int *mask1) {
    // restore cells that were set by routing (mask = 1 where original owner was 0)
    int N = G.nx * G.ny;
    for (int j = 0; j < N; j++) {
        if (mask0[j] && G.owner[0][j] == net) G.owner[0][j] = 0;
        if (mask1[j] && G.owner[1][j] == net) G.owner[1][j] = 0;
    }
}

int rt_cellok(int L, int x, int y, int net, int ncls, double halfw) {
    int N = G.nx * G.ny;
    if (CACHE_N != N) { free(CACHE[0]); free(CACHE[1]); CACHE[0] = malloc(N); CACHE[1] = malloc(N); CACHE_N = N; }
    memset(CACHE[0], 0, N); memset(CACHE[1], 0, N);
    return cell_ok(L, x, y, net, ncls, halfw);
}
int rt_nearest(int L, int x, int y, int net, double *dist) {
    // returns owner of nearest foreign copper within RMAX and its distance
    double best = 1e9; int bo = 0;
    for (int i = 0; i < NOFF; i++) { int xx = x + OFFX[i], yy = y + OFFY[i];
        if (xx < 0 || yy < 0 || xx >= G.nx || yy >= G.ny) continue;
        int oo = G.owner[L][yy * G.nx + xx]; if (oo == 0 || oo == net) continue;
        if (OFFD[i] < best) { best = OFFD[i]; bo = oo; } }
    *dist = best; return bo;
}

int rt_flood(int L0, int x0, int y0, int net, int ncls, double halfw, double via_half, int maxn, int *mark) {
    int N = G.nx * G.ny;
    if (CACHE_N != N) { free(CACHE[0]); free(CACHE[1]); CACHE[0] = malloc(N); CACHE[1] = malloc(N); CACHE_N = N; }
    memset(CACHE[0], 0, N); memset(CACHE[1], 0, N);
    int *q = malloc(2 * N * sizeof(int)); int h = 0, t = 0;
    int s = L0 * N + y0 * G.nx + x0; q[t++] = s; mark[s] = 1;
    while (h < t && t < maxn) {
        int nd = q[h++]; int L = nd / N, idx = nd % N, x = idx % G.nx, y = idx / G.nx;
        int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1};
        for (int k = 0; k < 4; k++) { int xx = x + dx[k], yy = y + dy[k];
            if (xx < 0 || yy < 0 || xx >= G.nx || yy >= G.ny) continue;
            int nn = L * N + yy * G.nx + xx; if (mark[nn]) continue;
            if (!cell_ok(L, xx, yy, net, ncls, halfw)) continue; mark[nn] = 1; q[t++] = nn; }
        int n2 = (1 - L) * N + idx;
        if (!mark[n2] && cell_ok(1 - L, x, y, net, ncls, via_half)) { mark[n2] = 1; q[t++] = n2; }
    }
    free(q); return t;
}

// flood over copper of 'net' (owner==net) from seeds; writes labval into lab[] (size 2N); returns count
int rt_flood_net(int net, int *seeds, int nseeds, int *lab, int labval, unsigned char *thru) {
    int N = G.nx * G.ny;
    int *q = malloc(2 * N * sizeof(int)); int h = 0, t = 0;
    for (int i = 0; i < nseeds; i++) { int s = seeds[i]; if (lab[s] == 0 && G.owner[s / N][s % N] == net) { lab[s] = labval; q[t++] = s; } }
    while (h < t) {
        int nd = q[h++]; int L = nd / N, idx = nd % N, x = idx % G.nx, y = idx / G.nx;
        int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1};
        for (int k = 0; k < 4; k++) { int xx = x + dx[k], yy = y + dy[k];
            if (xx < 0 || yy < 0 || xx >= G.nx || yy >= G.ny) continue;
            int j = yy * G.nx + xx, nn = L * N + j;
            if (lab[nn] || G.owner[L][j] != net) continue; lab[nn] = labval; q[t++] = nn; }
        int n2 = (1 - L) * N + idx;
        if (!lab[n2] && G.owner[1 - L][idx] == net && thru[idx]) { lab[n2] = labval; q[t++] = n2; }
    }
    free(q); return t;
}

int rt_flood_core(int net, int *seeds, int nseeds, int *lab, int labval, unsigned char *thru, int *core0, int *core1) {
    int N = G.nx * G.ny; int *core[2] = {core0, core1};
    int *q = malloc(2 * N * sizeof(int)); int h = 0, t = 0;
    for (int i = 0; i < nseeds; i++) { int s = seeds[i]; if (lab[s] == 0 && core[s / N][s % N] == net) { lab[s] = labval; q[t++] = s; } }
    while (h < t) {
        int nd = q[h++]; int L = nd / N, idx = nd % N, x = idx % G.nx, y = idx / G.nx;
        int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1};
        for (int k = 0; k < 4; k++) { int xx = x + dx[k], yy = y + dy[k];
            if (xx < 0 || yy < 0 || xx >= G.nx || yy >= G.ny) continue;
            int j = yy * G.nx + xx, nn = L * N + j;
            if (lab[nn] || core[L][j] != net) continue; lab[nn] = labval; q[t++] = nn; }
        int n2 = (1 - L) * N + idx;
        if (!lab[n2] && core[1 - L][idx] == net && thru[idx]) { lab[n2] = labval; q[t++] = n2; }
    }
    free(q); return t;
}
void rt_mark_core(int net, int *core0, int *core1, double halfw, int *nodes, int n, int *isvia, double via_half) {
    int N = G.nx * G.ny; int *core[2] = {core0, core1};
    for (int i = 0; i < n; i++) {
        int L = nodes[i] / N, idx = nodes[i] % N, x = idx % G.nx, y = idx / G.nx;
        double hw = (isvia[i] ? via_half : halfw) - G.pitch; if (hw < 0) hw = 0;
        int rr = (int)ceil(hw / G.pitch);
        for (int q = 0; q < (isvia[i] ? 2 : 1); q++) { int LL = q ? 1 - L : L;
            for (int dy = -rr; dy <= rr; dy++) for (int dx = -rr; dx <= rr; dx++) {
                if (hypot(dx, dy) * G.pitch > hw + 1e-6) continue;
                int xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= G.nx || yy >= G.ny) continue;
                int j = yy * G.nx + xx; if (core[LL][j] == 0) core[LL][j] = net; } }
    }
}
