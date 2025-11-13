#include <mpi.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char** argv) {
    MPI_Init(NULL, NULL);
    double start_time, end_time;
    int world_size;
    MPI_Comm_size(MPI_COMM_WORLD, &world_size);
    int world_rank;
    MPI_Comm_rank(MPI_COMM_WORLD, &world_rank);
    if (world_rank == 0) {
        start_time = MPI_Wtime();
        printf("Процесс 0: Мой ранг %d. Ожидаю сообщения...\n", world_rank);
        if (world_size > 1) {
            printf("Процесс 0: Получено сообщение с рангом ");

            int received_rank;
            for (int i = 1; i < world_size; i++) {
                MPI_Recv(&received_rank, 1, MPI_INT, MPI_ANY_SOURCE, 0, MPI_COMM_WORLD, MPI_STATUS_IGNORE);
                
                printf("%d", received_rank);

                if (i < world_size - 1) {
                    printf(", ");
                }
            }
            printf("\n");
        }
        end_time = MPI_Wtime();

        printf("---------------------------------------------------\n");
        
        if (world_size > 1) {
            printf("Процесс 0: Все сообщения получены.\n");
        } else {
            printf("Процесс 0: Других процессов для получения сообщений нет.\n");
        }
        printf("Время выполнения (неупорядоченный прием): %f секунд\n", end_time - start_time);
    } else {
        MPI_Send(&world_rank, 1, MPI_INT, 0, 0, MPI_COMM_WORLD);
    }
    
    MPI_Finalize();

    return 0;
}