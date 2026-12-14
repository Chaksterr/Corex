/* Each MPI process says who it is and where it runs. */
#include <mpi.h>
#include <stdio.h>

int main(int argc, char **argv) {
    int rank, size, len;
    char host[MPI_MAX_PROCESSOR_NAME];

    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);   /* my number: 0, 1, 2... */
    MPI_Comm_size(MPI_COMM_WORLD, &size);   /* how many processes in total */
    MPI_Get_processor_name(host, &len);     /* which machine I am on */

    printf("Hello from rank %d of %d on %s\n", rank, size, host);

    MPI_Finalize();
    return 0;
}
