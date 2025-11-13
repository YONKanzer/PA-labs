#include <mpi.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char** argv) {
    int world_rank, world_size;
    int N; // "Цвет" группы (1 или 2)
    int M; // Количество чисел, которое хранит этот процесс
    int* A_data; // Массив данных
    MPI_Comm group_comm;
    int group_rank, group_size;
    int* recv_buffer;

    // Инициализация MPI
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

    // 1. Инициализация "цвета" N
    // N = 1 для первой половины, N = 2 для второй
    if (world_rank < world_size / 2) {
        N = 1;
    } else {
        N = 2;
    }

    // 2. Инициализация "количества чисел" M
    // M может быть разным для разных групп N,
    // но должно быть ОДИНАКОВЫМ для всех процессов ВНУТРИ одной группы.
    if (N == 1) {
        M = 3; // Пусть процессы группы 1 хранят по 3 числа
    } else { // N == 2
        M = 5; // Пусть процессы группы 2 хранят по 5 чисел
    }
    
    // 3. Выделение и заполнение массива A_data
    A_data = (int*)malloc(M * sizeof(int));
    if (A_data == NULL) {
        fprintf(stderr, "Ошибка выделения памяти для A_data\n");
        MPI_Abort(MPI_COMM_WORLD, 1);
    }
    
    // Заполняем A_data M-значениями, уникальными для этого процесса
    for (int i = 0; i < M; i++) {
        A_data[i] = (world_rank + 1) * 100 + i; 
    }

    // 4. Использование MPI_Comm_split (единственный вызов)
    // Разделяем на группы по "цвету" N.
    // Сортируем по world_rank (key).
    MPI_Comm_split(MPI_COMM_WORLD, N, world_rank, &group_comm);

    // 5. Получение ранга и размера в новой группе
    MPI_Comm_rank(group_comm, &group_rank);
    MPI_Comm_size(group_comm, &group_size);

    // 6. Выделение памяти для буфера приема
    // Каждый процесс в группе будет принимать 'group_size' блоков.
    // Каждый блок имеет размер 'M' (3 или 5).
    // Общий размер буфера: group_size * M
    recv_buffer = (int*)malloc(group_size * M * sizeof(int));
    if (recv_buffer == NULL) {
        fprintf(stderr, "Ошибка выделения памяти для recv_buffer\n");
        MPI_Abort(MPI_COMM_WORLD, 1);
    }

    // 7. Одна коллективная операция пересылки данных
    // MPI_Allgather все еще работает, т.к. 'sendcount' (M)
    // и 'recvcount' (M) одинаковы для всех процессов,