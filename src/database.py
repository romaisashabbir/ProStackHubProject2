import sqlite3

from datetime import datetime


def initialize_database(
    database="reportbot.db"
):

    connection = sqlite3.connect(
        database
    )

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS
        pipeline_runs (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            started_at TEXT,

            finished_at TEXT,

            status TEXT,

            records INTEGER,

            invalid INTEGER,

            report TEXT,

            message TEXT
        )
        """
    )

    connection.commit()
    connection.close()


def start_run(
    database="reportbot.db"
):

    connection = sqlite3.connect(
        database
    )

    cursor = connection.execute(
        """
        INSERT INTO pipeline_runs
        (started_at, status, records, invalid)
        VALUES (?, ?, ?, ?)
        """,
        (
            datetime.now().isoformat(
                timespec="seconds"
            ),
            "RUNNING",
            0,
            0
        )
    )

    run_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return run_id


def finish_run(
    run_id,
    status,
    records,
    invalid,
    report,
    message,
    database="reportbot.db"
):

    connection = sqlite3.connect(
        database
    )

    connection.execute(
        """
        UPDATE pipeline_runs

        SET
            finished_at = ?,
            status = ?,
            records = ?,
            invalid = ?,
            report = ?,
            message = ?

        WHERE id = ?
        """,
        (
            datetime.now().isoformat(
                timespec="seconds"
            ),
            status,
            records,
            invalid,
            str(report) if report else None,
            message,
            run_id
        )
    )

    connection.commit()
    connection.close()


def recent_runs(
    database="reportbot.db",
    limit=10
):

    connection = sqlite3.connect(
        database
    )

    rows = connection.execute(
        """
        SELECT *
        FROM pipeline_runs

        ORDER BY id DESC

        LIMIT ?
        """,
        (limit,)
    ).fetchall()

    connection.close()

    return rows