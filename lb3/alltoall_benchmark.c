#include <mpi.h>
#include <stdio.h>
#include <stdlib.h> // для atoi() и malloc()

// Количество запусков для усреднения
#define NUM_RUNS 10

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);

    int world_rank;
    MPI_Comm_rank(MPI_COMM_WORLD, &world_rank);
    
    int K; // K = world_size (количество процессов)
    MPI_Comm_size(MPI_COMM_WORLD, &K);

    // --- 1. Получение N из аргументов командной строки ---
    if (argc < 2) {
        if (world_rank == 0) {
            fprintf(stderr, "Ошибка: Не указан N (размер блока).\n");
            fprintf(stderr, "Использование: mpirun -n K %s N\n", argv[0]);
        }
        MPI_Abort(MPI_COMM_WORLD, 1);
    }
    
    // N = количество элементов, отправляемых/получаемых от КАЖДОГО процесса
    int N = atoi(argv[1]);

    // --- 2. Выделение памяти ---
    // Размер буфера отправки: K процессов * N элементов для каждого
    long long send_size = (long long)N * K;
    // Размер буфера приема: K процессов * N элементов от каждого
    long long recv_size = (long long)N * K;

    // Используем double для большей нагрузки на сеть (8 байт)
    double* send_buf = (double*)malloc(sizeof(double) * send_size);
    double* recv_buf = (double*)malloc(sizeof(double) * recv_size);

    if (send_buf == NULL || recv_buf == NULL) {
        fprintf(stderr, "Ошибка выделения памяти на процессе %d\n", world_rank);
        MPI_Abort(MPI_COMM_WORLD, 2);
    }

    // Инициализация данных (просто чтобы они были)
    for (long long i = 0; i < send_size; i++) {
        send_buf[i] = (double)world_rank + i;
    }

    // --- 3. Измерение времени ---
    double total_time = 0.0;
    
    for (int run = 0; run < NUM_RUNS; run++) {
        // Синхронизация ВСЕХ процессов перед началом замера
        MPI_Barrier(MPI_COMM_WORLD);
        
        double start_time = MPI_Wtime();

        // ** Ключевая операция **
        // Отправляем N элементов каждому из K процессов
        // Получаем N элементов от каждого из K процессов
        MPI_Alltoall(send_buf, N, MPI_DOUBLE, 
                     recv_buf, N, MPI_DOUBLE, 
                     MPI_COMM_WORLD);

        // Синхронизация ВСЕХ процессов после завершения
        // (Мы измеряем время, пока *последний* процесс не закончит)
        MPI_Barrier(MPI_COMM_WORLD);
        
        double end_time = MPI_Wtime();
        
        total_time += (end_time - start_time);
    }

    // --- 4. Расчет и вывод среднего ---
    double avg_time = total_time / NUM_RUNS;

    // Только главный процесс (rank 0) печатает результат
    // Мы используем формат CSV (K,N,AvgTime) для удобного анализа
    if (world_rank == 0) {
        // Формат: K,N,СреднееВремя (в секундах)
        printf("%d,%d,%.9f\n", K, N, avg_time);
    }

    // Очистка
    free(send_buf);
    free(recv_buf);
    MPI_Finalize();

    return 0;
}