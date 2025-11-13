from graphviz import Digraph

def draw_mpi_petri_net(world_size=6):
    dot = Digraph(format='png')
    dot.attr(rankdir='LR', size='12,8')

    # Барьер (общие узлы)
    dot.node('barrier_collect', 'Barrier\n(collect tokens)', shape='circle')
    dot.node('barrier_release', 'Barrier release', shape='box')

    # --- Группа 1 (N=1) ---
    with dot.subgraph(name='cluster_group1') as g1:
        g1.attr(label='Group N=1 (world_rank < world_size/2)', color='lightblue')
        for i in range(world_size // 2):
            p0 = f'p_start_{i}'
            t1 = f't_init_{i}'
            p1 = f'p_after_init_{i}'
            t2 = f't_split_{i}'
            p2 = f'p_in_group_{i}'
            t3 = f't_allgather_{i}'
            p3 = f'p_received_{i}'
            t4 = f't_print_{i}'
            p4 = f'p_finished_{i}'

            # Places (кружки)
            g1.node(p0, 'start', shape='circle')
            g1.node(p1, 'N,A set', shape='circle')
            g1.node(p2, 'in group', shape='circle')
            g1.node(p3, 'recv_buffer filled', shape='circle')
            g1.node(p4, 'finished', shape='circle')

            # Transitions (прямоугольники)
            g1.node(t1, 'init N,A', shape='box')
            g1.node(t2, 'MPI_Comm_split', shape='box')
            g1.node(t3, 'MPI_Allgather', shape='box')
            g1.node(t4, 'print (ordered)', shape='box')

            # Edges
            g1.edge(p0, t1)
            g1.edge(t1, p1)
            g1.edge(p1, t2)
            g1.edge(t2, p2)
            g1.edge(p2, t3)
            g1.edge(t3, p3)
            g1.edge(p3, t4)
            g1.edge(t4, p4)

            # Барьер — пунктиром
            g1.edge(t4, 'barrier_collect', style='dashed')

    # --- Группа 2 (N=2) ---
    with dot.subgraph(name='cluster_group2') as g2:
        g2.attr(label='Group N=2 (world_rank >= world_size/2)', color='lightgreen')
        for i in range(world_size // 2, world_size):
            p0 = f'p_start_{i}'
            t1 = f't_init_{i}'
            p1 = f'p_after_init_{i}'
            t2 = f't_split_{i}'
            p2 = f'p_in_group_{i}'
            t3 = f't_allgather_{i}'
            p3 = f'p_received_{i}'
            t4 = f't_print_{i}'
            p4 = f'p_finished_{i}'

            g2.node(p0, 'start', shape='circle')
            g2.node(p1, 'N,A set', shape='circle')
            g2.node(p2, 'in group', shape='circle')
            g2.node(p3, 'recv_buffer filled', shape='circle')
            g2.node(p4, 'finished', shape='circle')

            g2.node(t1, 'init N,A', shape='box')
            g2.node(t2, 'MPI_Comm_split', shape='box')
            g2.node(t3, 'MPI_Allgather', shape='box')
            g2.node(t4, 'print (ordered)', shape='box')

            g2.edge(p0, t1)
            g2.edge(t1, p1)
            g2.edge(p1, t2)
            g2.edge(t2, p2)
            g2.edge(p2, t3)
            g2.edge(t3, p3)
            g2.edge(p3, t4)
            g2.edge(t4, p4)

            g2.edge(t4, 'barrier_collect', style='dashed')

    # Барьерная логика
    dot.edge('barrier_collect', 'barrier_release', label='all tokens collected?', color='black')
    for i in range(world_size):
        after_barrier = f'p_after_barrier_{i}'
        dot.node(after_barrier, 'after barrier', shape='circle')
        dot.edge('barrier_release', after_barrier, style='dotted')

    dot.attr(dpi='600')  # или 600 для очень высокого качества
    output_path = dot.render(filename='mpi_petri_net', cleanup=True)
    print(f"Сеть Петри сохранена в файл: {output_path}")

# --- Запуск ---
if __name__ == "__main__":
    draw_mpi_petri_net(world_size=6)
