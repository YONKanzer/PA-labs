#include <mpi.h>
#include <stdio.h>
#include <stdlib.h> // для atoi()
#include <string.h> // для strcmp()

int main(int argc, char** argv) {
    int world_rank, world_size;
    double start_time, end_time, local_elapsed, global_max_time;

    MPI_Init(&argc, &argv);
    MPI_Comm_rank(MPI_COMM_WORLD, &world_rank);
    MPI_Comm_size(MPI_COMM_WORLD, &world_size);

    // 1. Проверка аргументов (должна быть у всех)
    if (argc != 2) {
        if (world_rank == 0) {
            fprintf(stderr, "Ошибка: Неверное число аргументов!\n");
            fprintf(stderr, "Использование: mpirun -n <P> %s <M>\n", argv[0]);
            fprintf(stderr, "Где <M> - количество чисел у процесса.\n");
        }
        MPI_Finalize();
        return 1;
    }

    int M = atoi(argv[1]);
    if (M <= 0) {
        if (world_rank == 0) {
            fprintf(stderr, "Ошибка: M (количество чисел) должно быть > 0.\n");
        }
        MPI_Finalize();
        return 1;
    }
    
    // =================================================================
    // СПЕЦИАЛЬНАЯ ЛОГИКА ДЛЯ T1 (Последовательное выполнение)
    // =================================================================
    if (world_size == 1) {
        
        start_time = MPI_Wtime();

        // Выполняем "полезную работу" - выделение и заполнение массива
        int* A_data = (int*)malloc(M * sizeof(int));
        if (A_data == NULL) { 
             fprintf(stderr, "Ошибка Malloc для M=%d\n", M);
             MPI_Abort(MPI_COMM_WORLD, 1);
        }
        
        for (int i = 0; i < M; i++) {
            A_data[i] = i; // Инициализация данных
        }

        end_time = MPI_Wtime();
        local_elapsed = end_time - start_time;

        // Выводим время (только этот процесс и существует)
        printf("%f\n", local_elapsed);
        
        free(A_data);
    }
    // =================================================================
    // ОСНОВНАЯ ПАРАЛЛЕЛЬНАЯ ЛОГИКА (для P > 1)
    // =================================================================
    else {
        
        int N; // "Цвет" группы (1 или 2)
        int* A_data; 
        MPI_Comm group_comm;
        int group_rank, group_size;
        int* recv_buffer = NULL;

        // 2. Инициализация "цвета" N
        if (world_rank < world_size / 2) {
            N = 1;
        } else {
            N = 2;
        }
        
        // 3. Выделение и заполнение массива A_data
        A_data = (int*)malloc(M * sizeof(int));
        if (A_data == NULL) { MPI_Abort(MPI_COMM_WORLD, 1); }
        
        for (int i = 0; i < M; i++) {
            A_data[i] = world_rank; 
        }

        // 4. Получение group_size ДО выделения recv_buffer
        MPI_Comm_split(MPI_COMM_WORLD, N, world_rank, &group_comm);
        MPI_Comm_size(group_comm, &group_size);

        // 5. Выделение памяти для буфера приема
        recv_buffer = (int*)malloc(group_size * M * sizeof(int));
        if (recv_buffer == NULL) { MPI_Abort(MPI_COMM_WORLD, 1); }


        // --- НАЧАЛО ЗАМЕРА ВРЕМЕНИ (Только Allgather) ---
        MPI_Barrier(MPI_COMM_WORLD); 
        start_time = MPI_Wtime();
        
        // 7. Одна коллективная операция пересылки данных
        MPI_Allgather(
            A_data, M, MPI_INT,        
            recv_buffer, M, MPI_INT,        
            group_comm      
        );

        // --- КОНЕЦ ЗАМЕРА ВРЕМЕНИ ---
        end_time = MPI_Wtime();
        local_elapsed = end_time - start_time;

        // 8. Поиск максимального времени
        MPI_Reduce(
            &local_elapsed, &global_max_time, 1,                
            MPI_DOUBLE, MPI_MAX, 0, MPI_COMM_WORLD    
        );

        // 9. Вывод результата (ТОЛЬКО ранг 0)
        if (world_rank == 0) {
            printf("%f\n", global_max_time); 
        }

        // 10. Очистка
        free(A_data);
        free(recv_buffer);
        MPI_Comm_free(&group_comm);
    } // Конец else (world_size > 1)

    MPI_Finalize();
    return 0;
}