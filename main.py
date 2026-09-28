import argparse
import time

from datetime import (
    datetime,
    timedelta
)

from src.pipeline import (
    run_pipeline
)

from src.database import (
    initialize_database,
    recent_runs
)


def show_status():

    initialize_database()

    runs = recent_runs()

    if not runs:

        print(
            "No pipeline runs found."
        )

        return

    print(
        "\nReportBot Pipeline Status"
    )

    print(
        "-" * 90
    )

    for run in runs:

        print(
            f"Run #{run[0]} | "
            f"{run[3]} | "
            f"Records: {run[4]} | "
            f"Invalid: {run[5]}"
        )

        print(
            f"Started: {run[1]}"
        )

        print(
            f"Finished: {run[2]}"
        )

        print(
            f"Report: {run[6] or '-'}"
        )

        print(
            f"Message: {run[7] or '-'}"
        )

        print(
            "-" * 90
        )


def run_once(
    email=False
):

    result = run_pipeline(
        send_email=email
    )

    metrics = result[
        "metrics"
    ]

    print(
        "\n✓ ReportBot completed successfully"
    )

    print(
        f"Valid records : {result['records']}"
    )

    print(
        f"Invalid rows  : {result['invalid']}"
    )

    print(
        f"PDF report    : {result['report']}"
    )

    print(
        f"Revenue       : "
        f"Rs. {metrics['total_revenue']:,.0f}"
    )

    print(
        f"AOV           : "
        f"Rs. {metrics['aov']:,.0f}"
    )

    print(
        f"Customer Value: "
        f"Rs. {metrics['customer_value']:,.0f}"
    )

    print(
        result["message"]
    )


def wait_until_9am():

    now = datetime.now()

    target = now.replace(
        hour=9,
        minute=0,
        second=0,
        microsecond=0
    )

    if target <= now:

        target += timedelta(
            days=1
        )

    seconds = (
        target - now
    ).total_seconds()

    print(
        f"Scheduler waiting until "
        f"{target:%Y-%m-%d %H:%M}"
    )

    time.sleep(
        seconds
    )


parser = argparse.ArgumentParser(
    description=
    "ReportBot Sales Analytics Pipeline"
)

parser.add_argument(
    "--run",
    action="store_true",
    help="Run pipeline once"
)

parser.add_argument(
    "--email",
    action="store_true",
    help="Send PDF by email"
)

parser.add_argument(
    "--status",
    action="store_true",
    help="Show pipeline history"
)

parser.add_argument(
    "--schedule",
    action="store_true",
    help="Run automatically every day at 9 AM"
)

args = parser.parse_args()


if args.status:

    show_status()

elif args.schedule:

    print(
        "ReportBot scheduler started."
    )

    print(
        "Automatic run time: 9:00 AM"
    )

    while True:

        wait_until_9am()

        run_once(
            args.email
        )

elif args.run or args.email:

    run_once(
        args.email
    )

else:

    parser.print_help()