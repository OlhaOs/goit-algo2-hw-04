import matplotlib.pyplot as plt
import networkx as nx


def build_logistics_graph():
    G = nx.DiGraph()

    # Термінали до складів
    G.add_edge("T1", "S1", capacity=25)
    G.add_edge("T1", "S2", capacity=20)
    G.add_edge("T1", "S3", capacity=15)
    G.add_edge("T2", "S3", capacity=15)
    G.add_edge("T2", "S4", capacity=30)
    G.add_edge("T2", "S2", capacity=10)

    # Склади до магазинів
    G.add_edge("S1", "M1", capacity=15)
    G.add_edge("S1", "M2", capacity=10)
    G.add_edge("S1", "M3", capacity=20)

    G.add_edge("S2", "M4", capacity=15)
    G.add_edge("S2", "M5", capacity=10)
    G.add_edge("S2", "M6", capacity=25)

    G.add_edge("S3", "M7", capacity=20)
    G.add_edge("S3", "M8", capacity=15)
    G.add_edge("S3", "M9", capacity=10)

    G.add_edge("S4", "M10", capacity=20)
    G.add_edge("S4", "M11", capacity=10)
    G.add_edge("S4", "M12", capacity=15)
    G.add_edge("S4", "M13", capacity=5)
    G.add_edge("S4", "M14", capacity=10)

    # Додаткові вершини для джерела і стоку
    G.add_node("super_source")
    G.add_node("super_sink")

    # Зв'язок джерела з терміналами
    G.add_edge("super_source", "T1", capacity=float("inf"))
    G.add_edge("super_source", "T2", capacity=float("inf"))

    # Зв'язок магазинів зі стоком
    for i in range(1, 15):
        G.add_edge(f"M{i}", "super_sink", capacity=float("inf"))

    return G


def compute_max_flow(graph):
    flow_value, flow_dict = nx.maximum_flow(
        graph, "super_source", "super_sink", flow_func=nx.algorithms.flow.edmonds_karp
    )
    return flow_value, flow_dict


def extract_terminal_to_store_flows(flow_dict):
    result = []
    for terminal in ["T1", "T2"]:
        # для кожного складу, на який йде потік з терміналу
        for warehouse, flow_to_warehouse in flow_dict[terminal].items():
            if flow_to_warehouse > 0:
                # для кожного магазину, на який йде потік з цього складу
                for store, flow in flow_dict[warehouse].items():
                    if flow > 0:
                        result.append(
                            {
                                "Термінал": terminal,
                                "Магазин": store,
                                "Фактичний Потік": flow,
                            }
                        )
    # сортування за терміналом та магазином
    result.sort(key=lambda x: (x["Термінал"], x["Магазин"]))
    return result


def analyze_flows(table):
    terminal_sums = {}
    store_sums = {}
    for row in table:
        terminal_sums[row["Термінал"]] = (
            terminal_sums.get(row["Термінал"], 0) + row["Фактичний Потік"]
        )
        store_sums[row["Магазин"]] = (
            store_sums.get(row["Магазин"], 0) + row["Фактичний Потік"]
        )

    max_terminal = max(terminal_sums.items(), key=lambda x: x[1])
    min_store = min(store_sums.items(), key=lambda x: x[1])

    print(
        f"\nТермінал з найбільшим потоком: {max_terminal[0]} ({max_terminal[1]} одиниць)"
    )
    print(
        f"Магазин з найменшим отриманим товаром: {min_store[0]} ({min_store[1]} одиниць)\n"
    )


def run_logistics_flow_simulation():
    G = build_logistics_graph()
    draw_ordered_logistics_graph(G)
    flow_value, flow_dict = compute_max_flow(G)

    print(f"Максимальний загальний потік: {flow_value} одиниць\n")

    table = extract_terminal_to_store_flows(flow_dict)

    print("Термінал\tМагазин\t\tФактичний Потік (од.)")
    for row in table:
        print(f"{row['Термінал']}\t\t{row['Магазин']}\t\t{row['Фактичний Потік']}")

    analyze_flows(table)


def draw_ordered_logistics_graph(G):
    pos = {}

    # координати по рівнях
    pos["super_source"] = (0, 0)
    pos["T1"], pos["T2"] = (2, 1), (2, -1)
    pos["S1"], pos["S2"], pos["S3"], pos["S4"] = (
        (4, 1.5),
        (4, 0.5),
        (4, -0.5),
        (4, -1.5),
    )

    # розташування магазинів рівномірно
    y = 3.0
    for i in range(1, 15):
        pos[f"M{i}"] = (6, y)
        y -= 0.3

    pos["super_sink"] = (8, 0)

    plt.figure(figsize=(12, 6))
    nx.draw(
        G, pos, with_labels=True, node_size=1000, node_color="lightgreen", arrows=True
    )
    nx.draw_networkx_edge_labels(
        G, pos, edge_labels=nx.get_edge_attributes(G, "capacity")
    )
    plt.title("Логістична мережа (термінали → склади → магазини)")
    plt.axis("off")
    plt.show()


if __name__ == "__main__":
    run_logistics_flow_simulation()


"""
1. Хоча сумарно Т1 має більшу пропускну здатність, фактично Е2 забезпечує більший товаропотік
2. М13 має найменшу пропускну здатність 5, (є також ребра з 10), Низькі пропускні здатності (особливо у входах термінал→склад) 
обмежують, скільки товару може дійти до відповідних магазинів; загальний потік обмежено сумою виходів терміналів (115)
3. Отримали 0 одиниць: M3, M9, M12, M13, M14. Через недостатній вхід у відповідні склади або пріоритезація розподілу 
(складам надходить менше, ніж їхні сумарні виходи). Щоб збільшити постачання цим магазинам, потрібно підвищити пропускну 
здатність шляхів або додати додаткові маршрути від терміналів до цих складів.
4. Вузькі місця - це ребра термінал → склад з обмеженою пропускною здатністю (T1-S1=25, T1-S2=20, T1-S3=15, T2-S4=30, T2-S2=10 
тощо). Вони визначають максимум розподілу далі по мережі. Потрюіно підвищити ємність критичних ребер, додати нові зв’язки 
або перерозподілити запаси між складами. Це дозволить використати незадіяні вихідні пропускні здібності складів
 і підвищити постачання в нині недозабезпечені магазини.
"""
