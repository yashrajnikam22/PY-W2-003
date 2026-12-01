import csv

def read_csv_transactions(file_path):
    transactions = []

    with open(file_path,mode="r",newline="",encoding="utf-8") as file:

        reader = csv.DictReader(file)

        for row in reader:
            transactions.append(row)

    return transactions