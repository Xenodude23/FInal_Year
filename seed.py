from database import SessionLocal, engine, Base
from models import Service

Base.metadata.create_all(bind=engine)

SAMPLE_SERVICES = [
    # 💵 Finance & Utilities
    {"name": "Chennai Corporation Property Tax", "category": "💵 Tax & Finance",
     "official_url": "https://www.chennaicorporation.gov.in/",
     "description": "Pay Chennai Corporation property tax online securely."},
    {"name": "TNEB / TANGEDCO Electricity Bill", "category": "🔌 Utilities",
     "official_url": "https://www.tangedco.gov.in/", "description": "View and pay Tamil Nadu electricity bills."},
    {"name": "TN PDS / Smart Ration Card", "category": "🍚 Ration & Subsidy",
     "official_url": "https://www.tn.gov.in/pds", "description": "Check ration card status & family details."},
    {"name": "EPFO Member Portal", "category": "💵 Tax & Finance",
     "official_url": "https://unifiedportal-mem.epfindia.gov.in/",
     "description": "Track PF balance, withdraw, & transfer claims."},

    # 🏛️ Central & Certificates
    {"name": "UMANG App", "category": "🏛️ Central Services", "official_url": "https://www.umang.gov.in/",
     "description": "Unified Mobile App for 3000+ Govt services."},
    {"name": "DigiLocker", "category": "📚 Certificates", "official_url": "https://www.digilocker.gov.in/",
     "description": "Secure digital wallet for govt documents."},
    {"name": "Passport Seva", "category": "🏛️ Central Services", "official_url": "https://www.passportindia.gov.in/",
     "description": "Apply, track, & schedule passport appointments."},
    {"name": "TNREGINET (Registration Dept)", "category": "📚 Certificates", "official_url": "https://tnreginet.gov.in/",
     "description": "Property registration, encumbrance certificates, & marriage registration."},

    # 🌾 Agriculture & Transport
    {"name": "Kisan Suvidha", "category": "🌾 Farming", "official_url": "https://ksapp.gov.in/",
     "description": "Agri advisory, weather, & market prices for farmers."},
    {"name": "Parivahan Sewa (TN RTO)", "category": "🚌 Transport", "official_url": "https://parivahan.gov.in/",
     "description": "Driving license, vehicle registration, & challan payment."},
    {"name": "Chennai Metro Rail", "category": "🚌 Transport", "official_url": "https://chennaimetrorail.org/",
     "description": "Route maps, fares, & smart card top-up."},

    # 🏥 Health & Education
    {"name": "CMCHIS (Tamil Nadu Health)", "category": "🏥 Health", "official_url": "https://www.cmchis.tn.gov.in/",
     "description": "Cashless medical treatment for BPL families."},
    {"name": "e-Hospital / Online OPD", "category": "🏥 Health", "official_url": "https://ehospital.gov.in/",
     "description": "Book government hospital appointments online."},
    {"name": "TNPSC One Time Registration", "category": "📚 Education", "official_url": "https://www.tnpsc.gov.in/",
     "description": "Apply for Tamil Nadu govt recruitment exams."},
    {"name": "Aadhaar Services (UIDAI)", "category": "🏛️ Central Services", "official_url": "https://uidai.gov.in/",
     "description": "Update address, download e-Aadhaar, & lock biometrics."}
]


def run_seed():
    db = SessionLocal()
    try:
        if db.query(Service).first():
            print("✅ Database already seeded. Skipping.")
            return
        services = [Service(**svc) for svc in SAMPLE_SERVICES]
        db.add_all(services)
        db.commit()
        print(f"✅ Successfully seeded {len(SAMPLE_SERVICES)} Chennai/TN government services.")
    except Exception as e:
        db.rollback()
        print(f"❌ Error seeding database: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()