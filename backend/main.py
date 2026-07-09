import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import date, time, timedelta
import random

from backend.config.config import settings
from backend.database.db import engine, Base, SessionLocal
from backend.routers import interaction_router, chat_router, analytics_router
from backend.models.interaction import HCPInteraction

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("backend")

# Create tables
logger.info("Auto-creating database tables...")
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI-First CRM HCP Module",
    description="A production-quality Healthcare Professional CRM Module powered by LangGraph & Groq",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For production, lock this down as needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(interaction_router.router)
app.include_router(chat_router.router)
app.include_router(analytics_router.router)

# Seed database on startup
def seed_database():
    db = SessionLocal()
    try:
        if db.query(HCPInteraction).count() > 0:
            logger.info("Database already contains data. Skipping seeding.")
            return

        logger.info("Seeding database with 20 realistic HCP interaction records...")
        
        hcps = [
            {"name": "Dr. Jessica Vance", "specialty": "Endocrinologist"},
            {"name": "Dr. Devendra Patel", "specialty": "Cardiologist"},
            {"name": "Dr. Alan Chen", "specialty": "Neurologist"},
            {"name": "Dr. Sarah Jenkins", "specialty": "Pediatrician"},
            {"name": "Dr. Fiona Gallagher", "specialty": "Oncologist"},
            {"name": "Dr. Marcus Aurelius", "specialty": "Rheumatologist"},
            {"name": "Dr. Emily Taylor", "specialty": "Psychiatrist"},
            {"name": "Dr. Robert Kim", "specialty": "Gastroenterologist"},
            {"name": "Dr. Aisha Rahman", "specialty": "Pulmonologist"},
            {"name": "Dr. James O'Connor", "specialty": "Dermatologist"}
        ]
        
        interaction_types = ["In-Person", "Video Call", "Email", "Phone"]
        
        topics_pool = [
            "Clinical trial data on Lipicure for cholesterol reduction",
            "Insulin-X safety profile, dosing titration, and prescription guidelines",
            "Axonil efficacy in controlling epilepsy and focal seizures",
            "Pediatric MMR vaccine schedules and parent safety booklets",
            "OncoStop immunotherapy tolerance, side effect management, and clinical studies",
            "RheumaMed biological therapy efficacy for severe rheumatoid arthritis",
            "PsycheFit treatment timelines and pediatric dosage safety constraints",
            "GastroShield efficacy in chronic acid reflux and gastric ulcers",
            "PulmoBreathe inhaler administration techniques and patient adherence",
            "DermaSoothe clinical success rate for pediatric severe eczema"
        ]
        
        materials_pool = [
            "Clinical Study Reprint v12",
            "Prescribing Information Foldout",
            "Patient Education Starter Brochure",
            "Product Comparison Presentation Deck",
            "Dosage Reference Card",
            "Therapy Guidelines Manual"
        ]
        
        samples_pool = [
            "Lipicure 10mg - 10 Starter Packs",
            "Insulin-X Dosing Pens - 3 Kits",
            "Axonil 50mg - 5 Samples",
            "GastroShield - 10 Sample Packs",
            "DermaSoothe Cream - 5 Tubes",
            "PulmoBreathe Inhaler - 2 Units"
        ]
        
        sentiments = ["Positive", "Neutral", "Negative"]
        
        outcomes_pool = [
            "Doctor agreed to start 5 new patients on our medication next month.",
            "Doctor requested further clinical literature comparing our drug to competitive molecules.",
            "Doctor will present our clinical study at their department meeting.",
            "Doctor noted general satisfaction but raised concerns about cost and insurance reimbursement.",
            "Doctor expressed strong enthusiasm and requested an invitation to the upcoming medical symposium.",
            "Doctor accepted the materials and agreed to review them prior to our next meeting."
        ]
        
        follow_ups_pool = [
            "Email link to the Phase 3 peer-reviewed clinical trial publication.",
            "Deliver 5 additional product samples to the clinic next Tuesday.",
            "Schedule a 10-minute follow-up video call next month to check on initial patient results.",
            "Connect the doctor with our regional Medical Science Liaison (MSL) for in-depth data.",
            "Provide copies of insurance reimbursement coverage sheets."
        ]

        # Generate exactly 20 records distributed across doctors
        for i in range(20):
            hcp = hcps[i % len(hcps)]
            int_type = random.choice(interaction_types)
            topic = topics_pool[i % len(topics_pool)]
            
            # Mix in materials and samples
            materials = random.choice(materials_pool) if i % 3 != 0 else None
            samples = random.choice(samples_pool) if i % 4 != 0 else None
            sentiment = random.choice(sentiments)
            
            # Customize sentiment to make it feel natural
            if "Symposium" in topic or "Clinical study" in topic:
                sentiment = "Positive"
                
            outcome = outcomes_pool[i % len(outcomes_pool)]
            follow_up = follow_ups_pool[i % len(follow_ups_pool)]
            
            # Backdate records to create a realistic meeting history
            meeting_date = date.today() - timedelta(days=25 - i)
            meeting_time = time(random.randint(9, 16), random.choice([0, 15, 30, 45]))
            
            interaction = HCPInteraction(
                hcp_name=hcp["name"],
                interaction_type=int_type,
                meeting_date=meeting_date,
                meeting_time=meeting_time,
                attendees=f"{hcp['name']}, Rep. Divyanshi Jha",
                topics_discussed=topic,
                materials_shared=materials,
                samples_distributed=samples,
                observed_hcp_sentiment=sentiment,
                outcomes=outcome,
                follow_up_actions=follow_up,
                voice_notes=f"Auto-generated test record. Notes transcribed from representative call file reference #{random.randint(1000, 9999)}."
            )
            db.add(interaction)
            
        db.commit()
        logger.info("Successfully seeded 20 test records!")
    except Exception as e:
        logger.error(f"Error seeding database: {e}", exc_info=True)
    finally:
        db.close()

@app.on_event("startup")
def startup_event():
    seed_database()

@app.get("/")
def health_check():
    """Verify if the backend is online."""
    return {
        "status": "healthy",
        "service": "AI-First CRM HCP Module",
        "llm_configured": bool(settings.GROQ_API_KEY),
        "llm_model": settings.GROQ_MODEL
    }
