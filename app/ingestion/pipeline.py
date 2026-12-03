from app.ingestion.csv_reader import read_csv_transactions
from app.ingestion.json_reader import read_json_transactions
from app.ingestion.processor import process_transactions

def run_ingestion(file_path):

    if file_path.endswith(".csv"):
        transactions = read_csv_transactions(file_path)

    elif file_path.endswith(".json"):
        transactions = read_json_transactions(file_path)

    else:
        raise ValueError("Unsupported file format")

    valid, rejected, summary = process_transactions(transactions)

    return valid, rejected, summary