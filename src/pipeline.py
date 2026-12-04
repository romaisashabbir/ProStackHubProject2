from datetime import datetime
from pathlib import Path

from .analytics import calculate
from .database import initialize_database, start_run, finish_run
from .email_sender import send_report
from .ingestion import ingest
from .pdf_report import build_report

BASE_DIR = Path(__file__).resolve().parent.parent
INCOMING = BASE_DIR / "Data" / "incoming"
QUARANTINE = BASE_DIR / "Data" / "quarantine"
REPORTS = BASE_DIR / "reports"
DATABASE = BASE_DIR / "reportbot.db"


def run_pipeline(send_email=False):
    """Run ingestion, analytics, PDF generation, optional email and history logging."""
    initialize_database(DATABASE)
    run_id = start_run(DATABASE)

    records = 0
    invalid = 0
    pdf_path = None

    try:
        data, invalid = ingest(INCOMING, QUARANTINE)
        records = len(data)

        if data.empty:
            raise ValueError(
                "No valid sales records were found. Check the quarantine files."
            )

        metrics = calculate(data)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_path = REPORTS / f"sales_report_{timestamp}.pdf"
        build_report(metrics, pdf_path)

        message = "Email not requested."
        if send_email:
            email_sent, message = send_report(pdf_path)
            if not email_sent:
                # Report generation succeeded; email delivery is recorded separately.
                message = f"Report generated, but email delivery failed: {message}"

        finish_run(
            run_id, "SUCCESS", records, invalid, pdf_path, message, DATABASE
        )

        return {
            "records": records,
            "invalid": invalid,
            "report": pdf_path,
            "metrics": metrics,
            "message": message,
        }

    except Exception as error:
        finish_run(
            run_id,
            "FAILED",
            records,
            invalid,
            pdf_path,
            str(error),
            DATABASE,
        )
        raise
