import requests

from crossref import format_citation, find_doi_by_title
from scopus import get_by_doi


def get_citation_from_doi(doi: str) -> str:
    url = f"https://api.crossref.org/works/{doi}"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        citation = format_citation(data)
        return citation
    else:
        raise RuntimeError(f"Error: Unable to retrieve data for DOI {doi}")


# Example usage
doi = "10.1145/2970276.2970358"
citation = get_citation_from_doi(doi)
print(citation)

scopus_data = get_by_doi(doi)
if scopus_data:
    print(f"DOI {doi}, Scopus: {scopus_data.url}")
else:
    print(f"DOI {doi} not found in Scopus.")


title = "Fanout-Based Reliability Model for SER Estimation in Combinational Circuits"
print(find_doi_by_title(title))
