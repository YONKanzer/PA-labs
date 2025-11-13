import pandas as pd
import matplotlib.pyplot as plt
import os

# --- Настройки ---
CSV_FILE = 'results.csv'
OUTPUT_DIR = 'plots_no_ideal' # Новая папка, чтобы не путать

# --- 1. Подготовка ---
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)
    print(f'Создана директория: {OUTPUT_DIR}')

# --- 2. Загрузка и обработка данных ---
try:
    df = pd.read_csv(CSV_FILE)
except FileNotFoundError:
    print(f"Ошибка: Файл '{CSV_FILE}' не найден.")
    print("Пожалуйста, сначала запустите 'run_experiments.sh' (с p=1).")
    exit(1)

# Проверяем, есть ли данные T1 (p=1)
if 1 not in df['Processes'].values:
    print("Ошибка: В 'results.csv' нет данных для p=1 (T1).")
    print("Пожалуйста, измените 'run_experiments.sh' и запустите его заново.")
    exit(1)

print("Данные загружены. Начинаем расчет ускорения...")

# 2.1. Выделяем T1 (время на 1 процессе)
t1_data = df[df['Processes'] == 1][['DataSize', 'AvgTime_ms']].rename(
    columns={'AvgTime_ms': 'T1_ms'}
)

# 2.2. Объединяем T1 с основной таблицей
df = pd.merge(df, t1_data, on='DataSize', how='left')

# 2.3. Считаем Ускорение (Speedup)
df['Speedup'] = df['T1_ms'] / df['AvgTime_ms']

# Убираем строки с p=1 из датафрейма для ГРАФИКОВ
# (Ускорение S1 = T1/T1 = 1. Оно не очень информативно на графике)
df_plots = df[df['Processes'] > 1].copy()


print("Ускорение рассчитано. Начинаем построение графиков...")

# --- 3. Построение графиков ---

# Получаем уникальные значения для циклов
data_sizes = df_plots['DataSize'].unique()
data_sizes.sort()
processes = df_plots['Processes'].unique()
processes.sort()

# Стиль для графиков
plt.style.use('ggplot')

# == Графики Времени ==
# 4 графика: T_p(n) от p (для каждого n)
# (Здесь мы оставим p=1, т.к. T1 - важная точка отсчета)
full_processes_list = df['Processes'].unique()
full_processes_list.sort()

for n in data_sizes:
    subset = df[df['DataSize'] == n].sort_values(by='Processes')
    
    plt.figure(figsize=(10, 6))
    plt.plot(subset['Processes'], subset['AvgTime_ms'], marker='o', linestyle='-')
    
    plt.title(f'Время выполнения (T_p) для n = {n}')
    plt.xlabel('Число процессов (p)')
    plt.ylabel('Среднее время (мс)')
    plt.xticks(full_processes_list) # Четкие метки 1, 2, 4, 8, 16
    plt.yscale('log') # Логарифмический масштаб почти всегда лучше для времени
    plt.grid(True, which="both", ls="--")
    
    filename = os.path.join(OUTPUT_DIR, f'time_vs_processes_n_{n}.png')
    plt.savefig(filename)
    plt.close()

print(f"Сохранено 4 графика времени в ./{OUTPUT_DIR}/")

# == Графики Ускорения ==
# 4 графика: S_p(n) от p (для каждого n)
# !!! Линия идеального ускорения УБРАНА !!!
for n in data_sizes:
    subset = df_plots[df_plots['DataSize'] == n].sort_values(by='Processes')
    
    plt.figure(figsize=(10, 6))
    
    # График S_p(n)
    plt.plot(subset['Processes'], subset['Speedup'], marker='s', linestyle='-', label=f'S_p(n) (n={n})')
    
    plt.title(f'Ускорение (S_p) для n = {n}')
    plt.xlabel('Число процессов (p)')
    plt.ylabel('Ускорение (Sp = T1/Tp)')
    plt.xticks(processes) # Метки 2, 4, 8, 16
    
    # Устанавливаем нижний предел 0, верхний - авто
    plt.ylim(bottom=0) 
    
    plt.grid(True, which="both", ls="--")
    plt.legend()
    
    filename = os.path.join(OUTPUT_DIR, f'speedup_vs_processes_n_{n}.png')
    plt.savefig(filename)
    plt.close()

print(f"Сохранено 4 графика ускорения в ./{OUTPUT_DIR}/")

# == Сводный график Ускорения ==
# 1 график: Все S_p(n) на одной плоскости
# !!! Линия идеального ускорения УБРАНА !!!
plt.figure(figsize=(12, 8))

markers = ['o', 's', 'v', 'D'] # Разные маркеры
for i, n in enumerate(data_sizes):
    subset = df_plots[df_plots['DataSize'] == n].sort_values(by='Processes')
    plt.plot(subset['Processes'], subset['Speedup'], marker=markers[i % len(markers)], linestyle='-', label=f'n = {n}')

plt.title('Сводный график ускорения (S_p) в зависимости от n и p')
plt.xlabel('Число процессов (p)')
plt.ylabel('Ускорение (Sp = T1/Tp)')
plt.xticks(processes) # Метки 2, 4, 8, 16

# Устанавливаем нижний предел 0, верхний - авто
plt.ylim(bottom=0)

plt.grid(True, which="both", ls="--")
plt.legend(title='Размер задачи (n)')

filename = os.path.join(OUTPUT_DIR, 'speedup_COMBINED.png')
plt.savefig(filename)
plt.close()

print(f"Сохранен сводный график ускорения в ./{OUTPUT_DIR}/")
print(f"\nРабота завершена. Все 9 графиков сохранены в папке '{OUTPUT_DIR}'.")