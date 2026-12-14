"""
Phase 2: SQLite Database Manager with OOP CRUD Operations
Database: countries.db
Primary Key: Country Name (string, non-auto-increment)
"""

import sqlite3
from typing import List, Dict, Optional, Any
from pathlib import Path


class CountryDatabaseManager:
    """
    OOP class to manage SQLite database operations for country data.
    Uses Country Name as primary key.
    """
    
    def __init__(self, db_path: str = 'countries.db'):
        """
        Initialize database manager and create table if not exists.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = str(Path(db_path).resolve())
        self.create_table()
    
    def create_table(self):
        """Create the countries table if it doesn't exist."""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS countries (
                    country_name TEXT PRIMARY KEY,
                    capital TEXT NOT NULL,
                    population INTEGER NOT NULL,
                    area REAL NOT NULL
                )
            ''')
            
            conn.commit()
            conn.close()
            print(f"Database table 'countries' ready at {self.db_path}")
        except sqlite3.Error as e:
            print(f"Database error: {e}")
    
    def insert(self, country_data: Dict[str, Any]) -> bool:
        """
        Insert a single country record.
        
        Args:
            country_data: Dictionary with keys: country_name, capital, population, area
        
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO countries (country_name, capital, population, area)
                VALUES (?, ?, ?, ?)
            ''', (
                country_data['country_name'],
                country_data['capital'],
                country_data['population'],
                country_data['area']
            ))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            print(f"Error: Country '{country_data['country_name']}' already exists")
            return False
        except sqlite3.Error as e:
            print(f"Database error during insert: {e}")
            return False
    
    def insert_many(self, countries_list: List[Dict[str, Any]]) -> int:
        """
        Insert multiple country records.
        
        Args:
            countries_list: List of country dictionaries
        
        Returns:
            Number of records successfully inserted
        """
        inserted = 0
        for country in countries_list:
            if self.insert(country):
                inserted += 1
        return inserted
    
    def read_all(self) -> List[Dict[str, Any]]:
        """
        Retrieve all countries from database.
        
        Returns:
            List of dictionaries containing country data
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM countries ORDER BY country_name')
            rows = cursor.fetchall()
            
            conn.close()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            print(f"Database error during read: {e}")
            return []
    
    def read_by_name(self, country_name: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a specific country by name.
        
        Args:
            country_name: Name of the country
        
        Returns:
            Dictionary containing country data or None if not found
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM countries WHERE country_name = ?', (country_name,))
            row = cursor.fetchone()
            
            conn.close()
            return dict(row) if row else None
        except sqlite3.Error as e:
            print(f"Database error during read: {e}")
            return None
    
    def update(self, country_name: str, country_data: Dict[str, Any]) -> bool:
        """
        Update an existing country record.
        
        Args:
            country_name: Name of the country to update
            country_data: Dictionary with updated values (capital, population, area)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE countries
                SET capital = ?, population = ?, area = ?
                WHERE country_name = ?
            ''', (
                country_data.get('capital'),
                country_data.get('population'),
                country_data.get('area'),
                country_name
            ))
            
            conn.commit()
            affected = cursor.rowcount
            conn.close()
            
            return affected > 0
        except sqlite3.Error as e:
            print(f"Database error during update: {e}")
            return False
    
    def delete(self, country_name: str) -> bool:
        """
        Delete a country record by name.
        
        Args:
            country_name: Name of the country to delete
        
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM countries WHERE country_name = ?', (country_name,))
            
            conn.commit()
            affected = cursor.rowcount
            conn.close()
            
            return affected > 0
        except sqlite3.Error as e:
            print(f"Database error during delete: {e}")
            return False
    
    def delete_all(self) -> bool:
        """
        Delete all countries from the database.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('DELETE FROM countries')
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.Error as e:
            print(f"Database error during delete_all: {e}")
            return False
    
    def count(self) -> int:
        """
        Get the total number of countries in database.
        
        Returns:
            Number of countries
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) FROM countries')
            count = cursor.fetchone()[0]
            
            conn.close()
            return count
        except sqlite3.Error as e:
            print(f"Database error during count: {e}")
            return 0
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about the countries in database.
        
        Returns:
            Dictionary with min/max/avg population and area
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT
                    COUNT(*) as total,
                    MIN(population) as min_population,
                    MAX(population) as max_population,
                    AVG(population) as avg_population,
                    MIN(area) as min_area,
                    MAX(area) as max_area,
                    AVG(area) as avg_area
                FROM countries
            ''')
            
            result = cursor.fetchone()
            conn.close()
            
            if result[0] > 0:
                return {
                    'total': result[0],
                    'min_population': result[1],
                    'max_population': result[2],
                    'avg_population': result[3],
                    'min_area': result[4],
                    'max_area': result[5],
                    'avg_area': result[6]
                }
            return {}
        except sqlite3.Error as e:
            print(f"Database error during statistics: {e}")
            return {}


if __name__ == '__main__':
    # Test the database manager
    from scraper import scrape_countries
    
    db = CountryDatabaseManager('countries.db')
    
    # Clear existing data for fresh test
    db.delete_all()
    
    # Scrape and insert data
    print("Scraping countries...")
    countries = scrape_countries(20)
    
    print(f"Inserting {len(countries)} countries into database...")
    inserted = db.insert_many(countries)
    print(f"Successfully inserted {inserted} countries\n")
    
    # Test CRUD operations
    print("="*70)
    print("DATABASE OPERATIONS TEST")
    print("="*70)
    
    # Read all
    print(f"\nTotal countries in database: {db.count()}")
    
    # Read specific country
    country = db.read_by_name('Belgium')
    if country:
        print(f"\nCountry lookup for 'Belgium':")
        print(f"  Capital: {country['capital']}")
        print(f"  Population: {country['population']:,}")
        print(f"  Area: {country['area']:,.1f} sq km")
    
    # Update test
    print(f"\nUpdating Belgium's population to 11,000,000...")
    db.update('Belgium', {'capital': 'Brussels', 'population': 11000000, 'area': 30510.0})
    updated_country = db.read_by_name('Belgium')
    if updated_country:
        print(f"  Updated Population: {updated_country['population']:,}")
    
    # Statistics
    stats = db.get_statistics()
    print(f"\nDatabase Statistics:")
    print(f"  Total Countries: {stats['total']}")
    print(f"  Avg Population: {stats['avg_population']:,.0f}")
    print(f"  Avg Area: {stats['avg_area']:,.1f} sq km")
    
    print("\n" + "="*70)
