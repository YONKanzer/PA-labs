import matplotlib.pyplot as plt
import networkx as nx
import matplotlib.animation as animation

# --- Построение графа сети Петри ---
def build_mpi_petri_net(world_size=6):
    G = nx.DiGraph()

    for i in range(world_size):
        # места
        G.add_node(f'start_{i}', type='place')
        G.add_node(f'after_init_{i}', type='place')
        G.add_node(f'in_group_{i}', type='place')
        G.add_node(f'received_{i}', type='place')
        G.add_node(f'printed_{i}', type='place')
        G.add_node(f'finished_{i}', type='place')

        # переходы
        G.add_node(f'init_{i}', type='transition')
        G.add_node(f'split_{i}', type='transition')
        G.add_node(f'allgather_{i}', type='transition')
        G.add_node(f'print_{i}', type='transition')

        # рёбра (последовательность шагов)
        G.add_edges_from([
            (f'start_{i}', f'init_{i}'),
            (f'init_{i}', f'after_init_{i}'),
            (f'after_init_{i}', f'split_{i}'),
            (f'split_{i}', f'in_group_{i}'),
            (f'in_group_{i}', f'allgather_{i}'),
            (f'allgather_{i}', f'received_{i}'),
            (f'received_{i}', f'print_{i}'),
            (f'print_{i}', f'printed_{i}'),
            (f'printed_{i}', f'finished_{i}')
        ])

    # Барьер (общие узлы)
    G.add_node('barrier', type='transition')
    for i in range(world_size):
        G.add_edge(f'print_{i}', 'barrier')
        G.add_edge('barrier', f'finished_{i}')

    return G

# --- Анимация ---
def animate_petri(G, world_size=6, interval=1000):
    pos = nx.spring_layout(G, seed=42)

    # начальные токены — по одному в каждом start_i
    tokens = {f'start_{i}': 1 for i in range(world_size)}

    # порядок шагов (для имитации последовательного выполнения)
    steps = [
        'init', 'split', 'allgather', 'print', 'barrier'
    ]

    fig, ax = plt.subplots(figsize=(10, 6))
    plt.title("Анимация сети Петри для MPI программы", fontsize=14)

    def draw_graph(tokens, step):
        ax.clear()
        colors = []
        for n, data in G.nodes(data=True):
            if data["type"] == "place":
                if tokens.get(n, 0) > 0:
                    colors.append("orange")
                else:
                    colors.append("lightgray")
            else:
                colors.append("skyblue")
        nx.draw(
            G, pos, ax=ax,
            with_labels=True,
            node_color=colors,
            node_size=800,
            font_size=8,
            arrowsize=15
        )
        ax.set_title(f"Шаг: {step}", fontsize=14)
        ax.axis("off")

    # симуляция переходов
    frames = []
    for step in steps:
        new_tokens = {k: v for k, v in tokens.items()}
        for i in range(world_size):
            # перемещаем маркер вдоль текущего шага
            prev = f'{step}_{i}' if step != 'init' else f'start_{i}'
            nextp = None

            if step == 'init':
                if tokens.get(f'start_{i}', 0) > 0:
                    new_tokens[f'start_{i}'] = 0
                    new_tokens[f'after_init_{i}'] = 1

            elif step == 'split':
                if tokens.get(f'after_init_{i}', 0) > 0:
                    new_tokens[f'after_init_{i}'] = 0
                    new_tokens[f'in_group_{i}'] = 1

            elif step == 'allgather':
                if tokens.get(f'in_group_{i}', 0) > 0:
                    new_tokens[f'in_group_{i}'] = 0
                    new_tokens[f'received_{i}'] = 1

            elif step == 'print':
                if tokens.get(f'received_{i}', 0) > 0:
                    new_tokens[f'received_{i}'] = 0
                    new_tokens[f'printed_{i}'] = 1

            elif step == 'barrier':
                if tokens.get(f'printed_{i}', 0) > 0:
                    new_tokens[f'printed_{i}'] = 0
                    new_tokens[f'finished_{i}'] = 1

        tokens = new_tokens
        frames.append(tokens.copy())

    ani = animation.FuncAnimation(
        fig,
        lambda i: draw_graph(frames[i], steps[i]),
        frames=len(steps),
        interval=interval,
        repeat=False
    )

    plt.show()

# --- Запуск ---
if __name__ == "__main__":
    G = build_mpi_petri_net(world_size=4)
    animate_petri(G, world_size=4, interval=1500)
