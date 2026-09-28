import os
import smtplib
import time

from pathlib import Path
from email.message import EmailMessage

from dotenv import load_dotenv


load_dotenv()


def send_report(
    pdf_path,
    retries=3
):

    host = os.getenv(
        "SMTP_HOST"
    )

    port = int(
        os.getenv(
            "SMTP_PORT",
            "587"
        )
    )

    username = os.getenv(
        "SMTP_USERNAME"
    )

    password = os.getenv(
        "SMTP_PASSWORD"
    )

    recipient = os.getenv(
        "REPORT_RECIPIENT"
    )

    cc = os.getenv(
        "REPORT_CC",
        ""
    )

    bcc = os.getenv(
        "REPORT_BCC",
        ""
    )

    recipients = [
        x.strip()
        for x in (
            recipient +
            "," +
            cc +
            "," +
            bcc
        ).split(",")
        if x.strip()
    ]

    if not all([
        host,
        username,
        password,
        recipient
    ]):

        return (
            False,
            "Email skipped: SMTP settings are not configured."
        )

    message = EmailMessage()

    message["Subject"] = (
        "ReportBot - Sales Analytics Report"
    )

    message["From"] = username

    message["To"] = recipient

    if cc:
        message["Cc"] = cc

    message.set_content(
        "Attached is the latest "
        "ReportBot sales analytics report."
    )

    message.add_alternative(
        """
        <html>
        <body>

        <h2>ReportBot Sales Analytics</h2>

        <p>
        Your latest automated
        sales analytics report
        is attached.
        </p>

        </body>
        </html>
        """,
        subtype="html"
    )

    pdf_data = Path(
        pdf_path
    ).read_bytes()

    message.add_attachment(
        pdf_data,
        maintype="application",
        subtype="pdf",
        filename=Path(
            pdf_path
        ).name
    )

    last_error = None

    for attempt in range(
        1,
        retries + 1
    ):

        try:

            with smtplib.SMTP(
                host,
                port,
                timeout=20
            ) as server:

                server.starttls()

                server.login(
                    username,
                    password
                )

                server.send_message(
                    message,
                    to_addrs=recipients
                )

            return (
                True,
                f"Report emailed successfully to {recipient}."
            )

        except Exception as error:

            last_error = error

            if attempt < retries:

                time.sleep(
                    2 * attempt
                )

    return (
        False,
        f"Email failed after {retries} attempts: {last_error}"
    )