/* Three small numerical tasks: Newton's method, trapezoidal rule, statistics. */
#include <ctype.h>
#include <errno.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>

typedef double (*func)(double);           /* pointer to a function double -> double */

static double cubic(double x)  { return x * x * x - 2.0 * x - 5.0; }
static double dcubic(double x) { return 3.0 * x * x - 2.0; }

static int newton(func f, func df, double *x)
{
    for (int k = 1; k <= 50; k++) {
        double step = f(*x) / df(*x);
        *x -= step;
        if (fabs(step) < 1e-12) return k;
    }
    return -1;                             /* no convergence */
}

static double trapezoid(func f, double a, double b, int n)
{
    double h = (b - a) / n;
    double s = 0.5 * (f(a) + f(b));
    for (int i = 1; i < n; i++)
        s += f(a + i * h);
    return s * h;
}

int main(void)
{
    double x = 2.0;
    int iters = newton(cubic, dcubic, &x);
    if (iters < 0) { fprintf(stderr, "no convergence\n"); return 1; }
    printf("Newton:     root = %.15f (%d iterations)\n", x, iters);
    printf("Trapezoid:  integral = %.15f (n = 100)\n", trapezoid(sin, 0.0, acos(-1.0), 100));

    FILE *f = fopen("yield.txt", "r");
    if (!f) { perror("yield.txt"); return 1; }

    /* Welford's streaming algorithm: handles arbitrarily many rows without a fixed array cap. */
    size_t n = 0, line_no = 0;
    double mean = 0.0, m2 = 0.0;
    char line[256];
    while (fgets(line, sizeof line, f) != NULL) {
        line_no++;
        char *p = line;
        while (isspace((unsigned char)*p)) p++;
        if (*p == '\0') continue;

        errno = 0;
        char *end = NULL;
        double v = strtod(p, &end);
        while (end != NULL && isspace((unsigned char)*end)) end++;
        if (errno != 0 || end == p || *end != '\0' || !isfinite(v)) {
            fprintf(stderr, "yield.txt:%zu: invalid number\n", line_no);
            fclose(f);
            return 1;
        }
        n++;
        double delta = v - mean;
        mean += delta / (double)n;
        m2 += delta * (v - mean);
    }
    fclose(f);
    if (n < 2) {
        fprintf(stderr, "yield.txt: need at least 2 observations (got %zu)\n", n);
        return 1;
    }
    printf("Statistics: n = %zu, mean = %.3f, std = %.3f\n", n, mean, sqrt(m2 / (double)(n - 1)));
    return 0;
}
