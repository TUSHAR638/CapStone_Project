"""
Phase 4: Client Script with Pandas DataFrame and CSV Export
Retrieves country data via API and exports to CSV
"""

import requests
import pandas as pd
from typing import List, Dict
import sys
import os
import matplotlib.pyplot as plt

# Set encoding for Windows console
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'


class CountryAPIClient:
    """Client to interact with Country Data API."""
    
    def __init__(self, base_url: str = "http://127.0.0.1:8001"):
        """
        Initialize the API client.
        
        Args:
            base_url: Base URL of the FastAPI server
        """
        self.base_url = base_url
        self.session = requests.Session()
    
    def get_all_countries(self) -> List[Dict]:
        """
        Retrieve all countries from the API.
        
        Returns:
            List of country dictionaries
        """
        try:
            response = self.session.get(f"{self.base_url}/countries")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching countries: {e}")
            return []
    
    def get_country(self, country_name: str) -> Dict:
        """
        Retrieve a specific country by name.
        
        Args:
            country_name: Name of the country
        
        Returns:
            Country data dictionary or None
        """
        try:
            response = self.session.get(f"{self.base_url}/countries/{country_name}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching country '{country_name}': {e}")
            return None
    
    def get_statistics(self) -> Dict:
        """
        Retrieve database statistics.
        
        Returns:
            Statistics dictionary
        """
        try:
            response = self.session.get(f"{self.base_url}/statistics")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching statistics: {e}")
            return {}
    
    def health_check(self) -> bool:
        """
        Check if API is running.
        
        Returns:
            True if API is healthy, False otherwise
        """
        try:
            response = self.session.get(f"{self.base_url}/health")
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False


def export_to_csv(data: List[Dict], filename: str = "exported_countries.csv") -> bool:
    """
    Export country data to CSV file.
    
    Args:
        data: List of country dictionaries
        filename: Output CSV filename
    
    Returns:
        True if successful, False otherwise
    """
    try:
        df = pd.DataFrame(data)
        
        # Reorder columns for better readability
        columns = ['country_name', 'capital', 'population', 'area']
        df = df[columns]
        
        # Rename columns for better CSV headers
        df.columns = ['Country Name', 'Capital', 'Population', 'Area (sq km)']
        
        df.to_csv(filename, index=False)
        print(f"[OK] Successfully exported {len(df)} countries to '{filename}'")
        return True
    except Exception as e:
        print(f"Error exporting to CSV: {e}")
        return False


def display_dataframe_info(df: pd.DataFrame):
    """Display information about the DataFrame."""
    print("\n" + "="*70)
    print("DATAFRAME INFORMATION")
    print("="*70)
    print(f"\nShape: {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"\nColumns: {', '.join(df.columns.tolist())}")
    print(f"\nData Types:\n{df.dtypes}")
    print(f"\nFirst 5 rows:")
    print(df.head())
    print(f"\nBasic Statistics:")
    print(df[['Population', 'Area (sq km)']].describe())


def create_scatter_plot(df: pd.DataFrame, filename: str = "population_vs_area.png") -> bool:
    """Create and save a population-versus-area scatter plot."""
    try:
        plt.figure(figsize=(12, 7))
        plt.scatter(df["Population"], df["Area (sq km)"], alpha=0.7)
        plt.title("Country Population vs Area")
        plt.xlabel("Population")
        plt.ylabel("Area (sq km)")
        plt.grid(True, linestyle="--", alpha=0.5)
        plt.tight_layout()
        plt.savefig(filename, dpi=150)
        plt.close()
        print(f"[OK] Successfully saved scatter plot to '{filename}'")
        return True
    except Exception as e:
        print(f"Error creating scatter plot: {e}")
        return False


def main():
    """Main client execution."""
    print("="*70)
    print("COUNTRY DATA API CLIENT")
    print("="*70)
    
    # Initialize client
    client = CountryAPIClient()
    
    # Check API health
    print("\nChecking API health...")
    if not client.health_check():
        print("[X] API is not running. Please start the FastAPI server.")
        sys.exit(1)
    print("[OK] API is running and healthy")
    
    # Fetch all countries
    print("\nFetching all countries from API...")
    countries = client.get_all_countries()
    
    if not countries:
        print("[X] No countries retrieved from API")
        sys.exit(1)
    
    print(f"[OK] Retrieved {len(countries)} countries")
    
    # Create DataFrame
    print("\nCreating Pandas DataFrame...")
    df = pd.DataFrame(countries)
    
    # Reorder and rename columns
    df.columns = ['Country Name', 'Capital', 'Population', 'Area (sq km)']
    df = df[['Country Name', 'Capital', 'Population', 'Area (sq km)']]
    
    # Display DataFrame info
    display_dataframe_info(df)
    
    # Export to CSV
    print("\n" + "="*70)
    print("EXPORTING TO CSV")
    print("="*70)
    success = export_to_csv(countries, "exported_countries.csv")
    
    if success:
        # Display sample of CSV
        print("\nSample of exported CSV (first 5 rows):")
        csv_df = pd.read_csv("exported_countries.csv")
        print(csv_df.head())
        
        # Get API statistics
        print("\n" + "="*70)
        print("API STATISTICS")
        print("="*70)
        stats = client.get_statistics()
        if stats:
            print(f"\nTotal Countries: {stats['total_countries']}")
            print(f"Population:")
            print(f"  - Minimum: {stats['population']['minimum']:,}")
            print(f"  - Maximum: {stats['population']['maximum']:,}")
            print(f"  - Average: {stats['population']['average']:,.0f}")
            print(f"Area (sq km):")
            print(f"  - Minimum: {stats['area_sq_km']['minimum']:,.1f}")
            print(f"  - Maximum: {stats['area_sq_km']['maximum']:,.1f}")
            print(f"  - Average: {stats['area_sq_km']['average']:,.1f}")

        print("\n" + "="*70)
        print("CREATING SCATTER PLOT")
        print("="*70)
        create_scatter_plot(df)
        
        print("\n" + "="*70)
        print("[OK] PHASE 4 COMPLETE: CSV export successful")
        print("="*70)
    else:
        print("\n[X] CSV export failed")
        sys.exit(1)


if __name__ == '__main__':
    main()
