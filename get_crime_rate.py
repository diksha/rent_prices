import requests
import json
import re

def get_crime_data_free(address, api_key="aIxHH19wbd3f1i64GSbFRDOp7IsZcEf5ldg5FgQr"):
    """
    Fetch nearby crime statistics using FBI API (no geocoding needed).
    
    Args:
        address: Full address string (e.g., "123 Main St, Memphis, TN 38117")
        api_key: API key from api.data.gov (get one free at https://api.data.gov/signup/)
    
    Returns:
        Dictionary with crime statistics or error message
    """

    # Step 1: Extract state abbreviation from address
    # Try to find a 2-letter state code (e.g., "CA", "TN", "NY")
    state_abbrev_match = re.search(r'\b([A-Z]{2})\b(?:\s+\d{5})?', address)
    
    state_abbrev = None
    if state_abbrev_match:
        potential_state = state_abbrev_match.group(1)
        
        # List of valid state abbreviations
        valid_states = {
            'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
            'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
            'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
            'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
            'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY'
        }
        
        if potential_state in valid_states:
            state_abbrev = potential_state
    
    if not state_abbrev:
        return {"error": f"Could not extract state from address: {address}"}
    
    print(f"Querying FBI Crime Data for {state_abbrev}...")
    
    # Step 2: Query FBI Crime Data API for latest statewide statistics
    # Note: Parameter must be lowercase 'api_key' not 'API_KEY'
    fbi_url = f"https://api.usa.gov/crime/fbi/sapi/api/estimates/states/{state_abbrev}/2022?api_key={api_key}"
    
    try:
        fbi_resp = requests.get(fbi_url, timeout=10)
        
        # Debug: Print the full response
        print(f"Status Code: {fbi_resp.status_code}")
        print(f"Response Headers: {dict(fbi_resp.headers)}")
        print(f"Response Body: {fbi_resp.text[:500]}")
        
        if fbi_resp.status_code == 403:
            return {
                "error": "FBI API authentication failed",
                "message": "Get a free API key at: https://api.data.gov/signup/",
                "instructions": "Pass the API key as: get_crime_data_free(address, api_key='YOUR_KEY')",
                "response": fbi_resp.text
            }
        
        if fbi_resp.status_code != 200:
            return {
                "error": f"Failed to fetch FBI Crime Data (Status: {fbi_resp.status_code})",
                "details": fbi_resp.text[:500],
                "url": fbi_url
            }
        
        crime_data = fbi_resp.json().get('results', [{}])[0]
        
        if not crime_data:
            return {
                "error": "No crime data available",
                "state": state_abbrev
            }
            
    except requests.exceptions.Timeout:
        return {"error": "FBI API request timed out"}
    except Exception as e:
        return {"error": f"FBI API error: {str(e)}"}

    summary = {
        "address": address,
        "state": state_abbrev,
        "crime_statistics": crime_data
    }

    return summary

# Example usage:
result = get_crime_data_free("327 S Bernardo Ave, Sunnyvale, CA")
print(json.dumps(result, indent=2))
