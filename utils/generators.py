import csv

def read_transactions(file_path):

    with open(file_path, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        for transaction in reader:
            yield transaction

def filter_large_transactions(file_path, minimum_amount):

    for transaction in read_transactions(file_path):

        amount = float(transaction["amount"])

        if amount >= minimum_amount:
            yield transaction
