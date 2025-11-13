#include <mpi.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char** argv) {
    int world_rank, world_size;
    int N, A;
    MPI_Comm group_comm;
    int group_rank, group_size;
    int* recv_buffer;
    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &world_rank);
    MPI_Comm_size(MPI_COMM_WORLD, &world_size);
    if (world_size < 2) {
        if (world_rank == 0) {
            fprintf(stderr, "Ошибка: для этого примера требуется как минимум 2 процесса.\n");
        }
        MPI_Finalize();
        return 1;
    }
    if (world_rank < world_size / 2) {
        N = 1;
    } else {
        N = 2;
    }
    A = (world_rank + 1) * 10; 
    MPI_Comm_split(MPI_COMM_WORLD, N, world_rank, &group_comm);
    MPI_Comm_rank(group_comm, &group_rank);
    MPI_Comm_size(group_comm, &group_size);
    recv_buffer = (int*)malloc(group_size * sizeof(int));
    if (recv_buffer == NULL) {
        fprintf(stderr, "Ошибка выделения памяти\n");
        MPI_Abort(MPI_COMM_WORLD, 1);
    }
    MPI_Allgather(
        &A,             // Данные, которые отправляет этот процесс
        1,              // Количество отправляемых элементов
        MPI_INT,        // Тип отправляемых данных
        recv_buffer,    // Буфер для приема данных
        1,              // Количество элементов, принимаемых от *каждого* процесса
        MPI_INT,        // Тип принимаемых данных
        group_comm      // Коммуникатор группы (N=1 или N=2)
    );
    for (int i = 0; i < world_size; i++) {
        MPI_Barrier(MPI_COMM_WORLD); 
        if (world_rank == i) {
            printf("--- Глобальный ранг: %d (N=%d) ---\n", world_rank, N);
            printf("  Своё А = %d. Полученные числа A : [ ", A);
            
            for (int j = 0; j < group_size; j++) {
                printf("%d", recv_buffer[j]);
                if (j < group_size - 1) {
                    printf(", ");
                }
            }
            printf(" ]\n");
            fflush(stdout); /
        }
    }

    free(recv_buffer);
    MPI_Comm_free(&group_comm);
    MPI_Finalize();

    return 0;
}