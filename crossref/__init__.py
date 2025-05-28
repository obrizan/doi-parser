def format_citation(data: dict) -> str:
    # Extract citation details
    title = data["message"]["title"][0]
    authors_data = data["message"]["author"]
    journal = data["message"]["container-title"][0]
    year = data["message"]["issued"]["date-parts"][0][0]
    doi = data["message"]["DOI"]
    page = data["message"].get("page")

    # Process authors (initials + last name)
    authors = []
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
        case "journal-article", 1:
            citation = f'{author_list} "{title}". {journal}. {year}. p. {page}. DOI: https://doi.org/{doi}'
        case _:
            raise RuntimeError(
                f"Type {publishing_type} with {len(authors)} author(s) is not supported."
            )
    return citation
