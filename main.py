import os

import requests

from crossref import format_citation
from scopus import check_publication_in_scopus


def get_citation_from_doi(doi):
    url = f"https://api.crossref.org/works/{doi}"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        citation = format_citation(data)
        return citation
    else:
        return f"Error: Unable to retrieve data for DOI {doi}"


# Example usage
doi = "10.1145/2970276.2970358"
citation = get_citation_from_doi(doi)
print(citation)

is_in_scopus = check_publication_in_scopus(doi, os.environ["SCOPUS_API_KEY"])
print(is_in_scopus)
