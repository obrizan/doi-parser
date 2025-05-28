import requests


def check_publication_in_scopus(doi, api_key):
    # Define the SCOPUS API URL
    url = f"https://api.elsevier.com/content/search/scopus?query=DOI({doi})"

    # Set the headers, including the API key
    headers = {"Accept": "application/json", "X-ELS-APIKey": api_key}

    # Send the GET request to SCOPUS API
    response = requests.get(url, headers=headers)

    # Check if the request was successful
    if response.status_code == 200:
        data = response.json()
        if int(data["search-results"]["opensearch:totalResults"]) > 0:
            return True  # Publication is in SCOPUS
        else:
            return False  # Publication is not in SCOPUS
    else:
        # Handle errors
        return f"Error: {response.status_code}, {response.text}"
