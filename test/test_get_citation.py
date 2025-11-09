import json

from pytest_csv_params.decorator import csv_params

from crossref import format_citation


@csv_params(id_col="filename", data_file="test/test_data.csv", reuse_id_col=True)
def test_format_citation(filename, citation):
    with open("test/crossref_responses/" + filename) as f:
        assert format_citation(json.load(f)) == citation
