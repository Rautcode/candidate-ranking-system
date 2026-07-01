import pandas as pd

def convert_csv_to_xlsx():
    try:
        # Read the CSV file
        df = pd.read_csv('ranked_output.csv')
        
        # Write it to an Excel file
        df.to_excel('ranked_output.xlsx', index=False)
        print("Successfully converted ranked_output.csv to ranked_output.xlsx")
    except Exception as e:
        print(f"Error during conversion: {e}")

if __name__ == "__main__":
    convert_csv_to_xlsx()
