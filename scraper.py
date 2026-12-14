"""
Phase 1: Web Scraper for Country Data
Scrapes the first 20 countries from https://www.scrapethissite.com/pages/simple/
Extracts: Country Name, Capital, Population, Area (sq km)
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any


def scrape_countries(max_countries: int = 20) -> List[Dict[str, Any]]:
    """
    Scrape country data from scrapethissite.com
    
    Args:
        max_countries: Maximum number of countries to scrape (default: 20)
    
    Returns:
        List of dictionaries containing country data with keys:
        - country_name: str
        - capital: str
        - population: int
        - area: float
    """
    url = 'https://www.scrapethissite.com/pages/simple/'
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        countries_data = []
        country_elements = soup.find_all('div', class_='country')
        
        for country_element in country_elements[:max_countries]:
            try:
                # Extract country name
                name_elem = country_element.find('h3', class_='country-name')
                country_name = name_elem.get_text(strip=True) if name_elem else None
                
                # Extract capital
                capital_elem = country_element.find('span', class_='country-capital')
                capital = capital_elem.get_text(strip=True) if capital_elem else None
                
                # Extract population
                population_elem = country_element.find('span', class_='country-population')
                population = int(population_elem.get_text(strip=True)) if population_elem else None
                
                # Extract area
                area_elem = country_element.find('span', class_='country-area')
                area = float(area_elem.get_text(strip=True)) if area_elem else None
                
                if all([country_name, capital, population is not None, area is not None]):
                    countries_data.append({
                        'country_name': country_name,
                        'capital': capital,
                        'population': population,
                        'area': area
                    })
            except (ValueError, AttributeError) as e:
                print(f"Warning: Error parsing country element: {e}")
                continue
        
        print(f"Successfully scraped {len(countries_data)} countries")
        return countries_data
    
    except requests.RequestException as e:
        print(f"Error fetching URL: {e}")
        return []


if __name__ == '__main__':
    countries = scrape_countries(20)
    
    print("\n" + "="*70)
    print("SCRAPED COUNTRY DATA")
    print("="*70)
    
    for i, country in enumerate(countries, 1):
        print(f"\n{i}. {country['country_name']}")
        print(f"   Capital: {country['capital']}")
        print(f"   Population: {country['population']:,}")
        print(f"   Area: {country['area']:,.1f} sq km")
    
    print(f"\n{'='*70}")
    print(f"Total countries scraped: {len(countries)}")
    print("="*70)
