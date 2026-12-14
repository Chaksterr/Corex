/* Compute pi by splitting the work between MPI processes.
 * pi = integral from 0 to 1 of 4 / (1 + x^2)
 * Each process sums its own slices, then rank 0 adds all the parts. */
#include <mpi.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    int rank, size, len;
    char host[MPI_MAX_PROCESSOR_NAME];
    long n = (argc > 1) ? atol(argv[1]) : 1000000000L;   /* number of slices */

    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);
    MPI_Get_processor_name(host, &len);

    double start = MPI_Wtime();

    /* 1. Each process computes its share: slices rank, rank+size, rank+2*size... */
    double h = 1.0 / n, part = 0.0;
    for (long i = rank; i < n; i += size) {
        double x = h * (i + 0.5);
        part += 4.0 / (1.0 + x * x);
    }
    part *= h;
    printf("rank %d on %s: my part = %.12f\n", rank, host, part);

    /* 2. Send every part to rank 0, which adds them up */
    double pi = 0.0;
    MPI_Reduce(&part, &pi, 1, MPI_DOUBLE, MPI_SUM, 0, MPI_COMM_WORLD);

    double elapsed = MPI_Wtime() - start;
    if (rank == 0) {
        printf("\npi = %.12f  (error %.2e)\n", pi, pi - 3.141592653589793);
        printf("%d processes, %ld slices, time = %.2f s\n", size, n, elapsed);
    }

    MPI_Finalize();
    return 0;
}
