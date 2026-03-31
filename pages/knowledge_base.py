import streamlit as st
import html


CATEGORIES = {
    "Crop Production": {
        "icon": "🌾",
        "color": "#16a34a",
        "articles": [
            {
                "title": "Maize Farming in Kenya — Complete Guide",
                "content": """**Best Varieties:** H614, H629, H513 (highlands); DH04 (mid-altitude); Katumani (lowlands)

**Planting:** Plant at onset of rains. Spacing: 75cm × 30cm (44,444 plants/ha). Seed rate: 25kg/ha. Plant 2 seeds per hole at 5-7cm depth.

**Fertilizer:** Apply DAP at planting (50kg/ha) and CAN at knee height (50kg/ha). Top-dress again at tasseling if possible.

**Pest Management:** Scout for Fall Armyworm weekly. Use push-pull technology with Desmodium and Napier grass.

**Harvest:** At 90-120 days when kernels are hard and husks dry. Dry to 13% moisture before storage. Use PICS bags to prevent weevil damage.

**Expected Yield:** 15-25 bags (90kg) per acre with good management.""",
            },
            {
                "title": "Tomato Farming — Greenhouse & Open Field",
                "content": """**Varieties:** Anna F1, Tylka F1 (determinate); Kilele F1, Rio Grande (open field)

**Nursery:** Start seeds in trays with sterilized media. Transplant at 4-6 true leaf stage (21-28 days).

**Spacing:** 60cm × 45cm. Use drip irrigation for efficiency. Stake or trellis indeterminate varieties.

**Disease Prevention:** Rotate crops (3-year cycle). Avoid overhead watering. Apply copper fungicide preventively.

**Key Diseases:** Early blight, late blight, bacterial wilt. Remove infected plants immediately.

**Marketing:** Target 40-60 tonnes/acre in greenhouse. Grade before selling — Grade 1 fetches 2-3× premium.""",
            },
            {
                "title": "Potato Production Best Practices",
                "content": """**Certified Seed:** Use only certified seed potatoes. Key varieties: Shangi, Kenya Mpya, Dutch Robijn, Tigoni.

**Soil Preparation:** Deep plough, make ridges 30cm high. Potato requires well-drained, loamy soil. pH 5.5-6.5.

**Planting:** Space 75cm between rows, 30cm within row. Depth: 10-15cm. Apply 200kg DAP/ha at planting.

**Earthing Up:** Hill up twice — at 15cm and 30cm plant height. This prevents green tubers.

**Diseases:** Late blight is #1 threat. Apply mancozeb or metalaxyl every 7-14 days during wet weather.

**Harvest:** 90-120 days. Cure tubers for 10 days in shade before storage. Store in diffused light stores.""",
            },
        ],
    },
    "Soil Health": {
        "icon": "🏔️",
        "color": "#92400e",
        "articles": [
            {
                "title": "Understanding Your Soil — Testing & Amendment",
                "content": """**Why Test:** Soil testing prevents over/under-fertilization, saves money, and protects the environment.

**Where to Test:** KALRO, University of Nairobi Soil Lab, or accredited private labs. Cost: KES 1,500-3,000.

**Key Parameters:** pH, Nitrogen, Phosphorus, Potassium, Organic Carbon, CEC, Micronutrients.

**pH Correction:** If pH < 5.5, apply agricultural lime (1-2 tonnes/ha). If pH > 7.5, apply sulfur or gypsum.

**Organic Matter:** Target >3% organic carbon. Add compost (10 tonnes/ha), manure, or incorporate crop residues.

**Sampling:** Take 15-20 sub-samples at 0-20cm depth using zigzag pattern. Mix well, submit 500g to lab.""",
            },
            {
                "title": "Composting & Organic Fertilizer Production",
                "content": """**Materials:** Farm waste (crop residues, manure, kitchen waste), alternating green (nitrogen) and brown (carbon) layers.

**Method:** Build heap 1.5m wide × 1.5m high. Alternate 15cm layers: brown + green + thin soil. Moisten each layer.

**Management:** Turn every 2-3 weeks. Maintain moisture (squeeze test — few drops). Ready in 2-3 months.

**Application:** Apply 5-10 tonnes/ha. Mix into topsoil before planting. Excellent for vegetable gardens.

**Liquid Manure:** Soak 50kg manure in 200L water for 2 weeks. Strain and dilute 1:5 for foliar spray.

**Benefits:** Improves soil structure, water retention, microbial activity, and provides slow-release nutrients.""",
            },
        ],
    },
    "Water Management": {
        "icon": "💧",
        "color": "#0ea5e9",
        "articles": [
            {
                "title": "Drip Irrigation — Setup & Management",
                "content": """**Components:** Water source → Filter → Mainline → Sub-mainline → Laterals → Drippers.

**Cost:** Basic kit for 1/8 acre: KES 15,000-25,000. Gravity-fed systems reduce pump costs.

**Advantages:** 30-50% water savings vs sprinkler. Reduces disease (dry foliage). Enables fertigation.

**Maintenance:** Flush lines monthly. Clean filters weekly. Replace drippers every 2-3 seasons.

**Fertigation:** Inject soluble fertilizers through drip system. Apply small doses frequently (weekly).

**Scheduling:** Water when soil moisture reaches 50% of field capacity. Morning watering is most efficient.""",
            },
            {
                "title": "Rainwater Harvesting for Farms",
                "content": """**Roof Catchment:** 1mm rainfall on 100m² roof = 100 litres. A 1,000m² roof can collect 1,000m³/year.

**Storage Options:** Ferrocement tanks (KES 30-50/litre capacity), plastic tanks, lined earth dams, rock catchments.

**Dam Construction:** Select clay soil sites. Compact in 15cm layers. Line with heavy-gauge polythene if porous.

**Sand Dams:** Build across seasonal rivers. Water stored in sand body for dry season extraction.

**Water Quality:** Screen roof gutters. Install first-flush diverters. Treat with chlorine for drinking.

**Cost Recovery:** A 50,000L tank enables dry-season vegetable production worth KES 200,000+ per season.""",
            },
        ],
    },
    "Market & Business": {
        "icon": "💰",
        "color": "#7c3aed",
        "articles": [
            {
                "title": "Value Addition & Agro-Processing",
                "content": """**Why Add Value:** Raw produce prices fluctuate. Processed products have longer shelf life and higher margins.

**Simple Options:** Drying (fruits, vegetables), milling (flour), roasting (coffee, nuts), packaging (herbs, spices).

**Equipment:** Solar dryers (KES 15,000-50,000), manual milling machines, sealing machines (KES 5,000-15,000).

**Licensing:** Get County health permit, KEBS standardization mark, and Kenya Dairy Board license (for dairy).

**Marketing:** Brand your products. Use social media. Target supermarkets, hotels, and export markets.

**Groups:** Form cooperatives for collective bargaining, shared equipment, and bulk purchasing power.""",
            },
            {
                "title": "Record Keeping for Farm Profitability",
                "content": """**Essential Records:** Production records, financial records (income/expenses), labour records, inventory.

**Farm Diary:** Daily activities log. Include dates, activities, inputs used, quantities, and costs.

**Financial Records:** Track ALL expenses (seeds, fertilizer, labour, transport). Track ALL sales (quantity, price, buyer).

**Analysis:** Calculate gross margin per enterprise. Identify most profitable crops/livestock.

**Tools:** This AgriShield AI app, simple notebooks, or Excel spreadsheets. The key is consistency.

**Tax Benefits:** Good records enable accurate tax filing and accessing agricultural loans/subsidies.""",
            },
        ],
    },
    "Climate & Weather": {
        "icon": "🌤️",
        "color": "#0284c7",
        "articles": [
            {
                "title": "Climate-Smart Agriculture for Kenya",
                "content": """**What Is CSA:** Agricultural practices that increase productivity, enhance resilience, and reduce greenhouse gases.

**Practices:** Conservation agriculture (minimum tillage, mulching, rotation), agroforestry, water harvesting.

**Drought Crops:** Sorghum, millet, cowpeas, green grams, cassava — these tolerate low rainfall better than maize.

**Agroforestry:** Plant Grevillea, Calliandra, or fruit trees on boundaries. Provides fodder, fuel, and income.

**Soil Carbon:** Keep soil covered year-round. Use cover crops (mucuna, lablab) during fallow periods.

**Insurance:** Explore index-based crop insurance (e.g., ACRE Africa) to protect against weather risks.""",
            },
        ],
    },
    "Livestock Care": {
        "icon": "🐄",
        "color": "#b45309",
        "articles": [
            {
                "title": "Dairy Farming — Maximizing Milk Production",
                "content": """**Feed:** A dairy cow needs 3% of body weight in dry matter daily. Mix: Napier grass (ad lib) + 2kg dairy meal per 3L milk above 5L.

**Water:** Provide clean water ad lib. A cow drinks 40-60L/day. More in hot weather.

**Breeding:** Use AI (artificial insemination) for genetic improvement. Breed 60-90 days post-calving.

**Health:** Deworm every 3 months. Spray/dip for ticks weekly in tick-prone areas. Vaccinate for FMD, ECF, Brucellosis.

**Hygiene:** Clean udder before milking. Use teat dip after milking. Cool milk to 4°C within 1 hour.

**Records:** Track daily milk yield per cow. Cull cows producing below 8L/day (for Friesian crosses).""",
            },
            {
                "title": "Poultry Farming — Layers & Broilers",
                "content": """**Housing:** 1 bird per 2 sq ft (layers). Deep litter system with wood shavings. Good ventilation essential.

**Feeding:** Chick mash (0-8 weeks) → Growers mash (8-18 weeks) → Layers mash (18+ weeks). Provide grit and calcium.

**Vaccination:** Day 1: Marek's. Week 1: Newcastle + Gumboro. Week 3: Gumboro booster. Week 8: Fowl Pox.

**Egg Production:** Peak at 25-35 weeks (90%+ production). Provide 16 hours of light daily.

**Broilers:** Market weight (2kg) in 35-42 days. Feed conversion ratio target: 1.7:1.

**Common Diseases:** Newcastle, coccidiosis, chronic respiratory disease. Biosecurity is key to prevention.""",
            },
        ],
    },
}


def show_knowledge_base():
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%); border-radius: 16px; padding: 2rem; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0 0 0.5rem; font-family: 'Poppins', sans-serif; font-size: 1.8rem;">Knowledge Base</h1>
        <p style="margin: 0; opacity: 0.9;">Expert farming guides, best practices, and learning resources for Kenyan agriculture</p>
    </div>
    """, unsafe_allow_html=True)

    search = st.text_input("🔍 Search articles...", placeholder="e.g., maize planting, drip irrigation, dairy farming...")

    cols = st.columns(3)
    for i, (cat_name, cat_data) in enumerate(CATEGORIES.items()):
        with cols[i % 3]:
            count = len(cat_data["articles"])
            st.markdown(f"""
            <div style="border: 2px solid {cat_data['color']}33; border-radius: 12px; padding: 1rem; margin-bottom: 0.75rem; text-align: center;">
                <span style="font-size: 2rem;">{cat_data['icon']}</span>
                <p style="margin: 0.3rem 0 0; font-weight: 600; color: {cat_data['color']};">{html.escape(cat_name)}</p>
                <p style="margin: 0; font-size: 0.82rem; color: var(--text-muted);">{count} article{'s' if count != 1 else ''}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    for cat_name, cat_data in CATEGORIES.items():
        articles = cat_data["articles"]

        if search:
            search_lower = search.lower()
            articles = [a for a in articles if search_lower in a["title"].lower() or search_lower in a["content"].lower()]

        if not articles:
            continue

        st.markdown(f"""
        <h2 style="display: flex; align-items: center; gap: 0.5rem; margin: 1.5rem 0 0.75rem;">
            <span style="font-size: 1.3rem;">{cat_data['icon']}</span>
            {html.escape(cat_name)}
        </h2>
        """, unsafe_allow_html=True)

        for article in articles:
            with st.expander(f"📄 {article['title']}", expanded=False):
                st.markdown(article["content"])

    if search:
        total_results = sum(
            len([a for a in cat["articles"] if search.lower() in a["title"].lower() or search.lower() in a["content"].lower()])
            for cat in CATEGORIES.values()
        )
        if total_results == 0:
            st.warning("No articles found. Try different search terms or browse the categories above.")
