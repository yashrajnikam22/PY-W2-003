import json

def read_json_transactions(file_path):
    with open(file_path, mode="r", encoding="utf-8") as file:
        transactions = json.load(file)

    return transactions
