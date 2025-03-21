import requests
from bs4 import BeautifulSoup

#  0: Request
def request_github_trending(url):
    """
    This function uses the 'requests' library to fetch the HTML content of the page.
    It takes a URL as input and returns the page content as a text string.
    """
    # Send an HTTP GET request to the provided URL
    response = requests.get(url)
    # Check if the request was successful (will raise an error for bad responses)
    response.raise_for_status()
    # Return the HTML content of the page
    return response.text

# 1: Extract
def extract(page):
    """
    This function uses BeautifulSoup to parse the HTML page.
    It finds and returns a list of HTML elements that contain the repository information.
    We assume that each repository is contained in an <article> tag with the class 'Box-row'.
    """
    # Parse the HTML content using BeautifulSoup
    soup = BeautifulSoup(page, 'html.parser')
    # Find all <article> elements with the class 'Box-row'
    repo_elements = soup.find_all('article', class_='Box-row')
    # Return the list of repository HTML elements
    return repo_elements

#  2: Transform
def transform(html_repos):
    """
    This function processes each repository HTML element and extracts:
    - Developer name
    - Repository name
    - Number of stars
    The function returns a list of dictionaries, each representing one repository.
    """
    # Create an empty list to store repository data
    repo_data = []
    
    # Loop over only the top 25 repository elements
    for repo in html_repos[:25]:
        # Find the <h1> tag which contains the repository full name
        h1 = repo.find('h1')
        if h1:
            # Inside <h1>, there is an <a> tag with the text "developer / repository_name"
            a_tag = h1.find('a')
            if a_tag:
                full_name = a_tag.get_text(strip=True)
                # Split the text on '/' to separate the developer and repository name
                parts = full_name.split('/')
                if len(parts) == 2:
                    developer = parts[0].strip()
                    repository_name = parts[1].strip()
                else:
                    developer = full_name.strip()
                    repository_name = ""
        else:
            developer = ""
            repository_name = ""
        
        # Find the <a> tag that contains the number of stars.
        # It is identified by an href attribute ending with '/stargazers'
        star_link = repo.find('a', href=lambda x: x and x.endswith('/stargazers'))
        if star_link:
            nbr_stars = star_link.get_text(strip=True)
        else:
            nbr_stars = "0"
        
        # Append the repository information as a dictionary to our list
        repo_data.append({
            'developer': developer,
            'repository_name': repository_name,
            'nbr_stars': nbr_stars
        })
    
    # Return the list of repository dictionaries
    return repo_data

# 3: Format
def format(repositories_data):
    """
    This function takes a list of repository dictionaries and converts it into a CSV string.
    The CSV will have three columns: Developer, Repository Name, and Number of Stars.
    """
    # Define the CSV header
    csv_lines = ["Developer,Repository Name,Number of Stars"]
    
    # Loop through each repository dictionary
    for repo in repositories_data:
        # Create a CSV line by joining the dictionary values with commas
        line = f"{repo['developer']},{repo['repository_name']},{repo['nbr_stars']}"
        csv_lines.append(line)
    
    # Join all lines with newline characters to form the final CSV string
    return "\n".join(csv_lines)

# Example usage of the functions:
if __name__ == "__main__":
    # URL of the static trending repositories page
    url = 'https://storage.googleapis.com/qwasar-public/track-ds/trending_14_06_2022'
    
    # Step 0: Request the page content from the URL
    page_content = request_github_trending(url)
    
    # Step 1: Extract the HTML elements that contain repository data
    repo_elements = extract(page_content)
    
    # Step 2: Transform the HTML elements into a list of dictionaries with repository info
    repo_list = transform(repo_elements)
    
    # Step 3: Format the repository data into a CSV string
    csv_result = format(repo_list)
    
    # Print the final CSV result
    print(csv_result)
