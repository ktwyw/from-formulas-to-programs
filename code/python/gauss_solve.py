"""Solve A x = b by Gaussian elimination with partial pivoting (lists of lists)."""


def gauss_solve(A, b):
    """Return x solving A x = b using partial pivoting (does not modify A or b)."""
    n = len(b)
    M = [row[:] + [bi] for row, bi in zip(A, b)]      # augmented matrix (a copy)
    for k in range(n):
        p = max(range(k, n), key=lambda i: abs(M[i][k]))   # pivot row
        if M[p][k] == 0:
            raise ValueError("Matrix is singular")
        M[k], M[p] = M[p], M[k]
        for i in range(k + 1, n):
            factor = M[i][k] / M[k][k]
            for j in range(k, n + 1):
                M[i][j] -= factor * M[k][j]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):                    # back substitution
        s = sum(M[i][j] * x[j] for j in range(i + 1, n))
        x[i] = (M[i][n] - s) / M[i][i]
    return x


if __name__ == "__main__":
    print(gauss_solve([[4, -2, 1], [-2, 4, -2], [1, -2, 4]], [11, -16, 17]))
