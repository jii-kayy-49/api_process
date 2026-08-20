import json
import pandas as pd


class UploadService:

    @staticmethod
    def read_json(file_content: bytes) -> list[dict]:

        data = json.loads(
            file_content.decode("utf-8")
        )

        if isinstance(data, dict):
            data = [data]

        if not isinstance(data, list):
            raise ValueError(
                "JSON must contain an object or a list of objects."
            )

        return data

    @staticmethod
    def read_csv(file_content: bytes) -> list[dict]:

        from io import BytesIO

        dataframe = pd.read_csv(
            BytesIO(file_content),
            dtype=str
        )

        dataframe = dataframe.fillna("")

        return dataframe.to_dict(
            orient="records"
        )

    @staticmethod
    def read_excel(file_content: bytes) -> list[dict]:

        from io import BytesIO

        dataframe = pd.read_excel(
            BytesIO(file_content),
            dtype=str
        )

        dataframe = dataframe.fillna("")

        return dataframe.to_dict(
            orient="records"
        )

    @classmethod
    def read_file(
        cls,
        filename: str,
        file_content: bytes
    ) -> list[dict]:

        filename = filename.lower()

        if filename.endswith(".json"):
            return cls.read_json(file_content)

        if filename.endswith(".csv"):
            return cls.read_csv(file_content)

        if filename.endswith(".xlsx"):
            return cls.read_excel(file_content)

        raise ValueError(
            "Unsupported file format. "
            "Only JSON, CSV and XLSX are supported."
        )