from Source.engine import load_map


def main():
    warehouse = load_map("tests/sample.json")

    print("Bản đồ kho:")
    for row in warehouse["grid"]:
        print(row)

    print("Trạm gốc:", warehouse["depot"])
    print("Điểm kiểm hàng:", warehouse["targets"])
    print("Chi phí theo hàng:", warehouse["terrain"])


if __name__ == "__main__":
    main()
