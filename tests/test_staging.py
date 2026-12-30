import csv
import re
import subprocess
from html import escape

import requests

STAGING_URL = "http://127.0.0.1:8002/"


def test_smoke():
    response = requests.get(STAGING_URL, timeout=5)
    assert response.status_code == 200
    assert '<table class="schedule__table"' in response.text

    has_shifts = '<th scope="row">' in response.text
    no_shifts = "No shifts scheduled." in response.text
    assert has_shifts or no_shifts


def get_first_shift():
    output = subprocess.check_output(
        [
            "/usr/bin/docker", "exec", "staging-db-1",
            "psql", "--username=postgres", "--dbname=clinic",
            "--csv", "--tuples-only", "--command",
            """
            SELECT doctor_name,
                   to_char(start_time, 'HH24:MI'),
                   to_char(end_time, 'HH24:MI')
            FROM schedule_doctorschedule
            ORDER BY start_time, id
            LIMIT 1
            """,
        ],
        text=True,
        timeout=10,
    )
    assert output.strip(), "No shifts in the staging database"
    return next(csv.reader([output]))


def test_integration():
    doctor, start, end = get_first_shift()
    response = requests.get(STAGING_URL, timeout=5)
    html = re.sub(r">\s+<", "><", response.text)

    expected = (
        f'<tr><th scope="row">{escape(doctor)}</th>'
        f"<td>{start}</td>"
        f"<td>{end}</td>"
    )
    assert expected in html