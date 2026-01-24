"""
Car Dealership Knowledge Graph Data Seeding Script

This script populates a Neo4j database with comprehensive car dealership data including:
- 100+ vehicles across multiple makes and models
- 3 dealership locations
- 30+ customers with purchase history
- 15 sales staff and 10 service technicians
- 50+ sales transactions
- 80+ service appointments
- Test drives, trade-ins, and financing relationships

Copyright 2024, Zep Software, Inc.
Licensed under the Apache License, Version 2.0
"""

import asyncio
import logging
import os
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv

from graphiti_core import Graphiti
from graphiti_core.nodes import EpisodeType
from graphiti_core.utils.bulk_utils import RawEpisode
from graphiti_core.utils.maintenance.graph_data_operations import clear_data

load_dotenv()

# Neo4j configuration
neo4j_uri = os.environ.get('NEO4J_URI', 'bolt://localhost:7687')
neo4j_user = os.environ.get('NEO4J_USER', 'neo4j')
neo4j_password = os.environ.get('NEO4J_PASSWORD', 'password')


def setup_logging():
    """Configure logging for the seeding script"""
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    console_handler.setFormatter(formatter)
    
    logger.addHandler(console_handler)
    
    return logger


logger = setup_logging()


# Data generators
def generate_vin():
    """Generate a realistic-looking VIN (Vehicle Identification Number)"""
    chars = 'ABCDEFGHJKLMNPRSTUVWXYZ0123456789'
    return ''.join(random.choice(chars) for _ in range(17))


def generate_locations():
    """Generate dealership location data"""
    return [
        {
            "name": "Premium Auto Group - Downtown",
            "address": "1250 Market Street, San Francisco, CA 94102",
            "phone": "(415) 555-0100",
            "specialization": "Luxury Vehicles",
            "manager": "Michael Thompson"
        },
        {
            "name": "Premium Auto Group - North Bay",
            "address": "3400 Redwood Highway, San Rafael, CA 94903",
            "phone": "(415) 555-0200",
            "specialization": "New Vehicles",
            "manager": "Sarah Chen"
        },
        {
            "name": "Premium Auto Group - East Bay",
            "address": "5600 Auto Mall Parkway, Fremont, CA 94538",
            "phone": "(510) 555-0300",
            "specialization": "Certified Pre-Owned",
            "manager": "James Rodriguez"
        }
    ]


def generate_manufacturers():
    """Generate manufacturer data"""
    return [
        {
            "name": "Toyota",
            "country": "Japan",
            "warranty": "3 years/36,000 miles",
            "known_for": "Reliability and fuel efficiency"
        },
        {
            "name": "Honda",
            "country": "Japan",
            "warranty": "3 years/36,000 miles",
            "known_for": "Engineering excellence and longevity"
        },
        {
            "name": "BMW",
            "country": "Germany",
            "warranty": "4 years/50,000 miles",
            "known_for": "Performance and luxury"
        },
        {
            "name": "Mercedes-Benz",
            "country": "Germany",
            "warranty": "4 years/50,000 miles",
            "known_for": "Premium comfort and advanced technology"
        },
        {
            "name": "Ford",
            "country": "USA",
            "warranty": "3 years/36,000 miles",
            "known_for": "American muscle and trucks"
        },
        {
            "name": "Tesla",
            "country": "USA",
            "warranty": "4 years/50,000 miles",
            "known_for": "Electric vehicles and innovation"
        },
        {
            "name": "Audi",
            "country": "Germany",
            "warranty": "4 years/50,000 miles",
            "known_for": "Quattro AWD and technology"
        },
        {
            "name": "Lexus",
            "country": "Japan",
            "warranty": "4 years/50,000 miles",
            "known_for": "Luxury and reliability"
        }
    ]


def generate_vehicles():
    """Generate comprehensive vehicle inventory"""
    vehicles = []
    
    # Vehicle configurations by manufacturer
    vehicle_configs = {
        "Toyota": [
            ("Camry", ["SE", "XLE", "TRD"], range(2020, 2025), 25000, 35000),
            ("RAV4", ["LE", "XLE Premium", "Adventure"], range(2020, 2025), 28000, 40000),
            ("Highlander", ["LE", "XLE", "Limited"], range(2019, 2025), 36000, 50000),
            ("Tacoma", ["SR", "TRD Sport", "TRD Pro"], range(2019, 2024), 32000, 48000),
        ],
        "Honda": [
            ("Accord", ["Sport", "EX-L", "Touring"], range(2020, 2025), 26000, 38000),
            ("CR-V", ["EX", "EX-L", "Touring"], range(2020, 2025), 29000, 40000),
            ("Civic", ["Sport", "EX", "Touring"], range(2020, 2025), 22000, 32000),
            ("Pilot", ["EX-L", "Touring", "Elite"], range(2019, 2024), 38000, 52000),
        ],
        "BMW": [
            ("3 Series", ["330i", "M340i"], range(2020, 2025), 42000, 60000),
            ("5 Series", ["530i", "540i", "M550i"], range(2019, 2024), 54000, 75000),
            ("X3", ["xDrive30i", "M40i"], range(2020, 2025), 45000, 62000),
            ("X5", ["xDrive40i", "M50i"], range(2019, 2024), 62000, 85000),
        ],
        "Mercedes-Benz": [
            ("C-Class", ["C300", "AMG C43"], range(2020, 2025), 43000, 65000),
            ("E-Class", ["E300", "E450", "AMG E53"], range(2019, 2024), 56000, 80000),
            ("GLC", ["GLC300", "AMG GLC43"], range(2020, 2025), 45000, 67000),
            ("GLE", ["GLE350", "AMG GLE53"], range(2019, 2024), 58000, 82000),
        ],
        "Ford": [
            ("F-150", ["XLT", "Lariat", "King Ranch"], range(2019, 2025), 38000, 65000),
            ("Mustang", ["EcoBoost", "GT", "Mach 1"], range(2019, 2024), 32000, 55000),
            ("Explorer", ["XLT", "Limited", "ST"], range(2020, 2025), 36000, 54000),
            ("Edge", ["SEL", "ST", "Titanium"], range(2019, 2024), 33000, 48000),
        ],
        "Tesla": [
            ("Model 3", ["Standard Range Plus", "Long Range", "Performance"], range(2020, 2025), 40000, 58000),
            ("Model Y", ["Long Range", "Performance"], range(2020, 2025), 50000, 68000),
            ("Model S", ["Long Range", "Plaid"], range(2019, 2024), 85000, 130000),
        ],
        "Audi": [
            ("A4", ["Premium", "Premium Plus", "Prestige"], range(2020, 2025), 40000, 52000),
            ("Q5", ["Premium", "Premium Plus", "Prestige"], range(2020, 2025), 44000, 58000),
            ("A6", ["Premium Plus", "Prestige"], range(2019, 2024), 56000, 72000),
        ],
        "Lexus": [
            ("ES", ["ES 350", "ES 350 F Sport"], range(2020, 2025), 42000, 52000),
            ("RX", ["RX 350", "RX 350 F Sport", "RX 450h"], range(2020, 2025), 47000, 62000),
            ("NX", ["NX 300", "NX 350 F Sport"], range(2020, 2025), 39000, 50000),
        ]
    }
    
    colors = ["Black", "White", "Silver", "Gray", "Blue", "Red", "Green", "Brown", "Gold"]
    statuses = ["available", "available", "available", "sold", "sold", "in_service"]
    
    vehicle_id = 1
    for manufacturer, models in vehicle_configs.items():
        for model, trims, years, min_price, max_price in models:
            # Generate 3-5 vehicles per model configuration
            for _ in range(random.randint(3, 5)):
                year = random.choice(list(years))
                trim = random.choice(trims)
                color = random.choice(colors)
                status = random.choice(statuses)
                
                # Calculate price based on year (newer = more expensive)
                year_factor = (year - min(years)) / (max(years) - min(years)) if max(years) > min(years) else 0.5
                base_price = min_price + (max_price - min_price) * year_factor
                price = base_price + random.randint(-3000, 5000)
                
                # Calculate mileage (older = more miles, except for luxury which may be babied)
                age = 2024 - year
                if status == "available":
                    mileage = random.randint(100, 5000) if age == 0 else random.randint(5000, 15000) * age
                else:
                    mileage = random.randint(8000, 25000) * max(age, 1)
                
                vehicle = {
                    "id": vehicle_id,
                    "vin": generate_vin(),
                    "make": manufacturer,
                    "model": model,
                    "year": year,
                    "trim": trim,
                    "color": color,
                    "mileage": mileage,
                    "price": int(price),
                    "status": status,
                    "features": generate_features(manufacturer, trim),
                    "location": random.choice(["Downtown", "North Bay", "East Bay"])
                }
                
                vehicles.append(vehicle)
                vehicle_id += 1
                
                # Generate 110 vehicles
                if len(vehicles) >= 110:
                    return vehicles
    
    return vehicles


def generate_features(manufacturer, trim):
    """Generate realistic feature lists based on manufacturer and trim"""
    base_features = ["Air Conditioning", "Power Windows", "Power Locks", "Cruise Control"]
    
    mid_features = ["Backup Camera", "Bluetooth", "Keyless Entry", "Alloy Wheels"]
    
    premium_features = [
        "Navigation System", "Leather Seats", "Heated Seats", "Sunroof",
        "Premium Sound System", "Adaptive Cruise Control", "Lane Departure Warning",
        "Blind Spot Monitoring", "360-degree Camera"
    ]
    
    features = base_features.copy()
    
    # Add features based on trim level
    if "Sport" in trim or "SE" in trim or "XLE" in trim:
        features.extend(random.sample(mid_features, 3))
    
    if any(x in trim for x in ["Premium", "Limited", "Touring", "AMG", "M", "TRD Pro", "Prestige", "F Sport"]):
        features.extend(mid_features)
        features.extend(random.sample(premium_features, 5))
    
    # Luxury brands get more features
    if manufacturer in ["BMW", "Mercedes-Benz", "Audi", "Lexus", "Tesla"]:
        features.extend(random.sample(premium_features, 3))
    
    return list(set(features))


def generate_customers():
    """Generate customer profiles"""
    first_names = [
        "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda",
        "William", "Elizabeth", "David", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
        "Thomas", "Sarah", "Christopher", "Karen", "Daniel", "Nancy", "Matthew", "Lisa",
        "Anthony", "Betty", "Mark", "Margaret", "Donald", "Sandra", "Steven", "Ashley",
        "Paul", "Kimberly", "Andrew", "Emily"
    ]
    
    last_names = [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
        "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Thompson", "White",
        "Harris", "Sanchez", "Clark", "Lewis", "Robinson", "Walker", "Young", "Allen"
    ]
    
    customers = []
    for i in range(35):
        first = random.choice(first_names)
        last = random.choice(last_names)
        
        customer = {
            "id": i + 1,
            "name": f"{first} {last}",
            "email": f"{first.lower()}.{last.lower()}{random.randint(1, 999)}@email.com",
            "phone": f"({random.randint(200, 999)}) {random.randint(200, 999)}-{random.randint(1000, 9999)}",
            "credit_score": random.randint(580, 850),
            "budget_range": f"${random.randint(20, 80) * 1000}-${random.randint(40, 120) * 1000}",
            "preferences": random.choice([
                "SUVs and safety features",
                "Fuel efficiency and reliability",
                "Performance and luxury",
                "Family-friendly vehicles",
                "Electric vehicles",
                "Trucks and towing capacity"
            ])
        }
        customers.append(customer)
    
    return customers


def generate_staff():
    """Generate sales staff and service technicians"""
    sales_staff = []
    service_techs = []
    
    sales_names = [
        "Alex Martinez", "Jessica Wong", "Marcus Johnson", "Emily Davis",
        "Carlos Ramirez", "Amanda Foster", "Kevin Park", "Rachel Green",
        "Brandon Lee", "Samantha White", "Derek Brown", "Nicole Taylor",
        "Jason Miller", "Olivia Anderson", "Ryan Thompson"
    ]
    
    tech_names = [
        "Frank Wilson", "Maria Garcia", "Tom Harris", "Lisa Chen",
        "Steve Rodriguez", "Karen Murphy", "Dave Kim", "Angela Scott",
        "Mike Johnson", "Patricia Lee"
    ]
    
    locations = ["Downtown", "North Bay", "East Bay"]
    
    for i, name in enumerate(sales_names):
        staff = {
            "id": f"SALES{i+1:03d}",
            "name": name,
            "role": "Sales Consultant",
            "specialization": random.choice([
                "Luxury Vehicles", "SUVs and Trucks", "Electric Vehicles",
                "First-time Buyers", "Commercial Fleet"
            ]),
            "location": random.choice(locations),
            "years_experience": random.randint(1, 15),
            "commission_rate": round(random.uniform(0.015, 0.035), 3)
        }
        sales_staff.append(staff)
    
    for i, name in enumerate(tech_names):
        tech = {
            "id": f"TECH{i+1:03d}",
            "name": name,
            "role": "Service Technician",
            "certifications": random.sample([
                "ASE Master Technician", "Manufacturer Certified", "Emissions Specialist",
                "Electrical Systems", "Engine Performance", "Brake Specialist"
            ], random.randint(2, 4)),
            "location": random.choice(locations),
            "years_experience": random.randint(2, 20)
        }
        service_techs.append(tech)
    
    return sales_staff, service_techs


def generate_sales_transactions(vehicles, customers, sales_staff):
    """Generate realistic sales transactions over the past 2 years"""
    transactions = []
    sold_vehicles = [v for v in vehicles if v["status"] == "sold"]
    
    # Limit to 50 transactions
    for i, vehicle in enumerate(sold_vehicles[:50]):
        customer = random.choice(customers)
        salesperson = random.choice(sales_staff)
        
        # Random date within past 2 years
        days_ago = random.randint(30, 730)
        sale_date = datetime.now(timezone.utc) - timedelta(days=days_ago)
        
        # Sale price typically close to listing price
        final_price = vehicle["price"] + random.randint(-2000, 500)
        
        transaction = {
            "id": f"SALE{i+1:04d}",
            "vehicle": vehicle,
            "customer": customer,
            "salesperson": salesperson,
            "sale_date": sale_date,
            "final_price": final_price,
            "down_payment": int(final_price * random.uniform(0.1, 0.3)),
            "trade_in_applied": random.choice([True, False]),
            "financing": random.choice([True, True, True, False])  # 75% financed
        }
        transactions.append(transaction)
    
    return transactions


def generate_test_drives(vehicles, customers):
    """Generate test drive records"""
    test_drives = []
    available_vehicles = [v for v in vehicles if v["status"] == "available"]
    
    for i in range(25):
        vehicle = random.choice(available_vehicles)
        customer = random.choice(customers)
        
        days_ago = random.randint(1, 180)
        test_date = datetime.now(timezone.utc) - timedelta(days=days_ago)
        
        feedbacks = [
            "Very impressed with the handling and acceleration",
            "Comfortable ride, great for family trips",
            "Love the technology features",
            "Needs to think about the price",
            "Excellent fuel efficiency",
            "Comparing with other models",
            "Interested but wants to see financing options",
            "Perfect size for daily commute"
        ]
        
        test_drive = {
            "id": f"TD{i+1:04d}",
            "vehicle": vehicle,
            "customer": customer,
            "date": test_date,
            "feedback": random.choice(feedbacks),
            "interest_level": random.choice(["high", "medium", "low"])
        }
        test_drives.append(test_drive)
    
    return test_drives


def generate_service_appointments(vehicles, service_techs):
    """Generate service appointment history"""
    appointments = []
    
    # Service both sold and available vehicles
    serviceable_vehicles = random.sample(vehicles, min(60, len(vehicles)))
    
    service_types = [
        ("Oil Change", 89, 120),
        ("Tire Rotation", 45, 90),
        ("Brake Inspection", 120, 300),
        ("Transmission Service", 200, 400),
        ("Air Filter Replacement", 50, 80),
        ("Battery Replacement", 150, 300),
        ("Wheel Alignment", 100, 200),
        ("Diagnostic Check", 120, 250),
        ("Coolant Flush", 100, 180),
        ("30k Mile Service", 300, 500)
    ]
    
    for i, vehicle in enumerate(serviceable_vehicles):
        # Each vehicle gets 1-3 service appointments
        num_appointments = random.randint(1, 3)
        
        for j in range(num_appointments):
            service_type, min_cost, max_cost = random.choice(service_types)
            tech = random.choice(service_techs)
            
            days_ago = random.randint(10, 700)
            appt_date = datetime.now(timezone.utc) - timedelta(days=days_ago)
            
            appointment = {
                "id": f"SVC{len(appointments)+1:04d}",
                "vehicle": vehicle,
                "technician": tech,
                "date": appt_date,
                "service_type": service_type,
                "cost": random.randint(min_cost, max_cost),
                "mileage_at_service": vehicle["mileage"] - random.randint(500, 5000),
                "notes": f"Completed {service_type.lower()}, vehicle in good condition"
            }
            appointments.append(appointment)
    
    return appointments


def generate_financing_plans():
    """Generate financing plan options"""
    plans = []
    
    terms = [24, 36, 48, 60, 72, 84]
    
    for i in range(30):
        term = random.choice(terms)
        apr = round(random.uniform(2.9, 8.9), 2)
        
        plan = {
            "id": f"FIN{i+1:04d}",
            "term_months": term,
            "apr": apr,
            "down_payment_percent": random.choice([10, 15, 20, 25]),
            "credit_score_required": random.choice([580, 620, 660, 700, 740]),
            "status": random.choice(["approved", "approved", "approved", "pending", "denied"])
        }
        plans.append(plan)
    
    return plans


def generate_trade_ins(customers, transactions):
    """Generate trade-in records"""
    trade_ins = []
    
    for i in range(18):
        customer = random.choice(customers)
        
        # Find if customer has a transaction
        customer_transactions = [t for t in transactions if t["customer"]["id"] == customer["id"]]
        
        days_ago = random.randint(30, 700)
        trade_date = datetime.now(timezone.utc) - timedelta(days=days_ago)
        
        trade_in = {
            "id": f"TRADE{i+1:04d}",
            "customer": customer,
            "date": trade_date,
            "trade_vehicle": {
                "year": random.randint(2010, 2020),
                "make": random.choice(["Toyota", "Honda", "Ford", "Chevrolet", "Nissan"]),
                "model": random.choice(["Camry", "Accord", "F-150", "Silverado", "Altima"]),
                "mileage": random.randint(40000, 120000)
            },
            "trade_value": random.randint(5000, 18000),
            "condition": random.choice(["Excellent", "Good", "Fair"])
        }
        trade_ins.append(trade_in)
    
    return trade_ins


async def ingest_dealership_data(client: Graphiti):
    """Ingest all dealership data into Graphiti"""
    logger.info("=" * 80)
    logger.info("STARTING CAR DEALERSHIP DATA GENERATION")
    logger.info("=" * 80)
    
    # Generate all data
    logger.info("Generating locations...")
    locations = generate_locations()
    
    logger.info("Generating manufacturers...")
    manufacturers = generate_manufacturers()
    
    logger.info("Generating vehicles...")
    vehicles = generate_vehicles()
    logger.info(f"Generated {len(vehicles)} vehicles")
    
    logger.info("Generating customers...")
    customers = generate_customers()
    logger.info(f"Generated {len(customers)} customers")
    
    logger.info("Generating staff...")
    sales_staff, service_techs = generate_staff()
    logger.info(f"Generated {len(sales_staff)} sales staff and {len(service_techs)} service technicians")
    
    logger.info("Generating sales transactions...")
    transactions = generate_sales_transactions(vehicles, customers, sales_staff)
    logger.info(f"Generated {len(transactions)} sales transactions")
    
    logger.info("Generating test drives...")
    test_drives = generate_test_drives(vehicles, customers)
    logger.info(f"Generated {len(test_drives)} test drives")
    
    logger.info("Generating service appointments...")
    service_appointments = generate_service_appointments(vehicles, service_techs)
    logger.info(f"Generated {len(service_appointments)} service appointments")
    
    logger.info("Generating financing plans...")
    financing_plans = generate_financing_plans()
    logger.info(f"Generated {len(financing_plans)} financing plans")
    
    logger.info("Generating trade-ins...")
    trade_ins = generate_trade_ins(customers, transactions)
    logger.info(f"Generated {len(trade_ins)} trade-ins")
    
    logger.info("=" * 80)
    logger.info("INGESTING DATA INTO NEO4J")
    logger.info("=" * 80)
    
    episodes = []
    
    # Add locations
    logger.info("Creating location episodes...")
    for loc in locations:
        episode_text = (
            f"Premium Auto Group has a dealership location called {loc['name']} "
            f"located at {loc['address']}. The phone number is {loc['phone']}. "
            f"This location specializes in {loc['specialization']} and is managed by {loc['manager']}."
        )
        episodes.append(RawEpisode(
            name=f"Location: {loc['name']}",
            content=episode_text,
            source_description="Dealership location information",
            source=EpisodeType.json,
            reference_time=datetime.now(timezone.utc) - timedelta(days=730)
        ))
    
    # Add manufacturers
    logger.info("Creating manufacturer episodes...")
    for mfg in manufacturers:
        episode_text = (
            f"{mfg['name']} is a vehicle manufacturer from {mfg['country']}. "
            f"They offer a {mfg['warranty']} warranty and are known for {mfg['known_for']}."
        )
        episodes.append(RawEpisode(
            name=f"Manufacturer: {mfg['name']}",
            content=episode_text,
            source_description="Manufacturer information",
            source=EpisodeType.json,
            reference_time=datetime.now(timezone.utc) - timedelta(days=700)
        ))
    
    # Add vehicles
    logger.info("Creating vehicle episodes...")
    for vehicle in vehicles:
        features_text = ", ".join(vehicle['features'][:5])
        episode_text = (
            f"Vehicle VIN {vehicle['vin']}: {vehicle['year']} {vehicle['make']} {vehicle['model']} "
            f"{vehicle['trim']} in {vehicle['color']}. This vehicle has {vehicle['mileage']:,} miles "
            f"and is priced at ${vehicle['price']:,}. Current status: {vehicle['status']}. "
            f"Located at Premium Auto Group - {vehicle['location']}. "
            f"Features include: {features_text}."
        )
        # Use vehicle's age to set reference time
        days_old = (2024 - vehicle['year']) * 365 + random.randint(0, 365)
        episodes.append(RawEpisode(
            name=f"Vehicle: {vehicle['year']} {vehicle['make']} {vehicle['model']}",
            content=episode_text,
            source_description="Vehicle inventory",
            source=EpisodeType.json,
            reference_time=datetime.now(timezone.utc) - timedelta(days=min(days_old, 700))
        ))
    
    # Add customers
    logger.info("Creating customer episodes...")
    for customer in customers:
        episode_text = (
            f"Customer {customer['name']} (ID: {customer['id']}) can be reached at {customer['email']} "
            f"or {customer['phone']}. Credit score: {customer['credit_score']}. "
            f"Budget range: {customer['budget_range']}. "
            f"Vehicle preferences: {customer['preferences']}."
        )
        episodes.append(RawEpisode(
            name=f"Customer: {customer['name']}",
            content=episode_text,
            source_description="Customer profile",
            source=EpisodeType.json,
            reference_time=datetime.now(timezone.utc) - timedelta(days=random.randint(30, 700))
        ))
    
    # Add sales staff
    logger.info("Creating sales staff episodes...")
    for staff in sales_staff:
        episode_text = (
            f"{staff['name']} (Employee ID: {staff['id']}) is a {staff['role']} at Premium Auto Group - "
            f"{staff['location']}. Specialization: {staff['specialization']}. "
            f"Years of experience: {staff['years_experience']}. "
            f"Commission rate: {staff['commission_rate']*100:.1f}%."
        )
        episodes.append(RawEpisode(
            name=f"Sales Staff: {staff['name']}",
            content=episode_text,
            source_description="Employee information",
            source=EpisodeType.json,
            reference_time=datetime.now(timezone.utc) - timedelta(days=random.randint(365, 700))
        ))
    
    # Add service technicians
    logger.info("Creating service technician episodes...")
    for tech in service_techs:
        certs_text = ", ".join(tech['certifications'])
        episode_text = (
            f"{tech['name']} (Employee ID: {tech['id']}) is a {tech['role']} at Premium Auto Group - "
            f"{tech['location']}. Certifications: {certs_text}. "
            f"Years of experience: {tech['years_experience']}."
        )
        episodes.append(RawEpisode(
            name=f"Service Tech: {tech['name']}",
            content=episode_text,
            source_description="Employee information",
            source=EpisodeType.json,
            reference_time=datetime.now(timezone.utc) - timedelta(days=random.randint(365, 700))
        ))
    
    # Add sales transactions
    logger.info("Creating sales transaction episodes...")
    for trans in transactions:
        v = trans['vehicle']
        c = trans['customer']
        s = trans['salesperson']
        financing_text = "with financing" if trans['financing'] else "paid in full"
        trade_text = " and a trade-in was applied" if trans['trade_in_applied'] else ""
        
        episode_text = (
            f"Sale {trans['id']}: {c['name']} purchased a {v['year']} {v['make']} {v['model']} "
            f"(VIN: {v['vin']}) for ${trans['final_price']:,} {financing_text}{trade_text}. "
            f"Down payment: ${trans['down_payment']:,}. "
            f"Sales consultant: {s['name']} from {s['location']} location. "
            f"Sale date: {trans['sale_date'].strftime('%B %d, %Y')}."
        )
        episodes.append(RawEpisode(
            name=f"Sale: {trans['id']}",
            content=episode_text,
            source_description="Sales transaction",
            source=EpisodeType.json,
            reference_time=trans['sale_date']
        ))
    
    # Add test drives
    logger.info("Creating test drive episodes...")
    for td in test_drives:
        v = td['vehicle']
        c = td['customer']
        
        episode_text = (
            f"Test Drive {td['id']}: {c['name']} test drove a {v['year']} {v['make']} {v['model']} "
            f"(VIN: {v['vin']}) on {td['date'].strftime('%B %d, %Y')}. "
            f"Feedback: {td['feedback']}. Interest level: {td['interest_level']}."
        )
        episodes.append(RawEpisode(
            name=f"Test Drive: {td['id']}",
            content=episode_text,
            source_description="Test drive record",
            source=EpisodeType.json,
            reference_time=td['date']
        ))
    
    # Add service appointments
    logger.info("Creating service appointment episodes...")
    for appt in service_appointments:
        v = appt['vehicle']
        t = appt['technician']
        
        episode_text = (
            f"Service Appointment {appt['id']}: {v['year']} {v['make']} {v['model']} "
            f"(VIN: {v['vin']}) received {appt['service_type']} on {appt['date'].strftime('%B %d, %Y')}. "
            f"Serviced by technician {t['name']} at {t['location']} location. "
            f"Mileage at service: {appt['mileage_at_service']:,}. Cost: ${appt['cost']}. "
            f"Notes: {appt['notes']}"
        )
        episodes.append(RawEpisode(
            name=f"Service: {appt['id']}",
            content=episode_text,
            source_description="Service appointment",
            source=EpisodeType.json,
            reference_time=appt['date']
        ))
    
    # Add financing plans
    logger.info("Creating financing plan episodes...")
    for plan in financing_plans:
        episode_text = (
            f"Financing Plan {plan['id']}: {plan['term_months']}-month term at {plan['apr']}% APR. "
            f"Requires {plan['down_payment_percent']}% down payment and minimum credit score of {plan['credit_score_required']}. "
            f"Status: {plan['status']}."
        )
        episodes.append(RawEpisode(
            name=f"Financing: {plan['id']}",
            content=episode_text,
            source_description="Financing plan",
            source=EpisodeType.json,
            reference_time=datetime.now(timezone.utc) - timedelta(days=random.randint(10, 365))
        ))
    
    # Add trade-ins
    logger.info("Creating trade-in episodes...")
    for trade in trade_ins:
        tv = trade['trade_vehicle']
        c = trade['customer']
        
        episode_text = (
            f"Trade-in {trade['id']}: {c['name']} traded in a {tv['year']} {tv['make']} {tv['model']} "
            f"with {tv['mileage']:,} miles on {trade['date'].strftime('%B %d, %Y')}. "
            f"Vehicle condition: {trade['condition']}. Trade-in value: ${trade['trade_value']:,}."
        )
        episodes.append(RawEpisode(
            name=f"Trade-in: {trade['id']}",
            content=episode_text,
            source_description="Trade-in transaction",
            source=EpisodeType.json,
            reference_time=trade['date']
        ))
    
    # Ingest all episodes
    logger.info(f"Ingesting {len(episodes)} episodes into Graphiti...")
    for i, episode in enumerate(episodes, 1):
        if i % 50 == 0:
            logger.info(f"  Progress: {i}/{len(episodes)} episodes ingested...")
        
        await client.add_episode(
            episode.name,
            episode.content,
            episode.source_description,
            episode.reference_time,
            episode.source,
        )
    
    logger.info("=" * 80)
    logger.info("DATA INGESTION COMPLETE!")
    logger.info("=" * 80)
    logger.info(f"Total episodes ingested: {len(episodes)}")
    logger.info(f"  - {len(locations)} locations")
    logger.info(f"  - {len(manufacturers)} manufacturers")
    logger.info(f"  - {len(vehicles)} vehicles")
    logger.info(f"  - {len(customers)} customers")
    logger.info(f"  - {len(sales_staff)} sales staff")
    logger.info(f"  - {len(service_techs)} service technicians")
    logger.info(f"  - {len(transactions)} sales transactions")
    logger.info(f"  - {len(test_drives)} test drives")
    logger.info(f"  - {len(service_appointments)} service appointments")
    logger.info(f"  - {len(financing_plans)} financing plans")
    logger.info(f"  - {len(trade_ins)} trade-ins")
    logger.info("=" * 80)
    logger.info("You can now view the knowledge graph in Neo4j Browser at http://localhost:7474")
    logger.info("Try queries like: MATCH (n) RETURN n LIMIT 100")
    logger.info("=" * 80)


async def main():
    """Main execution function"""
    logger.info("Initializing Graphiti client...")
    client = Graphiti(neo4j_uri, neo4j_user, neo4j_password)
    
    logger.info("Clearing existing data...")
    await clear_data(client.driver)
    
    logger.info("Building indices and constraints...")
    await client.build_indices_and_constraints()
    
    await ingest_dealership_data(client)
    
    await client.close()
    logger.info("Graphiti client closed. Script complete!")


if __name__ == "__main__":
    asyncio.run(main())
