#!/bin/bash

# --- Настройки ---
EXECUTABLE="./lab_time"
C_SOURCE="lab_time.c"
LOG_FILE="results.csv"

# Количество запусков для каждого эксперимента (для усреднения)
RUNS=10

# Наборы данных
PROCESSES=(1 2 4 8 16)
DATA_SIZES=(1 10 100 10000) # M - количество чисел

# --- 1. Компиляция ---
echo "Компиляция $C_SOURCE..."
mpicc $C_SOURCE -o $EXECUTABLE
if [ $? -ne 0 ]; then
    echo "Ошибка компиляции! Скрипт остановлен."
    exit 1
fi
echo "Компиляция завершена."

# --- 2. Подготовка лог-файла ---
echo "Processes,DataSize,AvgTime_ms" > $LOG_FILE

# --- 3. Запуск экспериментов ---
echo "Запуск экспериментов... (Это может занять время)"

# Внешний цикл: по количеству процессов (P)
for P in "${PROCESSES[@]}"; do
    
    # Внутренний цикл: по количеству чисел (M)
    for M in "${DATA_SIZES[@]}"; do
        
        echo "  Тестирование: Процессов (P) = $P, Чисел (M) = $M..."
        
        TOTAL_TIME_SEC=0.0
        
        # Цикл K: 10 запусков для усреднения
        for (( k=1; k<=$RUNS; k++ )); do
            
            # Запускаем MPI-программу
            # -n $P : задает P процессов
            # --oversubscribe : разрешает запуск > числа ядер
            # $EXECUTABLE : наша программа
            # $M : передаем M (количество чисел) как аргумент
            
            # $(...) захватывает STDOUT (наш printf)
            TIME_SEC=$(mpirun -n $P --oversubscribe $EXECUTABLE $M 2>/dev/null)
            
            # Проверка, что вывод - это число (на случай ошибки MPI)
            if ! [[ "$TIME_SEC" =~ ^[0-9]*\.?[0-9]+$ ]]; then
                echo "    [Запуск $k/$RUNS] Ошибка mpirun. Пропуск."
                # В реальном анализе это может быть 0 или ошибка
                TIME_SEC=0.0 
            fi
            
            # Суммируем время с помощью 'bc' (калькулятор для float)
            TOTAL_TIME_SEC=$(echo "$TOTAL_TIME_SEC + $TIME_SEC" | bc)
        done

        # Считаем среднее ВРЕМЯ (в секундах)
        AVG_TIME_SEC=$(echo "scale=9; $TOTAL_TIME_SEC / $RUNS" | bc)
        
        # Считаем среднее ВРЕМЯ (в миллисекундах)
        AVG_TIME_MS=$(echo "scale=6; $AVG_TIME_SEC * 1000" | bc)

        echo "    -> Среднее время: ${AVG_TIME_MS} мс"
        
        # Запись в CSV
        echo "$P,$M,${AVG_TIME_MS}" >> $LOG_FILE
        
    done
done

echo "Все эксперименты завершены."
echo "Результаты сохранены в $LOG_FILE"