import argparse
import json
import math
from Source.engine import load_map
from Source.runner import ALGORITHMS, DEFAULT_MEMORY_MIB, DEFAULT_TIMEOUT, run_search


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
    parser.add_argument("--algorithm", choices=ALGORITHMS)
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT, help="Giới hạn tìm đường bằng giây.")
    parser.add_argument("--memory-mib", type=float, default=DEFAULT_MEMORY_MIB, help="Giới hạn bộ nhớ tìm đường bằng MiB.")
    parser.add_argument("--gui", action="store_true", help="Mở cửa sổ minh họa.")
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout < 0:
        parser.error("--timeout phải là số giây hữu hạn và không âm.")
    if not math.isfinite(args.memory_mib) or args.memory_mib < 0:
        parser.error("--memory-mib phải là số MiB hữu hạn và không âm.")

    if args.gui:
        from Source.gui import launch

        launch(args.map_file, args.algorithm or "bfs", args.timeout, args.memory_mib)
        return 0

    try:
        warehouse = load_map(args.map_file)
    except json.JSONDecodeError as error:
        print("Trạng thái: INVALID")
        print(f"Tệp JSON sai cú pháp ở dòng {error.lineno}, cột {error.colno}.")
        return 2
    except (OSError, ValueError) as error:
        print("Trạng thái: INVALID")
        print(error)
        return 2
    if args.algorithm is None:
        show_map(warehouse)
        return 0

    result = run_search(warehouse, args.algorithm, args.timeout, args.memory_mib)
    if result["status"] == "REPLAY_ERROR":
        print("Lỗi kiểm chứng:", result["message"])
        return 1

    print("Trạng thái:", result["status"])
    if result["status"] == "SOLVED":
        print("Đường đi:", " ".join(result["actions"]))
        print("Tọa độ:", result["coordinates"])
        print("Số bước:", len(result["actions"]))
        print("Chi phí:", result["total_cost"])
    elif result["message"]:
        print(result["message"])
    show_stats(result)
    return 0


# In số nút, thời gian và bộ nhớ đỉnh khi tìm đường.
def show_stats(stats):
    print("Số nút mở rộng (expanded):", stats["expanded"])
    print("Số nút sinh ra (generated):", stats["generated"])
    print(f"Thời gian tìm đường: {stats['elapsed_ms']:.3f} ms")
    print(f"Bộ nhớ đỉnh: {stats['peak_mib']:.6f} MiB")
    if stats.get("heuristic_ms", 0.0) > 0:
        print(f"Thời gian tính heuristic: {stats['heuristic_ms']:.3f} ms")
    if stats.get("algorithm") in ("astar-mst", "astar-mst-no-cache"):
        cache_status = "bật" if stats.get("mst_cache_enabled") else "tắt"
        print(f"MST cache: {cache_status}")
        print("MST cache hits:", stats["mst_cache_hits"])
        print("MST cache misses:", stats["mst_cache_misses"])


if __name__ == "__main__":
    raise SystemExit(main())
