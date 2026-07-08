import pandas as pd


class FileUploader:
    """
    Handles reading uploaded CSV and Excel files.
    """

    @staticmethod
    def load_file(uploaded_file):
        """
        Read an uploaded CSV/Excel file and return
        a cleaned pandas DataFrame.
        """

        if uploaded_file is None:
            return None

        file_name = uploaded_file.name.lower()

        if file_name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        elif file_name.endswith((".xlsx", ".xls")):
            df = pd.read_excel(uploaded_file)
        else:
            raise ValueError("Unsupported file format. Upload a CSV or Excel file.")

        df.dropna(how="all", inplace=True)
        df.dropna(axis=1, how="all", inplace=True)
        df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
        return df
