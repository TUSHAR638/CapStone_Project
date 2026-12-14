"""
Phase 3: FastAPI Microservice with REST Endpoints
Provides REST API for country data operations
"""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
from database_manager import CountryDatabaseManager

# Initialize FastAPI app and database manager
app = FastAPI(
    title="Country Data API",
    description="REST API for country information",
    version="1.0.0"
)
from pathlib import Path

db = CountryDatabaseManager(str(Path(__file__).resolve().parent / 'countries.db'))


# Pydantic models for request/response
class CountryCreate(BaseModel):
    country_name: str
    capital: str
    population: int
    area: float


class CountryUpdate(BaseModel):
    capital: Optional[str] = None
    population: Optional[int] = None
    area: Optional[float] = None


class CountryResponse(BaseModel):
    country_name: str
    capital: str
    population: int
    area: float


# Root endpoint
@app.get("/", tags=["Root"])
def read_root():
    """Welcome message and API information."""
    return {
        "message": "Welcome to Country Data API",
        "version": "1.0.0",
        "endpoints": {
            "get_all_countries": "GET /countries",
            "get_country": "GET /countries/{country_name}",
            "create_country": "POST /countries",
            "update_country": "PUT /countries/{country_name}",
            "delete_country": "DELETE /countries/{country_name}",
            "get_statistics": "GET /statistics",
            "health_check": "GET /health"
        }
    }


# Health check endpoint
@app.get("/health", tags=["Health"])
def health_check():
    """Check API health status."""
    return {
        "status": "healthy",
        "database_records": db.count()
    }


# GET all countries
@app.get("/countries", response_model=List[CountryResponse], tags=["Countries"])
def get_all_countries():
    """
    Retrieve all countries from the database.
    
    Returns:
        List of all countries with their data
    """
    countries = db.read_all()
    if not countries:
        raise HTTPException(status_code=404, detail="No countries found in database")
    return countries


# GET specific country by name
@app.get("/countries/{country_name}", response_model=CountryResponse, tags=["Countries"])
def get_country(country_name: str):
    """
    Retrieve a specific country by name.
    
    Args:
        country_name: Name of the country to retrieve
    
    Returns:
        Country data with capital, population, and area
    """
    country = db.read_by_name(country_name)
    if not country:
        raise HTTPException(
            status_code=404,
            detail=f"Country '{country_name}' not found"
        )
    return country


# POST create new country
@app.post("/countries", response_model=dict, status_code=status.HTTP_201_CREATED, tags=["Countries"])
def create_country(country: CountryCreate):
    """
    Create a new country record.
    
    Args:
        country: Country data to create
    
    Returns:
        Success message with created country
    """
    # Check if country already exists
    existing = db.read_by_name(country.country_name)
    if existing:
        raise HTTPException(
            status_code=409,
            detail=f"Country '{country.country_name}' already exists"
        )
    
    country_data = {
        'country_name': country.country_name,
        'capital': country.capital,
        'population': country.population,
        'area': country.area
    }
    
    if db.insert(country_data):
        return {
            "message": "Country created successfully",
            "country": country_data
        }
    else:
        raise HTTPException(
            status_code=500,
            detail="Failed to create country"
        )


# PUT update country
@app.put("/countries/{country_name}", response_model=dict, tags=["Countries"])
def update_country(country_name: str, country: CountryUpdate):
    """
    Update an existing country's information.
    
    Args:
        country_name: Name of the country to update
        country: Updated country data
    
    Returns:
        Updated country data
    """
    # Check if country exists
    existing = db.read_by_name(country_name)
    if not existing:
        raise HTTPException(
            status_code=404,
            detail=f"Country '{country_name}' not found"
        )
    
    # Prepare update data with existing values as defaults
    update_data = {
        'capital': existing['capital'] if country.capital is None else country.capital,
        'population': existing['population'] if country.population is None else country.population,
        'area': existing['area'] if country.area is None else country.area
    }
    
    if db.update(country_name, update_data):
        updated_country = db.read_by_name(country_name)
        return {
            "message": "Country updated successfully",
            "country": updated_country
        }
    else:
        raise HTTPException(
            status_code=500,
            detail="Failed to update country"
        )


# DELETE country
@app.delete("/countries/{country_name}", response_model=dict, tags=["Countries"])
def delete_country(country_name: str):
    """
    Delete a country record.
    
    Args:
        country_name: Name of the country to delete
    
    Returns:
        Deletion confirmation message
    """
    existing = db.read_by_name(country_name)
    if not existing:
        raise HTTPException(
            status_code=404,
            detail=f"Country '{country_name}' not found"
        )
    
    if db.delete(country_name):
        return {
            "message": f"Country '{country_name}' deleted successfully"
        }
    else:
        raise HTTPException(
            status_code=500,
            detail="Failed to delete country"
        )


# GET statistics
@app.get("/statistics", tags=["Statistics"])
def get_statistics():
    """
    Get statistics about countries in the database.
    
    Returns:
        Statistics including total count, population stats, and area stats
    """
    stats = db.get_statistics()
    if not stats:
        raise HTTPException(
            status_code=404,
            detail="No statistics available"
        )
    return {
        "total_countries": stats['total'],
        "population": {
            "minimum": stats['min_population'],
            "maximum": stats['max_population'],
            "average": round(stats['avg_population'], 2)
        },
        "area_sq_km": {
            "minimum": stats['min_area'],
            "maximum": stats['max_area'],
            "average": round(stats['avg_area'], 2)
        }
    }


if __name__ == '__main__':
    import uvicorn
    print("Starting FastAPI server on http://127.0.0.1:8001")
    print("API documentation available at http://127.0.0.1:8001/docs")
    uvicorn.run(app, host='127.0.0.1', port=8001)
