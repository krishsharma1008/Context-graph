# Car Dealership Knowledge Graph Demo

## Overview

This directory contains a comprehensive car dealership data seeding script that populates Neo4j with realistic automotive data for demonstrating Graphiti's temporal knowledge graph capabilities.

## Quick Start

### 1. Run the Seeding Script

```bash
cd "/Users/krishsharma/Desktop/context graphs"
python examples/car_dealership/seed_dealership_data.py
```

**Note**: The script takes 15-30 minutes to complete as it:
- Generates 250+ entities (vehicles, customers, staff, locations)
- Creates 400+ temporal episodes
- Uses OpenAI to extract entities and relationships
- Builds a rich knowledge graph spanning 2 years of operations

### 2. View Data in Neo4j Browser

Once seeding completes, access Neo4j Browser at: **http://localhost:7474**

Login with:
- Username: `neo4j`
- Password: (your Neo4j password from `.env`)

### 3. Explore with Sample Queries

#### View All Nodes
```cypher
MATCH (n) RETURN n LIMIT 100
```

#### View Vehicle Inventory
```cypher
MATCH (n:Entity)
WHERE n.name CONTAINS 'Vehicle' OR n.summary CONTAINS 'vehicle'
RETURN n LIMIT 25
```

#### View Sales Transactions
```cypher
MATCH (e:Entity)-[r:RELATES_TO]->(c:Entity)
WHERE r.fact CONTAINS 'purchased'
RETURN e, r, c LIMIT 20
```

#### View Dealership Locations
```cypher
MATCH (n:Entity)
WHERE n.name CONTAINS 'Location' OR n.summary CONTAINS 'dealership'
RETURN n
```

#### View Service Appointments
```cypher
MATCH (n:Entity)
WHERE n.name CONTAINS 'Service' OR n.summary CONTAINS 'service'
RETURN n LIMIT 20
```

#### View Customers and Preferences
```cypher
MATCH (n:Entity)
WHERE n.name CONTAINS 'Customer'
RETURN n LIMIT 15
```

#### View Test Drives
```cypher
MATCH (n)-[r:RELATES_TO]->(m)
WHERE r.fact CONTAINS 'test drove'
RETURN n, r, m LIMIT 10
```

## Data Model

### Entities (250+ nodes)

- **110 Vehicles**: Multiple makes (Toyota, Honda, BMW, Mercedes, Ford, Tesla, Audi, Lexus), models, years, trims
- **35 Customers**: With profiles, credit scores, preferences, contact info
- **15 Sales Staff**: With specializations and performance metrics
- **10 Service Technicians**: With certifications and expertise
- **8 Manufacturers**: With warranty info and brand details
- **3 Locations**: Downtown (luxury), North Bay (new), East Bay (pre-owned)
- **30 Financing Plans**: Various terms, rates, and approval statuses

### Relationships (400+ edges)

- **LOCATED_AT**: Vehicle → Location
- **PURCHASED_BY**: Vehicle → Customer (with sale price, date, financing)
- **SOLD_BY**: Vehicle → Sales Staff
- **SERVICED_BY**: Vehicle → Service Technician
- **TEST_DROVE**: Customer → Vehicle (with feedback, interest level)
- **TRADED_IN**: Customer → Vehicle (with valuation)
- **MANUFACTURES**: Manufacturer → Vehicle
- **FINANCED_WITH**: Customer → Financing Plan
- **WORKS_AT**: Staff → Location

### Temporal Data (2024-2026)

- **50 Sales Transactions**: Purchase history with financing details
- **90+ Service Appointments**: Maintenance, repairs, inspections
- **25 Test Drives**: With customer feedback
- **18 Trade-ins**: With vehicle valuations

## Features

### Realistic Data Generation

- **VINs**: Authentic 17-character vehicle identification numbers
- **Pricing**: Market-appropriate ranges ($22k - $130k)
- **Mileage**: Age-based calculations with realistic variance
- **Features**: Context-aware feature lists based on trim level
- **Timeline**: 2-year temporal distribution for realistic patterns

### Employee Profiles

Sales staff with:
- Specializations (luxury, SUVs, EVs, first-time buyers, fleet)
- Years of experience
- Commission rates
- Location assignments

Service technicians with:
- ASE certifications
- Manufacturer certifications
- Specialized skills
- Location assignments

### Customer Profiles

- Credit scores (580-850 range)
- Budget ranges
- Vehicle preferences
- Contact information
- Purchase history

## Use Cases

### Query Capabilities

The chat interface can answer questions like:

- "What BMWs do you have in stock?"
- "Show me vehicles under $40,000"
- "Who are the top performing sales consultants?"
- "What vehicles need service this month?"
- "Which customers test drove luxury SUVs?"
- "What's the average sale price for Tesla vehicles?"
- "Show me recent trade-ins"
- "Which location has the most inventory?"

### Analysis Opportunities

- Sales performance by staff member
- Popular vehicle makes/models
- Customer preferences and trends
- Service frequency by vehicle age
- Financing approval rates
- Test drive to purchase conversion
- Trade-in value patterns
- Location-specific inventory

## Technical Details

### Script Architecture

The `seed_dealership_data.py` script uses:

1. **Data Generators**: Functions to create realistic entities
2. **RawEpisode Class**: Graphiti's bulk ingestion format
3. **Temporal References**: Timestamps spanning 2 years
4. **Async Operations**: Efficient parallel processing
5. **Progress Logging**: Track ingestion status

### Ingestion Process

1. Clear existing Neo4j data
2. Build indices and constraints
3. Generate all data structures in memory
4. Create episode objects for each entity/relationship
5. Ingest episodes sequentially with progress tracking
6. Use OpenAI for entity extraction and relationship mapping

### Performance

- **Embeddings**: OpenAI text-embedding-3-small
- **LLM**: GPT-4 for entity extraction
- **Episode Processing**: ~20-25 seconds per episode
- **Total Time**: 15-30 minutes for full dataset
- **API Calls**: ~2000+ OpenAI requests

## Integration with Chat UI

### Premium Auto Group Theme

The chat frontend has been updated with:

- **Branding**: "Premium Auto Group" - Your Intelligent Automotive Assistant
- **Color Scheme**: Dark grey and vibrant orange automotive theme
- **Visual Identity**: Car icon, professional styling

### Context Retrieval

When users ask questions, the chat:
1. Stores the query as an episode
2. Performs hybrid search (semantic + graph traversal)
3. Retrieves relevant facts from the knowledge graph
4. Generates contextual responses using retrieved data

## Maintenance

### Re-seeding Data

To clear and re-populate:

```bash
python examples/car_dealership/seed_dealership_data.py
```

The script automatically clears existing data before seeding.

### Updating Data

Modify the generator functions in `seed_dealership_data.py`:
- `generate_vehicles()`: Add more makes/models
- `generate_customers()`: Adjust customer count
- `generate_sales_transactions()`: Change transaction patterns
- `generate_service_appointments()`: Modify service types

## Troubleshooting

### Common Issues

**Script fails to connect**:
- Verify Neo4j is running: `docker ps` or check Neo4j Desktop
- Check `NEO4J_URI` in `.env` file
- Ensure password is correct

**OpenAI API errors**:
- Verify `OPENAI_API_KEY` in `.env`
- Check API quota and rate limits
- Ensure billing is set up

**Slow performance**:
- Normal! Each episode requires multiple API calls
- Monitor progress: `tail -f terminals/[script-id].txt`
- Be patient - full dataset takes 15-30 minutes

**Empty results in Neo4j**:
- Wait for script completion
- Check for errors in script output
- Verify indices were created

## Next Steps

1. **Wait for seeding to complete** (monitor terminal output)
2. **Open Neo4j Browser** (http://localhost:7474)
3. **Run sample queries** to explore the data
4. **Start chat frontend** (`cd chat_frontend && npm run dev`)
5. **Ask questions** about the dealership data

## Files in This Directory

- `seed_dealership_data.py` - Main seeding script
- `README.md` - This file

## Related Files

- `chat_backend/main.py` - Chat API with knowledge graph integration
- `chat_frontend/src/` - React UI with Premium Auto Group theme
- `dev_documentation.txt` - Comprehensive project documentation

## Support

For issues or questions:
- Check `dev_documentation.txt` for detailed documentation
- Review Neo4j Browser for data verification
- Monitor script logs for error messages
