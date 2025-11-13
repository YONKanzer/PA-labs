#!/bin/bash

# Названия файлов
PROGRAM_NAME="alltoall_benchmark"
SOURCE_FILE="${PROGRAM_NAME}.c"
RESULTS_FILE="results.csv"

# 1. Компиляция программы
echo "--- Компиляция ${SOURCE_FILE}... ---"
mpicc ${SOURCE_FILE} -o ${PROGRAM_NAME}
if [ $? -ne 0 ]; then
    echo "Ошибка компиляции. Выход."
    exit 1
fi
echo "Компиляция завершена."

# 2. Подготовка файла результатов (создаем заголовок)
echo "K,N,AvgTime_s" > ${RESULTS_FILE}

# 3. Определение наборов данных
K_values="1 2 4 8 16"
N_values="1 10 100 10000"

echo "--- Запуск тестов... ---"

# 4. Вложенные циклы для K и N
for K in $K_values; do
    for N in $N_values; do
        
        echo "Тестирование: K=${K} (процессов), N=${N} (элементов)..."
        
        # Запускаем mpirun
        # -n ${K} задает K (количество процессов)
        # --oversubscribe нужен, если K > числа ядер (например, K=16)
        # ${N} передается как аргумент в нашу C-программу
        # '>> ${RESULTS_FILE}' добавляет вывод (printf) от rank 0 в наш CSV-файл
        
        mpirun -n ${K} --oversubscribe ./${PROGRAM_NAME} ${N} >> ${RESULTS_FILE}
        
    done
done

echo "--- Тестирование завершено. ---"
echo "Результаты сохранены в ${RESULTS_FILE}:"

# 5. Вывод результатов
cat ${RESULTS_FILE}
