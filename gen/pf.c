// Negotiated-congestion (PathFinder) grid router, 2 layers, single clearance class family.
#include <stdlib.h>
#include <string.h>
#include <math.h>

static int NX, NY, N;
static double P;                // pitch
static int *ST[2];              // static owner (inflated by clr/2): 0 free, -1 blocked, >0 net
static short *USE[2];           // dynamic usage count (footprints)
static float *HIST[2];          // history cost
static int *CNT;                // scratch

void pf_init(int nx, int ny, double pitch, int *st0, int *st1, short *u0, short *u1, float *h0, float *h1) {
    NX = nx; NY = ny; N = nx * ny; P = pitch; ST[0] = st0; ST[1] = st1; USE[0] = u0; USE[1] = u1; HIST[0] = h0; HIST[1] = h1;
}

typedef struct { float f; int node; } HE;
static HE *H; static int HN, HCAP;
static void hpush(float f, int node) { if (HN >= HCAP) { HCAP = HCAP ? HCAP * 2 : 1 << 16; H = realloc(H, HCAP * sizeof(HE)); }
    int i = HN++; H[i].f = f; H[i].node = node;
    while (i > 0) { int p = (i - 1) / 2; if (H[p].f <= H[i].f) break; HE t = H[p]; H[p] = H[i]; H[i] = t; i = p; } }
static HE hpop(void) { HE r = H[0]; H[0] = H[--HN]; int i = 0;
    for (;;) { int l = 2 * i + 1, rr = l + 1, m = i; if (l < HN && H[l].f < H[m].f) m = l; if (rr < HN && H[rr].f < H[m].f) m = rr;
        if (m == i) break; HE t = H[m]; H[m] = H[i]; H[i] = t; i = m; } return r; }

static int DR; static int *DOX, *DOY, DN;     // disk offsets for current radius
static void make_disk(double r) {
    int R = (int)ceil(r / P); DR = R; free(DOX); free(DOY); DOX = malloc((2*R+1)*(2*R+1)*sizeof(int)); DOY = malloc((2*R+1)*(2*R+1)*sizeof(int)); DN = 0;
    for (int dy = -R; dy <= R; dy++) for (int dx = -R; dx <= R; dx++) if (hypot(dx, dy) * P <= r + 1e-9) { DOX[DN] = dx; DOY[DN] = dy; DN++; }
}
static int VR; static int *VOX, *VOY, VN;
static void make_vdisk(double r) {
    int R = (int)ceil(r / P); free(VOX); free(VOY); VOX = malloc((2*R+1)*(2*R+1)*sizeof(int)); VOY = malloc((2*R+1)*(2*R+1)*sizeof(int)); VN = 0;
    for (int dy = -R; dy <= R; dy++) for (int dx = -R; dx <= R; dx++) if (hypot(dx, dy) * P <= r + 1e-9) { VOX[VN] = dx; VOY[VN] = dy; VN++; }
}

// cost of placing copper centre at (L,x,y) for net; returns <0 if blocked
static float *CC[2]; static int CCN = 0;
static float cell_cost(int L, int x, int y, int net, float pfac, int via) {
    int idx = y * NX + x;
    if (!via && CC[L][idx] != 0) return CC[L][idx];
    int n = via ? VN : DN; int *ox = via ? VOX : DOX, *oy = via ? VOY : DOY;
    int maxu = 0;
    for (int i = 0; i < n; i++) {
        int xx = x + ox[i], yy = y + oy[i];
        if (xx < 0 || yy < 0 || xx >= NX || yy >= NY) { if (!via) CC[L][idx] = -1; return -1; }
        int j = yy * NX + xx; int s = ST[L][j];
        if (s == -1 || (s > 0 && s != net)) { if (!via) CC[L][idx] = -1; return -1; }
        int u = USE[L][j]; if (u > maxu) maxu = u;
    }
    float c = 1.0f + HIST[L][idx] + pfac * maxu;
    if (!via) CC[L][idx] = c;
    return c;
}

int pf_route(int net, double halfw, double rfoot, double vrfoot, float viacost, float pfac,
             int *src, int nsrc, int *dst, int ndst, int *out, int maxout, int bx0, int by0, int bx1, int by1, float bias) {
    if (CCN != N) { free(CC[0]); free(CC[1]); CC[0] = malloc(N * sizeof(float)); CC[1] = malloc(N * sizeof(float)); CCN = N; }
    memset(CC[0], 0, N * sizeof(float)); memset(CC[1], 0, N * sizeof(float));
    make_disk(rfoot); make_vdisk(vrfoot);
    float *g = malloc(2 * N * sizeof(float)); int *prev = malloc(2 * N * sizeof(int)); unsigned char *goal = calloc(2 * N, 1);
    for (int i = 0; i < 2 * N; i++) { g[i] = 1e30f; prev[i] = -1; }
    double tx = 0, ty = 0;
    for (int i = 0; i < ndst; i++) { goal[dst[i]] = 1; int idx = dst[i] % N; tx += idx % NX; ty += idx / NX; }
    tx /= ndst; ty /= ndst;
    HN = 0;
    for (int i = 0; i < nsrc; i++) { g[src[i]] = 0; int idx = src[i] % N; hpush((float)hypot(idx % NX - tx, idx / NX - ty), src[i]); }
    static const int DX[8] = {1, -1, 0, 0, 1, 1, -1, -1}, DY[8] = {0, 0, 1, -1, 1, -1, 1, -1};
    static const float DC[8] = {1, 1, 1, 1, 1.41421f, 1.41421f, 1.41421f, 1.41421f};
    int found = -1; long it = 0;
    while (HN > 0) {
        HE e = hpop(); int nd = e.node, L = nd / N, idx = nd % N, x = idx % NX, y = idx / NX;
        if (++it > 4000000) break;
        if (goal[nd]) { found = nd; break; }
        float gc = g[nd];
        if (e.f - (float)hypot(x - tx, y - ty) > gc + 1e-3f) continue;
        for (int k = 0; k < 8; k++) {
            int xx = x + DX[k], yy = y + DY[k];
            if (xx < bx0 || yy < by0 || xx > bx1 || yy > by1) continue;
            int nn = L * N + yy * NX + xx;
            float c = cell_cost(L, xx, yy, net, pfac, 0); if (c < 0) continue;
            if (k >= 4) {
                float c1 = cell_cost(L, x + DX[k], y, net, pfac, 0), c2 = cell_cost(L, x, y + DY[k], net, pfac, 0);
                if (c1 < 0 || c2 < 0) continue; }
            float pen = 0; if (bias > 0) { if (L == 0 && DX[k] == 0) pen = bias; if (L == 1 && DY[k] == 0) pen = bias; }
            float ng = gc + DC[k] * c + pen;
            if (ng >= g[nn]) continue;
            g[nn] = ng; prev[nn] = nd; hpush(ng + (float)hypot(xx - tx, yy - ty), nn);
        }
        int n2 = (1 - L) * N + idx;
        float c1 = cell_cost(L, x, y, net, pfac, 1), c2 = cell_cost(1 - L, x, y, net, pfac, 1);
        if (c1 >= 0 && c2 >= 0) { float ng = gc + viacost * (c1 > c2 ? c1 : c2);
            if (ng < g[n2]) { g[n2] = ng; prev[n2] = nd; hpush(ng + (float)hypot(x - tx, y - ty), n2); } }
    }
    int len = -1;
    if (found >= 0) { len = 0; int c = found; while (c >= 0 && len < maxout) { out[len++] = c; c = prev[c]; } }
    free(g); free(prev); free(goal);
    return len;
}

// add (+1) or remove (-1) footprint usage of a path
void pf_use(int *nodes, int n, int *isvia, double rfoot, double vrfoot, int delta) {
    make_disk(rfoot); make_vdisk(vrfoot);
    // mark each cell at most once per path using a stamp grid
    static int *stamp[2]; static int sN = 0, sv = 0;
    if (sN != N) { free(stamp[0]); free(stamp[1]); stamp[0] = calloc(N, sizeof(int)); stamp[1] = calloc(N, sizeof(int)); sN = N; sv = 0; }
    sv++;
    for (int i = 0; i < n; i++) {
        int L = nodes[i] / N, idx = nodes[i] % N, x = idx % NX, y = idx / NX;
        int nl = isvia[i] ? 2 : 1;
        for (int q = 0; q < nl; q++) {
            int LL = q ? 1 - L : L; int cnt = isvia[i] ? VN : DN; int *ox = isvia[i] ? VOX : DOX, *oy = isvia[i] ? VOY : DOY;
            for (int k = 0; k < cnt; k++) { int xx = x + ox[k], yy = y + oy[k]; if (xx < 0 || yy < 0 || xx >= NX || yy >= NY) continue;
                int j = yy * NX + xx; if (stamp[LL][j] == sv) continue; stamp[LL][j] = sv; USE[LL][j] += delta; }
        }
    }
}

// count overused cells touched by a path (usage >= 2 within its own footprint)
int pf_conflicts(int *nodes, int n, int *isvia, double rfoot, double vrfoot, float hinc) {
    make_disk(rfoot); make_vdisk(vrfoot);
    int c = 0;
    for (int i = 0; i < n; i++) {
        int L = nodes[i] / N, idx = nodes[i] % N, x = idx % NX, y = idx / NX;
        int nl = isvia[i] ? 2 : 1;
        for (int q = 0; q < nl; q++) { int LL = q ? 1 - L : L; int cnt = isvia[i] ? VN : DN; int *ox = isvia[i] ? VOX : DOX, *oy = isvia[i] ? VOY : DOY;
            for (int k = 0; k < cnt; k++) { int xx = x + ox[k], yy = y + oy[k]; if (xx < 0 || yy < 0 || xx >= NX || yy >= NY) continue;
                int j = yy * NX + xx; if (USE[LL][j] >= 2) { c++; HIST[LL][j] += hinc; } } }
    }
    return c;
}
float pf_cost(int L, int x, int y, int net, float pfac, double rfoot) {
    make_disk(rfoot);
    if (CCN != N) { free(CC[0]); free(CC[1]); CC[0] = malloc(N * sizeof(float)); CC[1] = malloc(N * sizeof(float)); CCN = N; }
    memset(CC[0], 0, N * sizeof(float)); memset(CC[1], 0, N * sizeof(float));
    return cell_cost(L, x, y, net, pfac, 0);
}
