from __future__ import annotations

from eumyo_api.extraction.extractor import extract_opportunity_from_html


def test_extracts_core_fields_from_html() -> None:
    html = """
    <html>
      <head>
        <title>European AI Hackathon 2026</title>
      </head>
      <body>
        <h1>European AI Hackathon 2026</h1>
        <p>Join our hackathon for students and early founders.</p>
        <p>Deadline: 2026-05-20</p>
        <p>Age 16-26 welcome.</p>
      </body>
    </html>
    """

    extracted = extract_opportunity_from_html(html)

    assert extracted.title == "European AI Hackathon 2026"
    assert extracted.opportunity_type == "hackathon"
    assert extracted.deadline_at is not None
    assert extracted.deadline_at.date().isoformat() == "2026-05-20"
    assert extracted.min_age == 16
    assert extracted.max_age == 26
    assert extracted.city is None
    assert extracted.country is None


def test_extracts_country_from_title_hint() -> None:
    html = """
    <html>
      <head>
        <title>CRG Research Training Program 2026 in Spain (Fully Funded)</title>
      </head>
      <body>
        <p>Research training in Europe for students.</p>
      </body>
    </html>
    """

    extracted = extract_opportunity_from_html(html)

    assert extracted.country == "ES"
    assert extracted.city is None


def test_extracts_city_and_country_from_title_hint() -> None:
    html = """
    <html>
      <head>
        <title>NUS Young Professionals Program (YPP) 2026, Singapore (Fully Funded)</title>
      </head>
      <body>
        <p>Leadership program for young professionals.</p>
      </body>
    </html>
    """

    extracted = extract_opportunity_from_html(html)

    assert extracted.country == "SG"
    assert extracted.city == "Singapore"


def test_extracts_none_when_fields_missing() -> None:
    html = "<html><body><p>General info page.</p></body></html>"

    extracted = extract_opportunity_from_html(html)

    assert extracted.opportunity_type is None
    assert extracted.deadline_at is None
    assert extracted.min_age is None
    assert extracted.max_age is None
    assert extracted.country is None
    assert extracted.city is None
