from database import SessionLocal, engine, Base
from models import Service

# 🔥 CRITICAL FIX: Create tables if they don't exist
Base.metadata.create_all(bind=engine)

SAMPLE_SERVICES = [
    {
        "name": "Chennai Corporation Property Tax",
        "category": "💵 Tax & Finance",
        "official_url": "https://www.chennaicorporation.gov.in/",
        "description": "Pay your Chennai Corporation property tax online securely."
    },
    {
        "name": "TNEB / TANGEDCO Electricity Bill",
        "category": "🔌 Utilities",
        "official_url": "https://www.tangedco.gov.in/",
        "description": "View and pay your Tamil Nadu electricity bill online."
    },
    {
        "name": "UMANG App",
        "category": "🏛️ Central Services",
        "official_url": "https://www.umang.gov.in/",
        "description": "Unified Mobile Application for New-age Governance (3000+ services)."
    },
    {
        "name": "Kisan Suvidha",
        "category": "🌾 Farming",
        "official_url": "https://ksapp.gov.in/",
        "description": "Agriculture advisory, weather updates, and market prices for farmers."
    },
    {
        "name": "DigiLocker",
        "category": "📚 Certificates",
        "official_url": "https://www.digilocker.gov.in/",
        "description": "Secure digital wallet for government documents & certificates."
    }
]

def run_seed():
    db = SessionLocal()
    try:
        # Check if already seeded
        if db.query(Service).first():
            print("✅ Database already seeded. Skipping.")
            return

        services = [Service(**svc) for svc in SAMPLE_SERVICES]
        db.add_all(services)
        db.commit()
        print("✅ Successfully seeded 5 Chennai/TN government services.")
    except Exception as e:
        db.rollback()
        print(f"❌ Error seeding database: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    run_seed()