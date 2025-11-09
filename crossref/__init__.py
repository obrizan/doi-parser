from more_itertools import first_true

import requests


def find_doi_by_title(title: str) -> dict | None:
    """
    Search Crossref for a DOI by article title.

    Crossref's REST API allows free-text queries. This function sends the title
    as a query string, takes the top result, and returns its DOI if present.
    It does not guarantee correctness: titles may match imperfectly. You should
    verify the match quality (e.g., Levenshtein distance) if precision is required.

    Parameters:
        title (str): Full or partial title of the article.

    Returns:
        Optional[str]: The DOI string if a result contains one; otherwise None.
    """
    url = "https://api.crossref.org/works"
    params = {
        "query.title": title,
        "rows": 5
    }

    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()

    items = r.json().get("message", {}).get("items", [])
    if not items:
        return None

    # Pick the first item with a DOI
    for item in items:
        doi = item.get("DOI")
        if doi:
            return item

    return None



def format_citation(data: dict) -> str:
    # Extract citation details
    title = data["message"]["title"][0]
    authors_data = data["message"].get("author")
    journal = first_true(data["message"]["container-title"])
    year = data["message"]["issued"]["date-parts"][0][0]
    doi = data["message"]["DOI"]
    page = data["message"].get("page")

    # Process authors (initials + last name)
    authors = []
    author_list = None
    if authors_data:
        for author in authors_data:
            initials = " ".join([name[0] + "." for name in author["given"].split()])
            authors.append(f"{author['family']}, {initials}")

        # Join authors with ampersand for the last co-author
        if len(authors) > 1:
            author_list = ", ".join(authors[:-1]) + " & " + authors[-1]
        else:
            author_list = authors[0]

    # Format the citation
    publishing_type = data["message"]["type"]
    match publishing_type, len(authors):
        case "proceedings-article", _:
            citation = f'{author_list} "{title}". {journal}. {year}. p. {page}. DOI: https://doi.org/{doi}'
        case "journal-article", 1 | 2 | 3:
            citation = f'{author_list} "{title}". {journal}. {year}. p. {page}. DOI: https://doi.org/{doi}'
        case "journal-article", _:
            citation = f'{author_list} "{title}". {journal}. {year}. p. {page}. DOI: https://doi.org/{doi}'
        case "standard", _:
            standard_id = data["message"]["DOI"].split("/")[-1].upper().replace(".", "")
            effective_date_parts = data["message"]["approved"]["date-parts"][0]
            effective_date = f"{effective_date_parts[0]:04d}-{effective_date_parts[1]:02d}-{effective_date_parts[2]:02d}"
            publisher_city = data["message"]["publisher-location"].split(",")[0]
            publisher = data["message"]["publisher"]
            year = data["message"]["created"]["date-parts"][0][0]
            page_count = "n/a"
            if isbn := data["message"].get("isbn-type"):
                for i in isbn:
                    if i["type"] == "electronic" and "value" in i:
                        # Placeholder for extracting page count from other source
                        break
            citation = (
                f'{title} : {standard_id}. [Effective from {effective_date}]. '
                f'{publisher_city}: {publisher}, {year}. — {page_count} p.'
            )
        case _:
            raise RuntimeError(
                f"Type {publishing_type} with {len(authors)} author(s) is not supported."
            )
    return citation
