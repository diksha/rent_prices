"""
Zillow Property Scraper with Investment Analysis

This script scrapes Zillow property listings and saves detailed information to CSV
with comprehensive financial calculations for investment analysis.

CSV Output Columns:
- address: Property street address
- zipcode: Property zipcode (extracted from address)
- link: Full URL to property page
- price: Listing price (from search results)
- beds: Number of bedrooms
- baths: Number of bathrooms
- sqft: Total livable area in square feet
- lot_size: Total lot size in square feet
- property_type: Type of property (e.g., SINGLE_FAMILY, TOWNHOUSE, CONDO)
- zestimate: Zillow's estimated home value (None if unavailable)
- rent_zestimate: Zillow's estimated monthly rent (-1 if not available)
- hoa: Monthly HOA/association fee (0 if not specified)
- net_monthly: Monthly rent minus HOA fees (None if rent unavailable)
- ratio: Monthly return as % of price (None if rent unavailable)

Financial Analysis Columns:
- downpayment: Initial downpayment amount
- loan_amount: Amount financed
- mortgage_annual: Annual mortgage payment (P&I)
- property_tax_annual: Annual property tax
- insurance_annual: Annual insurance cost
- repairs_annual: Annual repairs budget
- property_mgmt_annual: Annual property management cost
- closing_costs: One-time closing costs
- rehab_costs: One-time rehab costs
- total_annual_costs: Sum of all annual costs
- annual_rental_income: Gross annual rental income
- annual_cash_flow: Net annual cash flow
- total_initial_investment: Downpayment + closing costs + rehab
- cash_on_cash_return: Annual cash flow / Total initial investment (%)
- roi_percent: Return on investment percentage

Output file: zillow_properties.csv
"""

from scrapfly import ScrapflyClient, ScrapeConfig
from parsel import Selector
import pandas as pd
import os
import json
import urllib.parse
import logging
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============================================
# LOGGING SETUP
# ============================================
# Create timestamped logfile name
log_filename = f"scraper_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filename),  # Write to file
        logging.StreamHandler()  # Also display on console
    ]
)
logger = logging.getLogger(__name__)

# ============================================
# INVESTMENT PARAMETERS (EDIT THESE)
# ============================================
DOWNPAYMENT_PERCENT = 25.0      # % of purchase price
MORTGAGE_RATE_PERCENT = 7.0     # Annual interest rate
MORTGAGE_YEARS = 30             # Loan term in years
PROPERTY_TAX_PERCENT = 1.5      # % of purchase price annually
CLOSING_COST_PERCENT = 3.0      # % of purchase price (one-time)
REHAB_COST_FIXED = 15000        # Fixed dollar amount for rehab
INSURANCE_PERCENT = 0.8         # % of purchase price annually
PROPERTY_MGMT_PERCENT = 8.0     # % of gross rental income
REPAIRS_PERCENT = 1.0           # % of purchase price annually
# ============================================

# Initialize the Scrapfly client (get your API key from scrapfly.io)
SCRAPFLY_API_KEY = os.getenv('SCRAPFLY_API_KEY')
if not SCRAPFLY_API_KEY:
    raise ValueError(
        "SCRAPFLY_API_KEY not found in environment variables.\n"
        "Please create a .env file with: SCRAPFLY_API_KEY=your_api_key_here\n"
        "See .env.example for reference."
    )
scrapfly = ScrapflyClient(key=SCRAPFLY_API_KEY)


def calculate_mortgage_payment(principal, annual_rate, years):
    """
    Calculate monthly mortgage payment using amortization formula.
    
    Args:
        principal: Loan amount
        annual_rate: Annual interest rate (as percentage, e.g., 7.0 for 7%)
        years: Loan term in years
    
    Returns:
        Monthly payment amount
    """
    if annual_rate == 0:
        return principal / (years * 12)
    
    monthly_rate = (annual_rate / 100) / 12
    num_payments = years * 12
    
    # Mortgage payment formula: M = P * [r(1+r)^n] / [(1+r)^n - 1]
    payment = principal * (monthly_rate * (1 + monthly_rate)**num_payments) / \
              ((1 + monthly_rate)**num_payments - 1)
    
    return payment


def calculate_investment_metrics(price, monthly_rent, hoa):
    """
    Calculate comprehensive investment metrics for a property.
    
    Args:
        price: Purchase price
        monthly_rent: Monthly rental income
        hoa: Monthly HOA fee
    
    Returns:
        Dictionary with all calculated metrics
    """
    if monthly_rent <= 0 or price <= 0:
        return None
    
    # Calculate loan details
    downpayment = price * (DOWNPAYMENT_PERCENT / 100)
    loan_amount = price - downpayment
    
    # Calculate monthly mortgage payment
    monthly_mortgage = calculate_mortgage_payment(loan_amount, MORTGAGE_RATE_PERCENT, MORTGAGE_YEARS)
    mortgage_annual = monthly_mortgage * 12
    
    # Calculate annual costs
    property_tax_annual = price * (PROPERTY_TAX_PERCENT / 100)
    insurance_annual = price * (INSURANCE_PERCENT / 100)
    repairs_annual = price * (REPAIRS_PERCENT / 100)
    
    # Calculate gross annual rental income
    annual_rental_income = monthly_rent * 12
    
    # Property management is % of rental income
    property_mgmt_annual = annual_rental_income * (PROPERTY_MGMT_PERCENT / 100)
    
    # HOA is already monthly, convert to annual
    hoa_annual = hoa * 12
    
    # Total annual operating costs
    total_annual_costs = (mortgage_annual + property_tax_annual + insurance_annual + 
                         repairs_annual + property_mgmt_annual + hoa_annual)
    
    # Calculate cash flow
    annual_cash_flow = annual_rental_income - total_annual_costs
    
    # Calculate one-time costs
    closing_costs = price * (CLOSING_COST_PERCENT / 100)
    rehab_costs = REHAB_COST_FIXED
    
    # Total initial investment
    total_initial_investment = downpayment + closing_costs + rehab_costs
    
    # Calculate ROI metrics
    if total_initial_investment > 0:
        cash_on_cash_return = (annual_cash_flow / total_initial_investment) * 100
        roi_percent = cash_on_cash_return  # For year 1, these are the same
    else:
        cash_on_cash_return = 0
        roi_percent = 0
    
    return {
        'downpayment': round(downpayment, 2),
        'loan_amount': round(loan_amount, 2),
        'mortgage_annual': round(mortgage_annual, 2),
        'property_tax_annual': round(property_tax_annual, 2),
        'insurance_annual': round(insurance_annual, 2),
        'repairs_annual': round(repairs_annual, 2),
        'property_mgmt_annual': round(property_mgmt_annual, 2),
        'hoa_annual': round(hoa_annual, 2),
        'closing_costs': round(closing_costs, 2),
        'rehab_costs': round(rehab_costs, 2),
        'total_annual_costs': round(total_annual_costs, 2),
        'annual_rental_income': round(annual_rental_income, 2),
        'annual_cash_flow': round(annual_cash_flow, 2),
        'total_initial_investment': round(total_initial_investment, 2),
        'cash_on_cash_return': round(cash_on_cash_return, 2),
        'roi_percent': round(roi_percent, 2)
    }

# Scrapfly API credit costs:
# - Basic request: 1 credit
# - asp=True (anti-scraping protection): +5-10 credits
# - render_js=True (JavaScript rendering): +5 credits
# Current config uses: asp=True, render_js=False (~6-11 credits per request)
# If you get blocked, try adding render_js=True back

# Scrape search results from Zillow with optional filters
def scrape_zillow(city, state_code, zipcode=None,
                  price_min=None, price_max=None, 
                  beds_min=None, beds_max=None,
                  baths_min=None, baths_max=None,
                  exclude_types=None,
                  csv_filename="zillow_properties.csv"):
    """
    Scrape Zillow search results with optional filters
    
    Args:
        city: City name (e.g., "Memphis") - required
        state_code: State code (e.g., "TN") - required
        zipcode: Zipcode (e.g., "38117") - optional, narrows search to specific zipcode
        price_min: Minimum price (e.g., 0)
        price_max: Maximum price (e.g., 200000)
        beds_min: Minimum bedrooms (e.g., 2)
        beds_max: Maximum bedrooms (optional)
        baths_min: Minimum bathrooms (e.g., 1.5)
        baths_max: Maximum bathrooms (optional)
        exclude_types: List of property types to exclude
                      Options: 'tow' (townhouse), 'mf' (multifamily), 'con' (condo),
                              'land', 'apa' (apartment), 'manu' (manufactured), 'apco' (apt coop)
    
    Returns:
        DataFrame with columns:
        - address: Property address
        - link: URL to property page
        - price: Listing price
        - zestimate: Zillow's estimated home value (None if not available)
        - rent_zestimate: Zillow's estimated monthly rent (-1 if not available)
        - hoa: Monthly HOA fee (0 if not available)
        - net_monthly: Monthly rent minus HOA (None if rent not available)
        - ratio: Monthly return percentage (None if rent not available)
    """
    # Build filter state
    filter_state = {}
    
    if price_min is not None or price_max is not None:
        filter_state["price"] = {}
        if price_min is not None:
            filter_state["price"]["min"] = price_min
        if price_max is not None:
            filter_state["price"]["max"] = price_max
    
    if beds_min is not None or beds_max is not None:
        filter_state["beds"] = {}
        if beds_min is not None:
            filter_state["beds"]["min"] = beds_min
        if beds_max is not None:
            filter_state["beds"]["max"] = beds_max
    
    if baths_min is not None or baths_max is not None:
        filter_state["baths"] = {}
        if baths_min is not None:
            filter_state["baths"]["min"] = baths_min
        if baths_max is not None:
            filter_state["baths"]["max"] = baths_max
    
    # Add property type exclusions
    if exclude_types:
        for prop_type in exclude_types:
            filter_state[prop_type] = {"value": False}
    
    # Build URL based on location input
    # Zillow format: city-state-zipcode or just city-state
    if zipcode:
        location = f"{city}-{state_code}-{zipcode}"
        cache_prefix = f"zillow_{city}_{state_code}_{zipcode}"
    else:
        location = f"{city}-{state_code}"
        cache_prefix = f"zillow_{city}_{state_code}"
    
    # Build URL
    if filter_state:
        search_query = {
            "filterState": filter_state,
            "isListVisible": True
        }
        encoded = urllib.parse.quote(json.dumps(search_query))
        url = f"https://www.zillow.com/{location}/houses/?searchQueryState={encoded}"
        cache_file = f"{cache_prefix}_filtered.html"
    else:
        url = f"https://www.zillow.com/homes/for_sale/{location}/"
        cache_file = f"{cache_prefix}.html"
    
    logger.info(f"Generated URL: {url}")
    
    # Check if cached file exists
    if os.path.exists(cache_file):
        logger.info(f"Reading from cached file: {cache_file}")
        with open(cache_file, 'r', encoding='utf-8') as f:
            html_content = f.read()
        selector = Selector(text=html_content)
    else:
        logger.info(f"Fetching from API and saving to: {cache_file}")
        # Try with minimal settings first - costs fewer API credits
        # asp=True costs 5-10 credits, render_js=True costs 5 credits
        # Basic request costs only 1 credit
        response = scrapfly.scrape(ScrapeConfig(url=url, asp=True, render_js=False))
        
        # Save response to file
        with open(cache_file, 'w', encoding='utf-8') as f:
            f.write(response.content)
        
        selector = response.selector
    
    props = []
    
    # Initialize CSV file (clear existing file if it exists)
    if os.path.exists(csv_filename):
        os.remove(csv_filename)
        logger.info(f"Cleared existing {csv_filename}")
    
    # Get all property cards
    property_cards = selector.css('article')
    total_houses_found = len(property_cards)
    logger.info("=" * 80)
    logger.info(f"Found {total_houses_found} properties in search results")
    logger.info("=" * 80)
    
    for idx, card in enumerate(property_cards, 1):
        price = card.css('span[data-test="property-card-price"]::text').get()
        address = card.css('address::text').get()
        
        # Get the property link
        property_link = card.css('a[data-test="property-card-link"]::attr(href)').get()
        
        if not property_link:
            continue
            
        # Make sure it's a full URL
        if property_link.startswith('/'):
            property_link = f"https://www.zillow.com{property_link}"
        
        logger.info(f"[{idx}/{total_houses_found}] Processing property: {address}")
        logger.info(f"  Price: {price}")
        logger.info(f"  URL: {property_link}")
        
        if price:
            try:
                # Scrape the individual property page
                property_cache_file = f"zillow_property_{property_link.split('/')[-2]}.html"
                
                if os.path.exists(property_cache_file):
                    logger.info(f"Reading property from cache: {property_cache_file}")
                    with open(property_cache_file, 'r', encoding='utf-8') as f:
                        property_html = f.read()
                    property_selector = Selector(text=property_html)
                else:
                    logger.info(f"Fetching property page from API...")
                    # Property pages need JS rendering for rent data to load properly
                    # rendering_wait gives JavaScript time to execute and load dynamic content
                    property_response = scrapfly.scrape(ScrapeConfig(
                        url=property_link, 
                        asp=True, 
                        render_js=True,
                        rendering_wait=10000  # Wait 5 seconds for JS to load
                    ))
                    
                    with open(property_cache_file, 'w', encoding='utf-8') as f:
                        f.write(property_response.content)
                    
                    property_selector = property_response.selector
                
                # Extract Zestimate (home value estimate)
                zestimate_text = property_selector.css('p[data-testid="primary-zestimate"]::text').get()
                zestimate = None
                if zestimate_text:
                    try:
                        zestimate = int(zestimate_text.replace('$','').replace(',',''))
                    except ValueError:
                        zestimate = None
                
                # Extract rent estimate
                rent_text = property_selector.css('p[data-testid="rent-zestimate"]::text').get()
                
                # Extract HOA fee - try multiple methods
                hoa = None
                
                # Method 1: Try to extract from URL parameter
                hoa_match = property_selector.re_first(r'monthlyHOAFee=(\d+)')
                if hoa_match:
                    hoa = int(hoa_match)
                
                # Method 2: Try regex in page content
                if hoa is None:
                    hoa_json = property_selector.re_first(r'"monthlyHoaFee["\']:\s*(\d+)')
                    if hoa_json:
                        hoa = int(hoa_json)
                
                # Default to 0 if not found
                if hoa is None:
                    hoa = 0
                
                # Extract property details (beds, baths, sqft, lot size, property type)
                beds = None
                baths = None
                sqft = None
                lot_size = None
                property_type = None
                
                # Try to extract from structured data in the page
                # Method 1: Look for beds/baths in common patterns
                beds_match = property_selector.re_first(r'"bedrooms?"\s*:\s*(\d+)')
                if beds_match:
                    beds = int(beds_match)
                
                baths_match = property_selector.re_first(r'"bathrooms?"\s*:\s*(\d+\.?\d*)')
                if baths_match:
                    baths = float(baths_match)
                
                # Method 2: Look for property facts
                # Extract from data-testid or common selectors
                fact_spans = property_selector.css('span[data-testid*="bed"]::text, span[data-testid*="bath"]::text').getall()
                
                # Try regex patterns for beds/baths in text
                page_text = property_selector.xpath('//text()').getall()
                for text in page_text:
                    if not beds and 'bd' in text.lower():
                        bd_match = property_selector.re_first(r'(\d+)\s*bd')
                        if bd_match:
                            beds = int(bd_match)
                    if not baths and 'ba' in text.lower():
                        ba_match = property_selector.re_first(r'(\d+\.?\d*)\s*ba')
                        if ba_match:
                            baths = float(ba_match)
                
                # Extract square footage (living area)
                sqft_match = property_selector.re_first(r'"livingArea"\s*:\s*(\d+)')
                if sqft_match:
                    sqft = int(sqft_match)
                else:
                    # Try alternative patterns
                    sqft_match2 = property_selector.re_first(r'(\d+[\d,]*)\s*sqft')
                    if sqft_match2:
                        sqft = int(sqft_match2.replace(',', ''))
                
                # Extract lot size
                lot_match = property_selector.re_first(r'"lotSize"\s*:\s*(\d+)')
                if lot_match:
                    lot_size = int(lot_match)
                else:
                    # Try to find lot size in text (could be in sqft or acres)
                    lot_match2 = property_selector.re_first(r'(\d+[\d,]*)\s*sqft\s*lot')
                    if lot_match2:
                        lot_size = int(lot_match2.replace(',', ''))
                    else:
                        # Check for acres
                        acre_match = property_selector.re_first(r'([\d.]+)\s*acre')
                        if acre_match:
                            # Convert acres to sqft (1 acre = 43,560 sqft)
                            lot_size = int(float(acre_match) * 43560)
                
                # Extract property type
                type_match = property_selector.re_first(r'"homeType"\s*:\s*"([^"]+)"')
                if type_match:
                    property_type = type_match
                else:
                    # Try alternative extraction
                    type_match2 = property_selector.css('span[data-testid="home-type"]::text').get()
                    if type_match2:
                        property_type = type_match2.strip()
                
                logger.info(f"Found - Zestimate: ${zestimate if zestimate else 'N/A'}, Rent: {rent_text if rent_text else 'N/A'}, HOA: ${hoa}/mo")
                logger.info(f"Details - Beds: {beds if beds else 'N/A'}, Baths: {baths if baths else 'N/A'}, Sqft: {sqft if sqft else 'N/A'}, Lot: {lot_size if lot_size else 'N/A'} sqft, Type: {property_type if property_type else 'N/A'}")
                
                # Parse price (always available from search results)
                p = int(price.replace('$','').replace(',',''))
                
                # Parse rent - set to -1 if not available
                if rent_text:
                    try:
                        r = int(rent_text.replace('$','').replace(',','').replace('/mo',''))
                    except ValueError:
                        r = -1
                else:
                    r = -1
                
                # Calculate ratio only if rent is available
                if r > 0:
                    net_monthly = r - hoa
                    ratio = (net_monthly * 100) / p
                else:
                    net_monthly = None
                    ratio = None
                
                logger.info(f"Parsed: Price={p}, Zestimate={zestimate}, Rent={r}, HOA={hoa}")
                if ratio:
                    logger.info(f"Monthly return: {ratio:.3f}%")
                
                # Calculate investment metrics
                investment_metrics = calculate_investment_metrics(p, r if r > 0 else 0, hoa)
                
                # Extract zipcode from address (format: "Street, City, ST 12345")
                property_zipcode = None
                if address:
                    address_parts = address.split()
                    # Zipcode is usually the last part of the address
                    if len(address_parts) > 0:
                        potential_zip = address_parts[-1].strip()
                        # Check if it's a 5-digit zipcode
                        if potential_zip.isdigit() and len(potential_zip) == 5:
                            property_zipcode = potential_zip
                
                # Build property dictionary with basic info
                prop_dict = {
                    'address': address,
                    'zipcode': property_zipcode,
                    'link': property_link,
                    'price': p,
                    'beds': beds,
                    'baths': baths,
                    'sqft': sqft,
                    'lot_size': lot_size,
                    'property_type': property_type,
                    'zestimate': zestimate,
                    'rent_zestimate': r,
                    'hoa': hoa,
                    'net_monthly': net_monthly,
                    'ratio': ratio
                }
                
                # Add investment metrics if available
                if investment_metrics:
                    prop_dict.update(investment_metrics)
                    logger.info(f"Investment Analysis:")
                    logger.info(f"  - Annual Cash Flow: ${investment_metrics['annual_cash_flow']:,.2f}")
                    logger.info(f"  - Cash-on-Cash Return: {investment_metrics['cash_on_cash_return']:.2f}%")
                    logger.info(f"  - Total Initial Investment: ${investment_metrics['total_initial_investment']:,.2f}")
                else:
                    # Add None values for missing metrics
                    prop_dict.update({
                        'downpayment': None,
                        'loan_amount': None,
                        'mortgage_annual': None,
                        'property_tax_annual': None,
                        'insurance_annual': None,
                        'repairs_annual': None,
                        'property_mgmt_annual': None,
                        'hoa_annual': None,
                        'closing_costs': None,
                        'rehab_costs': None,
                        'total_annual_costs': None,
                        'annual_rental_income': None,
                        'annual_cash_flow': None,
                        'total_initial_investment': None,
                        'cash_on_cash_return': None,
                        'roi_percent': None
                    })
                
                props.append(prop_dict)
                
                # Immediately save this property to CSV
                prop_df = pd.DataFrame([prop_dict])
                if len(props) == 1:
                    # First property - write with header
                    prop_df.to_csv(csv_filename, mode='w', index=False)
                    logger.info(f"✓ Saved to {csv_filename} (1 property)")
                else:
                    # Subsequent properties - append without header
                    prop_df.to_csv(csv_filename, mode='a', index=False, header=False)
                    logger.info(f"✓ Appended to {csv_filename} ({len(props)} properties total)")
                    
            except ValueError as e:
                logger.error(f"Value error parsing property data: {e}")
                continue
            except Exception as e:
                logger.error(f"Error scraping property: {e}")
                import traceback
                traceback.print_exc()
                continue
                
    df = pd.DataFrame(props)
    return df

# ============================================
# USER INPUT - Get Search Parameters
# ============================================
print("\n" + "="*80)
print("ZILLOW PROPERTY SCRAPER - INVESTMENT ANALYSIS")
print("="*80)
print(f"Log file: {log_filename}")
print("="*80)
print("\nEnter your search criteria:")
print("-" * 80)

# Get location
city = input("City (e.g., Apex): ").strip()
if not city:
    print("Error: City is required.")
    exit()

state_code = input("State code (e.g., NC, TN, CA): ").strip().upper()
if not state_code:
    print("Error: State code is required.")
    exit()

zipcode_input = input("Zipcode (optional, press Enter to skip): ").strip()
zipcode = zipcode_input if zipcode_input else None

# Get price range
print("\nPrice Range:")
price_min_input = input("  Minimum price (e.g., 250000): ").strip()
price_min = int(price_min_input) if price_min_input else None

price_max_input = input("  Maximum price (e.g., 350000): ").strip()
price_max = int(price_max_input) if price_max_input else None

# Get bedroom/bathroom requirements
print("\nProperty Requirements:")
beds_min_input = input("  Minimum bedrooms (e.g., 2): ").strip()
beds_min = int(beds_min_input) if beds_min_input else None

baths_min_input = input("  Minimum bathrooms (e.g., 2): ").strip()
baths_min = float(baths_min_input) if baths_min_input else None

# Get property types to include
print("\nProperty Types to Include:")
include_single_family = input("  Include Single Family Homes? (y/n) [y]: ").strip().lower() or 'y'
include_townhouses = input("  Include Townhouses? (y/n) [y]: ").strip().lower() or 'y'

# Always exclude these types
include_condos = 'n'
include_multifamily = 'n'
include_land = 'n'
include_apartments = 'n'
include_manufactured = 'n'
include_apco = 'n'

# Build exclusion list based on what user DOESN'T want
exclude_types = []
if include_townhouses != 'y':
    exclude_types.append('tow')
# Always exclude these
exclude_types.extend(['con', 'mf', 'land', 'apa', 'manu', 'apco'])

# Display summary
print("\n" + "="*80)
print("SEARCH SUMMARY")
print("="*80)
print(f"Location: {city}, {state_code}" + (f" {zipcode}" if zipcode else " (all zipcodes)"))
if price_min or price_max:
    price_range = f"${price_min:,}" if price_min else "Any"
    price_range += f" - ${price_max:,}" if price_max else " - Any"
    print(f"Price Range: {price_range}")
else:
    print("Price Range: Any")
print(f"Bedrooms: {beds_min}+" if beds_min else "Bedrooms: Any")
print(f"Bathrooms: {baths_min}+" if baths_min else "Bathrooms: Any")

# Display included property types
included_types = []
if include_single_family == 'y':
    included_types.append("Single Family")
if include_townhouses == 'y':
    included_types.append("Townhouses")
if include_condos == 'y':
    included_types.append("Condos")
if include_multifamily == 'y':
    included_types.append("Multi-family")
if include_land == 'y':
    included_types.append("Land")
if include_apartments == 'y':
    included_types.append("Apartments")
if include_manufactured == 'y':
    included_types.append("Manufactured")
if include_apco == 'y':
    included_types.append("Apt Co-op")

print(f"Property Types: {', '.join(included_types) if included_types else 'All'}")
print("\nInvestment Parameters:")
print(f"  - Down Payment: {DOWNPAYMENT_PERCENT}%")
print(f"  - Mortgage Rate: {MORTGAGE_RATE_PERCENT}%")
print(f"  - Property Tax: {PROPERTY_TAX_PERCENT}%")
print(f"  - Insurance: {INSURANCE_PERCENT}%")
print(f"  - Repairs: {REPAIRS_PERCENT}%")
print(f"  - Property Management: {PROPERTY_MGMT_PERCENT}%")
print(f"  - Closing Costs: {CLOSING_COST_PERCENT}%")
print(f"  - Rehab Costs: ${REHAB_COST_FIXED:,}")
print("="*80)

# Confirm
proceed = input("\nProceed with scraping? (y/n) [y]: ").strip().lower() or 'y'
if proceed != 'y':
    print("Scraping cancelled.")
    exit()

print("\nStarting scraper...")

# Log the search parameters
logger.info("="*80)
logger.info("SCRAPING STARTED")
logger.info(f"Search Location: {city}, {state_code}" + (f" {zipcode}" if zipcode else ""))
logger.info(f"Price Range: ${price_min:,} - ${price_max:,}" if price_min and price_max else "Price Range: Any")
logger.info(f"Beds: {beds_min}+" if beds_min else "Beds: Any")
logger.info(f"Baths: {baths_min}+" if baths_min else "Baths: Any")
logger.info("="*80)

# Run scraper with user parameters
data = scrape_zillow(
    city=city,
    state_code=state_code,
    zipcode=zipcode,
    price_min=price_min,
    price_max=price_max,
    beds_min=beds_min,
    baths_min=baths_min,
    exclude_types=exclude_types if exclude_types else None,
    csv_filename=f"zillow_properties_{zipcode}.csv"
)

# Example 2: City/state without zipcode (broader search)
# data = scrape_zillow(
#     city="Memphis",
#     state_code="TN",
#     price_min=100000,
#     price_max=200000,
#     beds_min=2,
#     baths_min=1.5
# )

# Example 3: Simple search (no filters)
# data = scrape_zillow(city="Memphis", state_code="TN")

# Example 4: Zipcode with minimal filters
# data = scrape_zillow(city="Memphis", state_code="TN", zipcode="38116", price_max=150000)

# Show final summary
if not data.empty:
    csv_filename = f"zillow_properties_{zipcode}.csv"
    logger.info("=" * 80)
    logger.info(f"✓ All data saved to {csv_filename}")
    logger.info(f"Total properties scraped: {len(data)}")
    logger.info("=" * 80)
    logger.info("\nInvestment Parameters Used:")
    logger.info(f"  - Down Payment: {DOWNPAYMENT_PERCENT}%")
    logger.info(f"  - Mortgage Rate: {MORTGAGE_RATE_PERCENT}% ({MORTGAGE_YEARS} years)")
    logger.info(f"  - Property Tax: {PROPERTY_TAX_PERCENT}%")
    logger.info(f"  - Insurance: {INSURANCE_PERCENT}%")
    logger.info(f"  - Repairs: {REPAIRS_PERCENT}%")
    logger.info(f"  - Property Management: {PROPERTY_MGMT_PERCENT}%")
    logger.info(f"  - Closing Costs: {CLOSING_COST_PERCENT}%")
    logger.info(f"  - Rehab Costs: ${REHAB_COST_FIXED:,}")
    
    # Show properties sorted by cash-on-cash return (best investment returns first)
    if 'cash_on_cash_return' in data.columns and data['cash_on_cash_return'].notna().any():
        top = data[data['cash_on_cash_return'].notna()].sort_values(by='cash_on_cash_return', ascending=False)
        logger.info("\n" + "="*80)
        logger.info("INVESTMENT ANALYSIS - Sorted by Cash-on-Cash Return")
        logger.info("="*80)
        display_cols = ['address', 'price', 'rent_zestimate', 'annual_cash_flow', 
                       'total_initial_investment', 'cash_on_cash_return']
        available_cols = [col for col in display_cols if col in top.columns]
        logger.info("\n" + top[available_cols].to_string(index=False))
    elif 'ratio' in data.columns:
        top = data[data['ratio'].notna()].sort_values(by='ratio', ascending=False)
        logger.info("\nTop properties by monthly return ratio:")
        logger.info("\n" + top[['address', 'price', 'rent_zestimate', 'hoa', 'ratio']].head().to_string(index=False))
    else:
        logger.info("\nAll properties:")
        available_cols = [col for col in ['address', 'price', 'zestimate', 'rent_zestimate', 'hoa'] if col in data.columns]
        logger.info("\n" + data[available_cols].head().to_string(index=False))
else:
    logger.warning("No properties found")
