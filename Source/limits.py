import time
import tracemalloc


# Dừng tìm kiếm nếu đã tới mốc hết thời gian.
def check_timeout(deadline):
    if deadline is not None and time.perf_counter() >= deadline:
        raise TimeoutError("Đã hết thời gian tìm đường.")


# Dừng tìm kiếm khi bộ nhớ đỉnh đã chạm giới hạn.
def check_memory_limit(memory_limit_mib):
    if memory_limit_mib is None:
        return
    _, peak_bytes = tracemalloc.get_traced_memory()
    peak_mib = peak_bytes / (1024 * 1024)
    if peak_mib >= memory_limit_mib:
        raise MemoryError("Đã chạm giới hạn bộ nhớ tìm đường.")
