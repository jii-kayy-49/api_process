import csv
import os


class ReportService:

    @staticmethod
    def create_error_csv(
        validation_results,
        file_path
    ):

        os.makedirs(
            os.path.dirname(file_path),
            exist_ok=True
        )

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "record_number",
                "field",
                "error_code",
                "received",
                "expected",
                "message"
            ])

            for result in validation_results:

                record_number = result.get(
                    "record_number"
                )

                for error in result.get(
                    "errors",
                    []
                ):

                    writer.writerow([
                        record_number,
                        error.get("field"),
                        error.get("error_code"),
                        error.get("received"),
                        error.get("expected"),
                        error.get("message")
                    ])

        return file_path

    @staticmethod
    def create_correction_csv(
        validation_results,
        file_path
    ):

        os.makedirs(
            os.path.dirname(file_path),
            exist_ok=True
        )

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "record_number",
                "field",
                "original_value",
                "corrected_value",
                "reason"
            ])

            for result in validation_results:

                record_number = result.get(
                    "record_number"
                )

                for correction in result.get(
                    "corrections",
                    []
                ):

                    writer.writerow([
                        record_number,
                        correction.get("field"),
                        correction.get(
                            "original_value"
                        ),
                        correction.get(
                            "corrected_value"
                        ),
                        correction.get("reason")
                    ])

        return file_path