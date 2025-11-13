import pandas as pd
import matplotlib.pyplot as plt
import sys
import os

# --- Настройки ---
INPUT_FILE = 'results.csv'
OUTPUT_CSV = 'analysis_results.csv'
OUTPUT_DIR = 'graphs_focused' # Новая папка для "сфокусированных" графиков

def main():
    # 0. Создаем папку для графиков, если ее нет
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"Создана папка '{OUTPUT_DIR}' для сохранения графиков.")

    # 1. Загружаем данные
    try:
        df = pd.read_csv(INPUT_FILE)
        df.columns = ['K', 'N', 'Time']
        print(f"Загружен файл '{INPUT_FILE}', {len(df)} строк.")
    except FileNotFoundError:
        print(f"Ошибка: Файл '{INPUT_FILE}' не найден.", file=sys.stderr)
        return
    except Exception as e:
        print(f"Ошибка при чтении CSV: {e}", file=sys.stderr)
        return

    df = df.sort_values(by=['N', 'K'])

    # 2. Рассчитываем ускорение (Speedup)
    baseline_T1 = df[df['K'] == 1][['N', 'Time']].copy()
    speedup_col_name = ''
    
    if baseline_T1.empty:
        print("[ВНИМАНИЕ] Данные для K=1 не найдены.")
        k_min = df['K'].min()
        print(f"Расчет *относительного* ускорения S_p(n) = T_{k_min}(n) / T_p(n)\n")
        
        baseline_T_min = df[df['K'] == k_min][['N', 'Time']].copy()
        baseline_T_min.rename(columns={'Time': f'T{k_min}_Time'}, inplace=True)
        
        df_result = pd.merge(df, baseline_T_min, on='N', how='left')
        speedup_col_name = f'Relative_Speedup(T{k_min}/Tp)'
        df_result[speedup_col_name] = df_result[f'T{k_min}_Time'] / df_result['Time']

    else:
        print("Обнаружены данные для K=1. Расчет *абсолютного* ускорения S_p(n) = T_1(n) / T_p(n).\n")
        baseline_T1.rename(columns={'Time': 'T1_Time'}, inplace=True)
        
        df_result = pd.merge(df, baseline_T1, on='N', how='left')
        speedup_col_name = 'Speedup(T1/Tp)'
        df_result[speedup_col_name] = df_result['T1_Time'] / df_result['Time']

    # 3. Сохраняем полные результаты в новый CSV
    try:
        df_result.to_csv(OUTPUT_CSV, index=False, float_format='%.9f')
        print(f"Полные результаты анализа сохранены в '{OUTPUT_CSV}'")
    except Exception as e:
        print(f"Не удалось сохранить CSV: {e}", file=sys.stderr)

    # 4. Генерируем 8 ОТДЕЛЬНЫХ графиков
    
    unique_n_values = df_result['N'].unique()
    num_n_values = len(unique_n_values)
    
    print(f"Генерация {num_n_values * 2} отдельных графиков в папку '{OUTPUT_DIR}'...")

    # --- Рис. 1-4: Графики Времени (Time vs K) ---
    # (Эта часть не изменилась)
    for i, n_val in enumerate(unique_n_values):
        data_n = df_result[df_result['N'] == n_val].copy()
        
        plt.figure(figsize=(10, 6)) 
        ax = plt.gca()
        
        ax.plot(data_n['K'], data_n['Time'], marker='o', linestyle='-')
        ax.set_title(f'Рис. {i+1}: Время(K) для N = {n_val}')
        ax.set_xlabel('Число процессов (K)')
        ax.set_ylabel('Время (сек)')
        ax.set_xticks(data_n['K'])
        ax.grid(True, linestyle=':')
        
        filename = os.path.join(OUTPUT_DIR, f'fig_{i+1}_time_N_{n_val}.png')
        plt.savefig(filename)
        plt.close()

    # --- Рис. 5-8: Графики Ускорения (Speedup vs K) ---
    # *** (ИЗМЕНЕНИЕ ЗДЕСЬ) ***
    for i, n_val in enumerate(unique_n_values):
        data_n = df_result[df_result['N'] == n_val].copy()
        data_speedup = data_n[data_n['K'] >= 1]
        
        plt.figure(figsize=(10, 6))
        ax = plt.gca()
        
        ax.plot(data_speedup['K'], data_speedup[speedup_col_name], marker='s', linestyle='--', color='r')
        
        # --- Линия идеального ускорения УДАЛЕНА ---
        # if not baseline_T1.empty:
        #     ax.plot(data_speedup['K'], data_speedup['K'], linestyle=':', color='gray', label='Идеальное (S=K)')
        #     ax.legend()

        ax.set_title(f'Рис. {i+num_n_values+1}: Ускорение(K) для N = {n_val}')
        ax.set_xlabel('Число процессов (K)')
        ax.set_ylabel(speedup_col_name)
        ax.set_xticks(data_n['K'])
        ax.grid(True, linestyle=':')
        
        # Новое имя файла
        filename = os.path.join(OUTPUT_DIR, f'fig_{i+num_n_values+1}_speedup_focused_N_{n_val}.png')
        plt.savefig(filename)
        plt.close()

    print(f"--- Генерация графиков завершена. Файлы в папке '{OUTPUT_DIR}' ---")

if __name__ == "__main__":
    main()