from fastapi import FastAPI, Query
from pydantic import BaseModel
from typing import List, Optional
import requests
from bs4 import BeautifulSoup
import csv
from fastapi.responses import StreamingResponse, JSONResponse
from io import StringIO

app = FastAPI()

class ScrapeRequest(BaseModel):
    url: str

class SearchRequest(BaseModel):
    query: str

# In-memory storage for scraped data (for demo purposes)
scraped_data = {}

@app.post("/scrape")
def scrape_url(request: ScrapeRequest):
    response = requests.get(request.url)
    soup = BeautifulSoup(response.text, 'html.parser')
    # Extract all text in <p> tags as a simple example
    data = [p.get_text(strip=True) for p in soup.find_all('p')]
    scraped_data[request.url] = data
    return {"message": "Data scraped successfully", "count": len(data)}

@app.get("/data")
def get_data(url: str):
    data = scraped_data.get(url)
    if not data:
        return JSONResponse(status_code=404, content={"error": "No data found for this URL. Please scrape first."})
    return {"data": data}

@app.post("/search")
def search_data(url: str, request: SearchRequest):
    data = scraped_data.get(url)
    if not data:
        return JSONResponse(status_code=404, content={"error": "No data found for this URL. Please scrape first."})
    results = [d for d in data if request.query.lower() in d.lower()]
    return {"results": results, "count": len(results)}

@app.get("/export")
def export_data(url: str, format: Optional[str] = Query("csv", enum=["csv", "json"])):
    data = scraped_data.get(url)
    if not data:
        return JSONResponse(status_code=404, content={"error": "No data found for this URL. Please scrape first."})
    if format == "csv":
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(["text"])
        for row in data:
            writer.writerow([row])
        output.seek(0)
        return StreamingResponse(output, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=data.csv"})
    else:
        return JSONResponse(content={"data": data})
