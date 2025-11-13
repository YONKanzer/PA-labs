#include <stdio.h>
#include <stdlib.h>
#include <mpi.h>

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    int world_rank;
    MPI_Comm_rank(MPI_COMM_WORLD, &world_rank);
    int world_size;
    MPI_Comm_size(MPI_COMM_WORLD, &world_size);
    int* send_buf = (int*)malloc(sizeof(int) * world_size);
    int* recv_buf = (int*)malloc(sizeof(int) * world_size);
    for (int i = 0; i < world_size; i++) {
        send_buf[i] = world_rank * 10 + i;
    }
    printf("Процесс %d отправляет: [", world_rank);
    for (int i = 0; i < world_size; i++) {
        printf("%d%s", send_buf[i], (i == world_size - 1) ? "" : ", ");
    }
    printf("]\n");
    MPI_Alltoall(send_buf, 1, MPI_INT, 
                 recv_buf, 1, MPI_INT, 
                 MPI_COMM_WORLD);
    MPI_Barrier(MPI_COMM_WORLD); 
    printf("Процесс %d получил:   [", world_rank);
    for (int i = 0; i < world_size; i++) {
        printf("%d%s", recv_buf[i], (i == world_size - 1) ? "" : ", ");
    }
    printf("]\n");
    free(send_buf);
    free(recv_buf);
    MPI_Finalize();
    return 0;
}