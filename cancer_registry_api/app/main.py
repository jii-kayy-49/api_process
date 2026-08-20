from fastapi import FastAPI
from app.validation.engine import ValidationEngine
from fastapi import UploadFile, File, HTTPException
from app.services.upload_service import UploadService
from app.services.report_service import ReportService


app = FastAPI(
    title="Cancer Registry Validation API",
    version="1.0.0"
)

validator = ValidationEngine(
    "rules/patient.yaml"
)


@app.get("/")
def root():
    return {
        "application": "Cancer Registry Validation API",
        "status": "running"
    }


@app.post("/api/v1/validate")
def validate_record(data: dict):
    return validator.validate(data)


@app.post("/api/v1/validate/bulk")
def validate_bulk(records: list[dict]):

    results = []

    total_records = len(records)
    valid_records = 0
    corrected_records = 0
    invalid_records = 0

    for index, record in enumerate(records, start=1):

        result = validator.validate(record)

        # Add record number so we know exactly
        # which hospital record has the problem.
        result["record_number"] = index

        results.append(result)

        if result["status"] == "VALID":
            valid_records += 1

        elif result["status"] == "CORRECTED":
            corrected_records += 1

        elif result["status"] == "INVALID":
            invalid_records += 1

    return {
        "status": "COMPLETED",
        "summary": {
            "total_records": total_records,
            "valid_records": valid_records,
            "corrected_records": corrected_records,
            "invalid_records": invalid_records
        },
        "records": results
    }


@app.post("/api/v1/upload")
async def upload_file(
    file: UploadFile = File(...)
):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No file was selected."
        )

    allowed_extensions = (
        ".json",
        ".csv",
        ".xlsx"
    )

    filename = file.filename.lower()

    if not filename.endswith(
        allowed_extensions
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported file format. "
                "Only JSON, CSV and XLSX "
                "files are supported."
            )
        )

    try:

        file_content = await file.read()

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        records = UploadService.read_file(
            file.filename,
            file_content
        )

        results = []

        valid_records = 0
        corrected_records = 0
        invalid_records = 0

        for index, record in enumerate(
            records,
            start=1
        ):

            result = validator.validate(
                record
            )

            result["record_number"] = index

            results.append(result)

            if result["status"] == "VALID":
                valid_records += 1

            elif result["status"] == "CORRECTED":
                corrected_records += 1

            elif result["status"] == "INVALID":
                invalid_records += 1

        # ---------------------------------------
        # Generate error report
        # ---------------------------------------

        error_report = None

        if invalid_records > 0:

            error_report = (
                "reports/validation_errors.csv"
            )

            ReportService.create_error_csv(
                results,
                error_report
            )

        # ---------------------------------------
        # Generate correction report
        # ---------------------------------------

        correction_report = None

        if corrected_records > 0:

            correction_report = (
                "reports/corrections.csv"
            )

            ReportService.create_correction_csv(
                results,
                correction_report
            )

        return {
            "status": "COMPLETED",

            "file": file.filename,

            "summary": {
                "total_records": len(records),
                "valid_records": valid_records,
                "corrected_records": corrected_records,
                "invalid_records": invalid_records
            },

            "reports": {
                "error_report": error_report,
                "correction_report": correction_report
            },

            "records": results
        }

    except HTTPException:
        raise

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:

        print(
            f"UPLOAD ERROR: "
            f"{type(error).__name__}: {error}"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                f"File processing failed: "
                f"{type(error).__name__}: "
                f"{error}"
            )
        )