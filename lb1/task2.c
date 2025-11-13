#include <mpi.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char** argv) {
    MPI_Init(NULL, NULL);
    int world_size;
    MPI_Comm_size(MPI_COMM_WORLD, &world_size);
    int world_rank
    MPI_Comm_rank(MPI_COMM_WORLD, &world_rank);

    if (world_rank == 0) {
        printf("Процесс 0: Мой ранг %d. Я главный процесс.\n", world_rank);
        printf("Процесс 0: Ожидаю сообщения в строгом порядке от %d процессов...\n", world_size - 1);

        int received_rank;
        for (int source_rank = 1; source_rank < world_size; source_rank++) {
            MPI_Recv(&received_rank, 1, MPI_INT, source_rank, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
            printf("Процесс 0: Получено сообщение с рангом %d.\n", received_rank);
        }
        printf("Процесс 0: Все сообщения получены в нужном порядке.\n");

    } else {
        MPI_Send(&world_rank, 1, MPI_INT, 0, 0, MPI_COMM_WORLD);
    }
    MPI_Finalize();
    
    return 0;
}