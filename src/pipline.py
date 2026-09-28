from pathlib import Path
from datetime import datetime

from .ingestion import ingest
from .analytics import calculate
from .pdf_report import build_report

from .database import (
    initialize_database,
    start_run,
    finish_run
)

from .email_sender import send_report


BASE_DIR = Path(
    __file__
).resolve().parent.parent


INCOMING = (
    BASE_DIR /
    "data" /
    "incoming"
)

QUARANTINE = (
    BASE_DIR /
    "data" /
    "quarantine"
)

REPORTS = (
    BASE_DIR /
    "reports"
)

DATABASE = (
    BASE_DIR /
    "reportbot.db"
)


def run_pipeline(
    send_email=False
):

    initialize_database(
        DATABASE
    )

    run_id = start_run(
        DATABASE
    )

    try:

        # 1. Ingestion
        data, invalid = ingest(
            INCOMING,
            QUARANTINE
        )

        # 2. Analytics
        metrics = calculate(
            data
        )

        # 3. PDF
        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        pdf_path = (
            REPORTS /
            f"sales_report_{timestamp}.pdf"
        )

        build_report(
            metrics,
            pdf_path
        )

        # 4. Email
        message = (
            "Email not requested."
        )

        if send_email:

            _, message = send_report(
                pdf_path
            )

        # 5. Database
        finish_run(
            run_id,
            "SUCCESS",
            len(data),
            invalid,
            pdf_path,
            message,
            DATABASE
        )

        return {
            "records": len(data),
            "invalid": invalid,
            "report": pdf_path,
            "metrics": metrics,
            "message": message
        }

    except Exception as error:

        finish_run(
            run_id,
            "FAILED",
            0,
            0,
            None,
            str(error),
            DATABASE
        )

        raise