#include <mpi.h>
#include <omp.h>
#include <stdio.h>
int main (int nargs, char** args)
{
    int rank, nprocs, thread_id, nthreads;
    MPI_Init(&nargs, &args);
    MPI_Comm_size(MPI_COMM_WORLD, &nprocs);
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    #pragma omp parallel private(thread_id, nthreads)
    {
        thread_id = omp_get_thread_num();
        nthreads = omp_get_num_threads();
        printf("I am thread nr%d (out of %d) on MPI process nr. %d (out of %d)\n", thread_id, nthreads,rank,nprocs);
    }
    MPI_Finalize();
    return 0;
}
