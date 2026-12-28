/* Ray against oriented boxes, for actors.py (compiled there at first use). o: 3 or n*3, d: n*3, box: p[3] R[9] h[3] */
#include <math.h>
void hit(int n, const double *o, int os, const double *d, int nb, const double *B, float *T, int *I, float *N, int any) {
  for (int r = 0; r < n; r++) {
    const double *q = o + (os ? 3 * r : 0), *v = d + 3 * r; double best = 1e9, dd = v[0]*v[0]+v[1]*v[1]+v[2]*v[2]; int bi = -1, bk = 0; double bs = 1;
    for (int b = 0; b < nb; b++) {
      const double *p = B + 15 * b, *R = p + 3, *h = p + 12; double w[3] = {p[0]-q[0], p[1]-q[1], p[2]-q[2]}, wv = w[0]*v[0]+w[1]*v[1]+w[2]*v[2], ww = w[0]*w[0]+w[1]*w[1]+w[2]*w[2], r2 = h[0]*h[0]+h[1]*h[1]+h[2]*h[2];
      if (ww - wv * wv / dd > r2) continue;
      double tn = -1e18, tf = 1e18, sg = 1; int ax = 0, miss = 0;
      for (int k = 0; k < 3; k++) {
        double lo = -(w[0]*R[k]+w[1]*R[3+k]+w[2]*R[6+k]), ld = v[0]*R[k]+v[1]*R[3+k]+v[2]*R[6+k]; if (fabs(ld) < 1e-9) ld = 1e-9;
        double a = (-h[k]-lo)/ld, c = (h[k]-lo)/ld; if (a > c) { double x = a; a = c; c = x; }
        if (a > tn) { tn = a; ax = k; sg = ld > 0 ? -1 : 1; } if (c < tf) tf = c; if (tn > tf) { miss = 1; break; }
      }
      if (miss || tn <= 1e-3 || tn >= best) continue;
      best = tn; bi = b; bk = ax; bs = sg; if (any) break;
    }
    T[r] = (float)best; I[r] = bi; if (N) { if (bi >= 0) { const double *R = B + 15 * bi + 3; for (int k = 0; k < 3; k++) N[3*r+k] = (float)(R[3*k+bk] * bs); } else N[3*r] = N[3*r+1] = N[3*r+2] = 0; }
  }
}
