# Checks for the link if it is correct or not and extracts the dataset name from the link
import urllib.parse as urlparse

def check_kaggle_link(link):
    # Check if the link is a valid Kaggle dataset link
    parsed_url = urlparse.urlparse(link)
    if parsed_url.netloc != "www.kaggle.com":
        return False, None, None

    # Extract the dataset name from the link
    path_parts = parsed_url.path.strip("/").split("/")
    if len(path_parts) < 2 or path_parts[0] != "datasets":
        return False, None, None
    dataset_name = path_parts[-1]
    data_name = path_parts[-2]+"/"+dataset_name

    return True, dataset_name, data_name

