import graphviz

# --- Настройка ---
K = 3  # Количество процессов
# -----------------

# Создаем новый направленный граф
dot = graphviz.Digraph(comment='Сеть Петри для MPI_Alltoall')
dot.attr(rankdir='TB')  # Ранжирование сверху вниз

# Задаем стили по умолчанию
dot.attr('node', shape='circle', style='filled', fillcolor='lightblue') # Места (Places) - круги
dot.attr('edge', fontsize='10')

# --- Центральный переход (Синхронизация) ---
dot.node('T_Alltoall_Sync', 
         label='T_Alltoall_Sync', 
         shape='box',  # Переходы (Transitions) - квадраты
         style='filled', 
         fillcolor='lightcoral', 
         fontsize='12')

# --- Создаем K параллельных процессов ---
for i in range(K):
    # 'cluster' создает рамку вокруг группы узлов
    with dot.subgraph(name=f'cluster_{i}') as c:
        c.attr(label=f'Процесс {i}', fontsize='14', style='rounded')
        
        # Определяем узлы (Места и Переходы) для этого процесса
        p_start = f'P_{i}_Старт'
        t_prep = f'T_{i}_Подготовка'
        p_ready = f'P_{i}_Готов'
        t_call = f'T_{i}_Вызов'
        p_wait = f'P_{i}_Ожидание'
        p_result = f'P_{i}_Результат'
        t_print = f'T_{i}_Печать'
        p_end = f'P_{i}_Конец'

        # Задаем стили для переходов этого процесса
        c.node(t_prep, label='Подготовка\nsend_buf', shape='box', fillcolor='white')
        c.node(t_call, label='Вызов\nMPI_Alltoall', shape='box', fillcolor='white')
        c.node(t_print, label='Печать\nrecv_buf', shape='box', fillcolor='white')

        # Задаем начальную фишку (для наглядности)
        c.node(p_start, label=f'Старт\n(фишка)', style='filled', fillcolor='gray')

        # Рисуем поток (ребра) внутри процесса
        c.edge(p_start, t_prep)
        c.edge(t_prep, p_ready, label='send_buf\nготов')
        c.edge(p_ready, t_call)
        c.edge(t_call, p_wait, label='ждет\nсинхронизации')
        
        # --- Связь с центральным переходом ---
        dot.edge(p_wait, 'T_Alltoall_Sync', style='dashed')
        dot.edge('T_Alltoall_Sync', p_result, label=f'recv_buf\nот K проц.', style='dashed')
        
        # Продолжение потока
        c.edge(p_result, t_print)
        c.edge(t_print, p_end, label='Завершено')

# --- Рендеринг ---
# 1. Сохранит исходный код .gv
# 2. Создаст 'mpi_alltoall_net.pdf' (или .png)
# 3. Откроет результат в программе просмотра по умолчанию
try:
    dot.render('mpi_alltoall_net', view=True, format='pdf', cleanup=True)
    print("Граф успешно создан и сохранен как 'mpi_alltoall_net.pdf'")
except Exception as e:
    print(f"Ошибка при рендеринге Graphviz: {e}")
    print("Убедитесь, что Graphviz установлен и добавлен в PATH.")