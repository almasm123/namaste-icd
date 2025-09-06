from fastapi import FastAPI, HTTPException, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import pandas as pd
import json

app = FastAPI()
templates = Jinja2Templates(directory="templates")
mapping = pd.read_csv('namaste_icd11_mapping.csv')

# Root endpoint - Two-way Translation Interface
@app.get("/", response_class=HTMLResponse)
def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "result": None, "search_results": None})

# Search NAMASTE codes
@app.post("/search/", response_class=HTMLResponse)
def search_namaste(request: Request, search_term: str = Form(...)):
    # Search in NAMASTE codes, names, and descriptions
    search_results = mapping[
        (mapping['code_namaste'].str.contains(search_term, case=False, na=False)) |
        (mapping['name'].str.contains(search_term, case=False, na=False)) |
        (mapping['description_namaste'].str.contains(search_term, case=False, na=False))
    ]
    
    results_list = []
    for _, row in search_results.iterrows():
        results_list.append({
            'code': row['code_namaste'],
            'name': row['name'],
            'description': row['description_namaste']
        })
    
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "result": None, 
        "search_results": results_list
    })

# Translate NAMASTE to ICD-11
@app.post("/translate/", response_class=HTMLResponse)
def translate_namaste_to_icd(request: Request, namaste_code: str = Form(...)):
    row = mapping[mapping['code_namaste'] == namaste_code]
    result = None
    if not row.empty:
        result = {
            "namaste_code": row['code_namaste'].iloc[0],
            "namaste_display": f"{row['name'].iloc[0]} ({row['code_namaste'].iloc[0]})",
            "icd_code": row['code_icd'].iloc[0],
            "icd_display": row['name'].iloc[0],
            "icd_description": row['description_icd'].iloc[0]
        }
    
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "result": result, 
        "search_results": None
    })

# Translate ICD-11 to NAMASTE
@app.post("/translate-icd/", response_class=HTMLResponse)
def translate_icd_to_namaste(request: Request, icd_code: str = Form(...)):
    row = mapping[mapping['code_icd'] == icd_code]
    result = None
    if not row.empty:
        result = {
            "icd_code": row['code_icd'].iloc[0],
            "icd_display": f"{row['name'].iloc[0]} ({row['code_icd'].iloc[0]})",
            "namaste_code": row['code_namaste'].iloc[0],
            "namaste_display": row['name'].iloc[0],
            "namaste_description": row['description_namaste'].iloc[0]
        }
    
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "result": result, 
        "search_results": None
    })

# Advanced Search with filters
@app.post("/advanced-search/", response_class=HTMLResponse)
def advanced_search(request: Request, 
                   search_term: str = Form(""),
                   code_type: str = Form("all"),
                   condition_type: str = Form("all")):
    
    # Start with all data
    filtered_data = mapping.copy()
    
    # Filter by search term
    if search_term:
        filtered_data = filtered_data[
            (filtered_data['code_namaste'].str.contains(search_term, case=False, na=False)) |
            (filtered_data['code_icd'].str.contains(search_term, case=False, na=False)) |
            (filtered_data['name'].str.contains(search_term, case=False, na=False)) |
            (filtered_data['description_namaste'].str.contains(search_term, case=False, na=False)) |
            (filtered_data['description_icd'].str.contains(search_term, case=False, na=False))
        ]
    
    # Filter by code type
    if code_type == "namaste":
        filtered_data = filtered_data[filtered_data['code_namaste'].notna()]
    elif code_type == "icd":
        filtered_data = filtered_data[filtered_data['code_icd'].notna()]
    
    results_list = []
    for _, row in filtered_data.iterrows():
        results_list.append({
            'namaste_code': row['code_namaste'],
            'icd_code': row['code_icd'],
            'name': row['name'],
            'namaste_description': row['description_namaste'],
            'icd_description': row['description_icd']
        })
    
    return templates.TemplateResponse("index.html", {
        "request": request, 
        "result": None, 
        "search_results": results_list,
        "advanced_search": True
    })

# Export data
@app.get("/export/")
def export_data(format: str = "json"):
    if format == "csv":
        return mapping.to_csv(index=False)
    elif format == "json":
        return mapping.to_dict('records')
    else:
        raise HTTPException(status_code=400, detail="Invalid format. Use 'csv' or 'json'")

# Add new mapping
@app.post("/add-mapping/", response_class=HTMLResponse)
def add_mapping(request: Request,
                namaste_code: str = Form(...),
                namaste_name: str = Form(...),
                namaste_desc: str = Form(...),
                icd_code: str = Form(...),
                icd_desc: str = Form(...)):
    
    global mapping
    
    # Check if codes already exist
    if not mapping[mapping['code_namaste'] == namaste_code].empty:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "error": f"NAMASTE code {namaste_code} already exists!",
            "result": None,
            "search_results": None
        })
    
    if not mapping[mapping['code_icd'] == icd_code].empty:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "error": f"ICD-11 code {icd_code} already exists!",
            "result": None,
            "search_results": None
        })
    
    # Add new mapping
    new_row = {
        'code_namaste': namaste_code,
        'name': namaste_name,
        'description_namaste': namaste_desc,
        'code_icd': icd_code,
        'description_icd': icd_desc
    }
    
    mapping = pd.concat([mapping, pd.DataFrame([new_row])], ignore_index=True)
    mapping.to_csv('namaste_icd11_mapping.csv', index=False)
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "success": f"Successfully added mapping: {namaste_code} ↔ {icd_code}",
        "result": None,
        "search_results": None
    })

# Statistics endpoint
@app.get("/stats/")
def get_stats():
    total_mappings = len(mapping)
    namaste_codes = len(mapping[mapping['code_namaste'].notna()])
    icd_codes = len(mapping[mapping['code_icd'].notna()])
    
    return {
        "total_mappings": total_mappings,
        "namaste_codes": namaste_codes,
        "icd_codes": icd_codes,
        "match_rate": f"{(total_mappings / max(namaste_codes, icd_codes) * 100):.1f}%"
    }

# API Endpoints
@app.get("/mapping/")
def get_all_mappings():
    return mapping.to_dict('records')

@app.get("/mapping/{code}")
def get_mapping(code: str):
    # Try NAMASTE code first
    row = mapping[mapping['code_namaste'] == code]
    if not row.empty:
        return row.to_dict('records')
    
    # Try ICD-11 code
    row = mapping[mapping['code_icd'] == code]
    if not row.empty:
        return row.to_dict('records')
    
    raise HTTPException(status_code=404, detail="Code not found")

@app.post("/problem/")
def add_problem(namaste_code: str, icd_code: str):
    nrow = mapping[mapping['code_namaste'] == namaste_code]
    irow = mapping[mapping['code_icd'] == icd_code]
    if nrow.empty or irow.empty:
        raise HTTPException(status_code=404, detail="Invalid codes")
    new_entry = {
        "namaste_code": namaste_code,
        "namaste_name": nrow["name"].iloc[0],
        "icd_code": icd_code,
        "icd_name": irow["name"].iloc[0]
    }
    return {"added": new_entry}
