import argparse

from Source.bfs import bfs
from Source.dfs import dfs
from Source.engine import load_map, replay


# In bản đồ, trạm gốc, các điểm kiểm hàng và chi phí từng ô.
def show_map(warehouse):
    print("Bản đồ kho:")
    for row in warehouse["grid"]:
        print(row)

    print("Trạm gốc:", warehouse["depot"])
    print("Điểm kiểm hàng:", warehouse["targets"])
    print("Chi phí theo hàng:", warehouse["terrain"])


# Đọc bản đồ, chạy thuật toán đã chọn và kiểm tra đường tìm được.
def main():
    parser = argparse.ArgumentParser(description="Tìm đường cho robot trong kho.")
    parser.add_argument("map_file", nargs="?", default="tests/sample.json")
    parser.add_argument("--algorithm", choices=["bfs", "dfs"])
    args = parser.parse_args()

    warehouse = load_map(args.map_file)
    if args.algorithm is None:
        show_map(warehouse)
        return 0

    if args.algorithm == "bfs":
        actions = bfs(warehouse)
    else:
        actions = dfs(warehouse)

    if actions is None:
        print("Trạng thái: UNSOLVABLE")
        return 0

    completed, total_cost, message = replay(warehouse, actions)
    if not completed:
        print("Lỗi kiểm chứng:", message)
        return 1

    print("Trạng thái: SOLVED")
    print("Đường đi:", " ".join(actions))
    print("Số bước:", len(actions))
    print("Chi phí:", total_cost)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
