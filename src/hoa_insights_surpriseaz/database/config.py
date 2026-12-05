import os

from dotenv import load_dotenv

from hoa_insights_surpriseaz.config import PROJECT_ROOT

load_dotenv()

# FOLDER/PATHS
SEED_LEGAL_CODES = PROJECT_ROOT / "database" / "seed_data" / "assessors_legal_codes.csv"
SEED_PARCELS = (
    PROJECT_ROOT / "database" / "setup" / "seed_data" / "parcel_constants.csv"
)
SEED_MANAGEMENT = (
    PROJECT_ROOT / "database" / "setup" / "seed_data" / "surpriseaz-hoa-management.csv"
)
# DATABASE CONNECT
PROD_LOCAL_DB_URI = f"{os.environ['PROD_LOCAL_DB_USER']}:{os.environ['PROD_LOCAL_DB_USER_PASSWORD']}@{os.environ['PROD_LOCAL_DB_HOST']}/{os.environ['PROD_LOCAL_DB_NAME']}"
PROD_REMOTE_DB_URI = f"{os.environ['PROD_REMOTE_DB_USER']}:{os.environ['PROD_REMOTE_DB_USER_PASSWORD']}@{os.environ['PROD_REMOTE_DB_HOST']}/{os.environ['PROD_REMOTE_DB_NAME']}"
PROD_LOCAL_DB_NAME: str = f"{os.environ['PROD_LOCAL_DB_NAME']}"
PROD_LOCAL_DB_USER: str = f"{os.environ['PROD_LOCAL_DB_USER']}"
PROD_LOCAL_DB_HOST = f"{os.environ['PROD_LOCAL_DB_HOST']}"
# DATABASE VIEWS
VIEW_COMMUNITY_RENTAL_TYPES: str = "community_rental_owner_types"
VIEW_TOP_RENTAL_TYPES: str = "top_rental_ownership_type"
VIEW_TOP_REGISTERED_RENTAL_OWNERS: str = "top_registered_rental_ownership"
VIEW_TOP_CLASSED_RENTAL_OWNERS: str = "top_classed_rental_ownership"
VIEW_TOP_RENTAL_OWNERS: str = "top_rental_ownership"
VIEW_REGISTERED_RENTALS: str = "registered_rentals"
VIEW_CLASSED_RENTALS: str = "classed_rentals"
VIEW_RENTAL_CONTACTS: str = "rental_contacts"
VIEW_COMMUNITY_SALES: str = "community_sales"
VIEW_PARCEL_OWNER_HISTORY = "parcel_historical_ownership"
# DATABASE TRIGGERS
TRG_AFTER_SALE_UPDATE = "after_sale_update"
TRG_AFTER_RENTAL_UNREGISTERED = "after_rental_unregistered"
TRG_AFTER_RENTAL_REMOVAL = "after_rental_removal"
TRG_AFTER_MANAGEMENT_UPDATE = "after_rental_contact_update"
TRG_AFTER_OWNER_UPDATE = "after_owner_update"
# DATABASE PROCEDURES
PROC_UPDATE_COMMUNITIES: str = "update_communities"
# DATABASE TABLES
RENTALS_TABLE: str = "rentals"
OWNERS_TABLE: str = "owners"
PARCELS_TABLE: str = "parcels"
COMMUNITY_TABLE: str = "communities"
MANAGEMENT_TABLE: str = "community_managers"
# DATABASE LOGGING
DB_INIT_LOG_NAME = "__database-setup__.log"
DB_INIT_LOG = PROJECT_ROOT / "database" / "setup" / DB_INIT_LOG_NAME

management_ids: list = [
    1,
    4,
    5,
    10,
    11,
    13,
    15,
    18,
    20,
    19,
    30,
    31,
    26,
    36,
    38,
    41,
    45,
    64,
    63,
    73,
    74,
]
