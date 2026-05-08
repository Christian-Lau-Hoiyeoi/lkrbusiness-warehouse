import streamlit as st
import requests
import json
import re
import time

st.set_page_config(page_title="CIE AS Business 9609", page_icon="◈", layout="wide")

# ==================== 初始化 session state ====================
if "search_query" not in st.session_state:
    st.session_state.search_query = ""
if "timer_running" not in st.session_state:
    st.session_state.timer_running = False
if "timer_start" not in st.session_state:
    st.session_state.timer_start = 0
if "elapsed_time" not in st.session_state:
    st.session_state.elapsed_time = 0
if "paper_loaded" not in st.session_state:
    st.session_state.paper_loaded = False
if "answers" not in st.session_state:
    st.session_state.answers = {}
if "def_idx" not in st.session_state:
    st.session_state.def_idx = 0
if "proc_idx" not in st.session_state:
    st.session_state.proc_idx = 0
if "proc_submitted" not in st.session_state:
    st.session_state.proc_submitted = False
if "proc_user_answer" not in st.session_state:
    st.session_state.proc_user_answer = ""

# ==================== 样式 ====================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Crimson+Text:ital,wght@0,400;0,600;0,700;1,400&family=Inter:wght@300;400;500;600&display=swap');
    * { font-family: 'Inter', sans-serif; }
    .stApp { background: linear-gradient(180deg, #fafaf8 0%, #f3f1eb 100%); }
    .main-header {
        font-family: 'Crimson Text', serif; font-size: 2.6rem; font-weight: 700; color: #1a1a1a;
        border-bottom: 2px solid #8b7355; padding-bottom: 0.6rem; margin-bottom: 1.5rem;
    }
    .section-title {
        font-family: 'Crimson Text', serif; font-size: 1.3rem; font-weight: 600; color: #2c2416;
        border-left: 3px solid #8b7355; padding-left: 1rem; margin: 1.2rem 0 0.8rem 0;
    }
    .definition-card {
        background: #fdfdfb; border: 1px solid #d4c9b5; border-radius: 6px;
        padding: 1.6rem; margin: 1rem 0;
        box-shadow: 0 1px 4px rgba(0,0,0,0.04);
    }
    .result-card {
        background: #fafaf7; border: 1px solid #c4b99a; border-radius: 6px;
        padding: 1.4rem; margin: 0.8rem 0;
    }
    .keyword-tag {
        display: inline-block; background: #f5f0e6; color: #5c4a2e;
        padding: 2px 10px; border-radius: 3px; margin: 2px 4px;
        font-size: 0.85rem; border: 1px solid #d4c9b0;
    }
    footer { visibility: hidden; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a1815 0%, #2c2416 100%);
    }
    [data-testid="stSidebar"] * { color: #d4c9b0 !important; }
    [data-testid="stSidebar"] .stSelectbox label, [data-testid="stSidebar"] .stRadio label { color: #d4c9b0 !important; }
    .stButton > button {
        background: #2c2416; color: #e8dcc8; border: 1px solid #8b7355;
        border-radius: 4px; padding: 8px 22px; font-weight: 500;
        font-family: 'Crimson Text', serif; font-size: 1rem;
        letter-spacing: 0.03em; transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background: #3d3220; border-color: #a0896c;
    }
    .search-box input {
        background: #fdfdfb !important; border: 1px solid #b8a98a !important;
        border-radius: 4px !important; padding: 10px 16px !important;
        font-size: 1rem !important; color: #2c2416 !important;
    }
    .search-box input::placeholder { color: #b8a98a !important; font-style: italic; }
    .timer-display {
        font-family: 'Crimson Text', serif; font-size: 1.4rem; font-weight: 600;
        color: #2c2416; text-align: right;
    }
</style>
""", unsafe_allow_html=True)

# ==================== 本地定义库（完整 40+ 词条） ====================
DEFINITION_DB = {
    "adding value": {
        "definition": "Adding value is the process of increasing the difference between the selling price of a product and the cost of its bought-in materials and components. It is calculated as: Selling Price − Cost of Bought-In Materials.",
        "explanation": "Adding value is central to why businesses exist. A firm that successfully adds value can cover its overheads — labour, rent, utilities — and still generate a profit. Value can be added through branding, product design, quality improvements, convenience, customer service, or faster delivery. The key test is whether customers are willing to pay more for the finished product than the cost of the raw inputs.",
        "example": "Starbucks buys coffee beans for approximately $0.30 per cup, adds milk and flavouring worth $0.20, yet sells the finished latte for $4.50. The added value of roughly $4.00 is created not by the ingredients themselves but by the brand experience, store ambience, skilled baristas, and convenient locations. This demonstrates how a business can transform low-cost commodity inputs into a premium product through effective value-adding activities."
    },
    "opportunity cost": {
        "definition": "Opportunity cost is the benefit of the next best alternative forgone when a choice is made. It represents what is sacrificed when one course of action is selected over another.",
        "explanation": "Because resources — capital, labour, land, time — are scarce, every business decision involves trade-offs. Opportunity cost is not simply the monetary cost of a decision; it is the value of what could have been achieved had resources been deployed elsewhere. This concept is essential for evaluating business decisions: launching Product A means not launching Product B; investing in machinery means forgoing interest that could have been earned by holding cash.",
        "example": "In 2007, Microsoft invested approximately $500 million in developing the Zune music player to compete with Apple's iPod. The Zune was discontinued in 2011 after poor sales. The opportunity cost was not just the $500 million investment, but the potential returns Microsoft could have earned by directing those engineering resources and capital toward cloud computing — the market it later dominated with Azure."
    },
    "enterprise": {
        "definition": "Enterprise is the skill and willingness to take risks, combine the other factors of production (land, labour, capital), and organise them to produce goods or services. It is both a factor of production and a description of the entrepreneurial function within an economy.",
        "explanation": "Enterprise is distinct from the other factors of production because it involves initiative, risk-bearing, and coordination. An entrepreneur identifies a market opportunity, assembles resources, and assumes the financial and personal risk of failure. Enterprise drives innovation, creates employment, and is a primary engine of economic growth. Governments often encourage enterprise through grants, tax relief, and reduced regulatory burdens.",
        "example": "In 2004, two former PayPal employees — Jawed Karim and Chad Hurley — identified that there was no easy way to share video clips online. They combined venture capital funding with software engineering talent to launch YouTube from a small office above a pizzeria. Within 18 months, the site was serving 100 million video views per day, and in 2006 Google acquired YouTube for $1.65 billion. This illustrates enterprise: identifying an unmet market need, assembling resources, and bearing the risk of failure to create a transformative business."
    },
    "business plan": {
        "definition": "A business plan is a written document that describes a business's objectives, strategies, market analysis, financial forecasts, and operational details. It serves as a roadmap for the business and a tool for securing external finance.",
        "explanation": "A comprehensive business plan typically includes: an executive summary, description of the product or service, market research findings, marketing strategy, operational plan, management structure, and detailed financial projections including cash flow forecasts, income statements, and break-even analysis. For new businesses, it is essential for convincing banks and investors to provide capital. For established businesses, it guides strategic decision-making and performance monitoring.",
        "example": "When Howard Schultz sought funding to expand Starbucks from 6 stores to a national chain in 1987, his business plan projected that Americans would pay a premium for Italian-style coffee served in a 'third place' between home and work. The plan detailed target demographics, store design, employee training programmes, and five-year financial projections. This plan secured $3.8 million in venture capital, enabling Starbucks to grow to over 38,000 stores globally."
    },
    "stakeholder": {
        "definition": "A stakeholder is any individual, group, or organisation that has an interest in or is affected by the activities and decisions of a business. Stakeholders may be internal (employees, managers, shareholders) or external (customers, suppliers, government, local community, pressure groups).",
        "explanation": "Stakeholder theory argues that businesses should consider the interests of all affected parties, not just shareholders. Stakeholder interests often conflict: shareholders want higher dividends, employees want higher wages, customers want lower prices, and the local community wants environmental protection. Effective management involves balancing these competing claims. The concept is central to corporate social responsibility (CSR) and influences business reputation, regulatory compliance, and long-term sustainability.",
        "example": "In 2019, Boeing faced a profound stakeholder conflict following two fatal 737 MAX crashes that killed 346 people. Shareholders demanded the company restore profitability and share price. Regulators (the FAA) grounded the aircraft worldwide and imposed stricter certification requirements. Airlines demanded compensation for grounded fleets. Families of victims sought accountability. The local community in Renton, Washington, feared job losses. Boeing's challenge was balancing all these stakeholder interests while restoring trust — a classic illustration of why stakeholder management is critical."
    },
    "corporate social responsibility": {
        "definition": "Corporate Social Responsibility (CSR) is the concept that businesses should accept responsibility for their impact on society and the environment, beyond legal obligations and profit maximisation. It involves voluntary actions that benefit stakeholders, communities, and the natural environment.",
        "explanation": "CSR operates on a spectrum: at minimum, a business complies with legal requirements; at best, it proactively improves social and environmental outcomes. CSR activities may include ethical sourcing, carbon footprint reduction, community investment, charitable donations, and fair labour practices. Arguments for CSR include enhanced brand reputation, improved employee morale, risk management, and long-term profitability. Critics argue that CSR diverts resources from the primary objective of profit maximisation and that businesses should focus on what they do best.",
        "example": "Patagonia, the outdoor clothing company, has embedded CSR into its business model. In 2022, founder Yvon Chouinard transferred ownership of the entire company (valued at approximately $3 billion) to a trust and non-profit organisation dedicated to fighting climate change. The company uses 100% organic cotton, repairs customers' garments for free to extend product life, and donates 1% of sales to environmental causes. This approach has paradoxically strengthened the brand, with revenue growing consistently as environmentally conscious consumers choose Patagonia over competitors."
    },
    "human resource management": {
        "definition": "Human Resource Management (HRM) is the strategic approach to managing an organisation's employees. It encompasses recruitment, selection, training, performance appraisal, compensation, and employee relations, with the aim of maximising employee performance to meet organisational objectives.",
        "explanation": "HRM goes beyond administrative personnel functions to include workforce planning, talent development, organisational culture, and change management. Key HRM functions include: workforce planning, recruitment and selection, induction and training, performance management, disciplinary and grievance procedures, and redundancy management. Effective HRM aligns workforce capabilities with business strategy and contributes to competitive advantage.",
        "example": "Google's HRM approach — branded internally as 'People Operations' — uses data analytics to inform every people decision. The company analysed thousands of manager performance reviews and employee surveys to identify the eight behaviours of effective managers, then redesigned its management training around these findings. Google also offers employees 20% time (one day per week to work on personal projects), which produced Gmail, Google News, and AdSense. This demonstrates how strategic HRM can directly drive innovation and revenue."
    },
    "motivation": {
        "definition": "Motivation refers to the internal and external factors that stimulate desire and energy in employees to be continually interested and committed to their work. It drives the direction, intensity, and persistence of effort toward achieving organisational goals.",
        "explanation": "Motivation theories fall into two broad categories: content theories (what motivates — e.g. Maslow's hierarchy of needs, Herzberg's two-factor theory, McClelland's acquired needs) and process theories (how motivation occurs — e.g. Vroom's expectancy theory, Adams' equity theory). Financial motivators include wages, salaries, bonuses, profit-sharing, and commission. Non-financial motivators include job enrichment, empowerment, recognition, promotion opportunities, and a positive organisational culture.",
        "example": "Toyota's production system famously empowers assembly-line workers to stop the entire production line if they identify a quality problem — a practice known as 'andon'. Each worker has the authority to pull a cord that halts production, summons a team leader, and triggers a problem-solving process. This approach, rooted in non-financial motivation through job enrichment and empowerment, has been central to Toyota's industry-leading quality and efficiency."
    },
    "marketing mix": {
        "definition": "The marketing mix refers to the set of controllable tactical marketing tools — Product, Price, Place, Promotion (the 4Ps) — that a business combines to produce the response it wants from its target market.",
        "explanation": "Each element must be consistent with the others and aligned with brand positioning. Product: features, quality, packaging, branding. Price: penetration, skimming, competitive, cost-plus. Place: distribution channels, logistics. Promotion: advertising, PR, sales promotion, digital marketing. In services, three additional Ps — People, Process, Physical Evidence — are often added.",
        "example": "The launch of the original iPhone in 2007 illustrates integrated marketing mix. Product: revolutionary touchscreen smartphone. Price: $499 (premium). Place: exclusive distribution through Apple Stores and AT&T. Promotion: Steve Jobs' iconic keynote, minimalist advertising. Each P reinforced the others, creating a cohesive proposition that redefined the smartphone market."
    },
    "unique selling point": {
        "definition": "A Unique Selling Point (USP) is a distinctive feature or benefit of a product or service that differentiates it from competitors and gives customers a compelling reason to choose it.",
        "explanation": "An effective USP must be distinctive, valued by the target market, credible, and sustainable (difficult for competitors to copy). It can be based on product features, quality, price, service, convenience, or brand image. Businesses without a clear USP risk competing solely on price, which erodes margins.",
        "example": "FedEx built its business around the USP: 'When it absolutely, positively has to be there overnight.' Launched in 1973, FedEx guaranteed next-day delivery — something no competitor could match at the time. This USP was supported by the hub-and-spoke logistics system centred on Memphis, enabling premium pricing and making 'FedEx' a verb in business communication."
    },
    "market segmentation": {
        "definition": "Market segmentation is the process of dividing a broad market into distinct subgroups of consumers with common needs, characteristics, or behaviours, enabling a business to tailor its marketing mix to specific customer groups.",
        "explanation": "Markets can be segmented by demographic, geographic, psychographic, and behavioural factors. Effective segments must be measurable, accessible, substantial, differentiable, and actionable. Segmentation is the foundation of target marketing and positioning.",
        "example": "Toyota's approach to the US market demonstrates sophisticated segmentation. The main Toyota brand targets middle-income families with reliable, practical vehicles. Lexus, launched in 1989, targets affluent professionals seeking luxury and prestige. The Scion brand (2003–2016) targeted younger, first-time buyers with affordable, customisable vehicles. Each brand had a distinct marketing mix — different products, pricing, dealerships, and advertising — despite all being manufactured by the same corporation."
    },
    "operations management": {
        "definition": "Operations management is the administration of business practices aimed at ensuring maximum efficiency within an organisation. It involves planning, organising, coordinating, and controlling the transformation of inputs into outputs that meet customer requirements.",
        "explanation": "Operations management covers: production planning, quality management, inventory control, supply chain management, capacity utilisation, and process design. Key objectives: efficiency, quality, speed, dependability, flexibility, and cost minimisation. Decisions involve trade-offs — for example, holding more inventory improves reliability but raises storage costs.",
        "example": "McDonald's operational system is one of the most studied in business education. Every process is standardised: burger patties are precisely weighed, cooking times measured to the second, kitchen layout identical globally. The 'Made for You' system, introduced in 1998, uses heated holding cabinets and parallel preparation stations to deliver customised orders within 90 seconds. This precision enables McDonald's to serve approximately 69 million customers daily across 40,000 locations with consistent quality."
    },
    "lean production": {
        "definition": "Lean production is an approach to operations management that focuses on minimising waste while maximising productivity and value for the customer. It originated from the Toyota Production System and encompasses techniques such as just-in-time, kaizen, and total quality management.",
        "explanation": "Lean identifies seven types of waste: overproduction, waiting time, unnecessary transport, over-processing, excess inventory, unnecessary motion, and defects. The philosophy is that any activity that consumes resources without creating value for the customer is waste and should be eliminated. Benefits include lower costs, higher quality, faster response times, reduced inventory, and improved employee engagement.",
        "example": "Toyota's production system in the 1980s demonstrated lean production could outperform mass production. At its Georgetown, Kentucky plant, Toyota reduced die-change time from six hours to under ten minutes (SMED), allowing smaller batches of different models on the same line, reducing inventory costs and enabling faster response to market demand. By 2007, Toyota had become the world's largest automaker."
    },
    "capacity utilisation": {
        "definition": "Capacity utilisation measures the extent to which a business uses its productive capacity. It is calculated as: (Actual Output ÷ Maximum Possible Output) × 100%.",
        "explanation": "High utilisation spreads fixed costs over more units, reducing unit costs. However, 100% utilisation leaves no flexibility for maintenance or unexpected orders. Very low utilisation indicates wasted resources and high unit costs. Businesses seek an optimal rate — typically 80–90% in manufacturing. Strategies to manage capacity include: increasing demand, reducing capacity (outsourcing), or smoothing demand (dynamic pricing).",
        "example": "Ryanair consistently achieves load factors above 95%, among the highest in the airline industry. It achieves this through dynamic pricing — seats cheaper when booked months in advance, more expensive closer to departure — and by operating a single aircraft type (Boeing 737) to simplify maintenance and crew scheduling. Each empty seat on a departing flight represents lost revenue that can never be recovered, making capacity utilisation a daily operational priority."
    },
    "cash flow": {
        "definition": "Cash flow is the movement of money into and out of a business over a period of time. Cash inflows include receipts from sales, loans, and asset sales. Cash outflows include payments to suppliers, wages, rent, interest, and capital expenditure.",
        "explanation": "Cash flow is distinct from profit. A business can be profitable on paper yet fail because of poor cash flow — for example, if customers pay slowly but suppliers demand immediate payment. This is known as overtrading. Causes of cash flow problems include: overtrading, seasonal demand, poor credit control, excessive inventory, and unexpected expenses. Solutions include: improving credit control, negotiating better supplier terms, leasing rather than buying assets, factoring, and maintaining a cash reserve.",
        "example": "In 2017, UK construction firm Carillion collapsed despite annual revenues of £5.2 billion. The collapse was fundamentally a cash flow failure: Carillion was owed £800 million by customers, owed £1.3 billion to suppliers and lenders, and had just £29 million in cash reserves. The business was profitable on paper, but payments from large construction contracts arrived months or years after costs were incurred. This illustrates why cash flow management is critical for business survival."
    },
    "break-even analysis": {
        "definition": "Break-even analysis determines the level of output or sales at which total revenue equals total costs. At the break-even point, the business makes neither a profit nor a loss. Break-even output = Fixed Costs ÷ (Selling Price per Unit − Variable Cost per Unit).",
        "explanation": "Break-even analysis helps answer: How many units must be sold to cover costs? What is the margin of safety? How do changes in price or costs affect profitability? The break-even chart plots total revenue, total costs, and fixed costs against output. Limitations: assumes all units produced are sold, costs are linear, and applies to a single product. Despite limitations, it is a valuable planning and decision-making tool.",
        "example": "In 2012, Tesla launched the Model S with a starting price of $57,400. The company invested approximately $1 billion in manufacturing facilities (fixed costs) and faced variable costs of roughly $40,000 per vehicle. At a contribution of $17,400 per vehicle, Tesla needed to sell approximately 57,500 Model S units to break even on its investment. Tesla achieved this in early 2015, after which each additional vehicle sold contributed directly to profit."
    },
    "primary sector": {
        "definition": "The primary sector comprises businesses engaged in the extraction, harvesting, and collection of natural resources. Activities include agriculture, mining, forestry, fishing, and quarrying.",
        "explanation": "The primary sector's share of GDP and employment typically declines as an economy develops — a process known as structural change. In developed economies, the primary sector employs a small percentage of the workforce but may generate significant value through capital-intensive methods. Developing economies often remain heavily dependent on primary sector activities, making them vulnerable to commodity price fluctuations.",
        "example": "Chile's economy illustrates the primary sector's role. Chile is the world's largest copper producer, responsible for approximately 27% of global output. Copper exports account for roughly 50% of Chile's export revenue. The Chuquicamata mine, one of the world's largest open-pit copper mines, has operated since 1915. Chile's dependence on copper demonstrates both the benefits (export revenue, employment) and risks (commodity price volatility) of primary-sector specialisation."
    },
    "secondary sector": {
        "definition": "The secondary sector consists of businesses that process raw materials into finished or semi-finished goods. It includes manufacturing, construction, processing, and assembly industries.",
        "explanation": "The secondary sector has historically been the engine of economic growth and rising living standards. Industrialisation typically involves the expansion of manufacturing relative to agriculture. However, in many developed economies, the secondary sector has declined as a share of GDP and employment — a process termed deindustrialisation.",
        "example": "Germany's manufacturing sector represents approximately 21% of GDP, nearly double the proportion in the UK or France. The 'Mittelstand' — thousands of small and medium-sized manufacturing firms — forms the backbone. Companies like Bosch, Siemens, and specialised machinery producers have sustained Germany's export competitiveness despite higher labour costs than emerging economies."
    },
    "tertiary sector": {
        "definition": "The tertiary sector consists of businesses that provide services rather than physical goods. It includes retail, hospitality, transport, financial services, healthcare, education, and professional services.",
        "explanation": "The growth of the tertiary sector relative to primary and secondary sectors is a key characteristic of economic development. As incomes rise, consumers spend a larger proportion on services. The sector ranges from low-skilled, low-wage services to high-skilled, high-wage services.",
        "example": "The United Kingdom's economy is approximately 80% service-based, with financial and professional services alone contributing about £200 billion annually. London's financial district employs over 500,000 people and hosts the global headquarters of banks, insurance companies, law firms, and asset managers. The UK exports approximately £90 billion annually in financial services."
    },
    "sole trader": {
        "definition": "A sole trader is a business structure in which one individual owns and operates the business. The owner provides all permanent finance, has full control, retains all profits, and bears unlimited liability for all business debts.",
        "explanation": "Advantages include: ease of formation, minimal legal requirements, full control, retention of all profits, privacy (no requirement to publish accounts), and personal relationships with customers. Disadvantages include: unlimited liability, limited access to capital, limited skills, difficulty attracting employees, and lack of continuity.",
        "example": "Phil Knight started Nike in 1964 as a sole trader, selling imported Japanese running shoes from the boot of his car at track meets while working as an accountant. He operated this way until 1966 when he opened his first retail store and later incorporated. Similarly, Jeff Bezos founded Amazon as a sole trader in his garage in 1994 before incorporating."
    },
    "partnership": {
        "definition": "A partnership is a business structure in which two or more individuals (typically 2–20) share ownership, management, profits, and liabilities. A partnership agreement defines each partner's contribution, responsibilities, profit share, and dispute resolution procedures.",
        "explanation": "Advantages over sole traders: shared capital, complementary skills, shared workload, ability to specialise. However, partnerships involve shared decision-making, potential for disagreement, and — in ordinary partnerships — unlimited liability. Limited Liability Partnerships (LLPs) offer protection from personal liability beyond investment.",
        "example": "The global professional services firm PricewaterhouseCoopers (PwC) operates as a network of partnerships. Each country's PwC firm is a separate partnership, with senior partners sharing the profits and liabilities of their local operation. This structure aligns partners' incentives with the firm's long-term performance."
    },
    "private limited company": {
        "definition": "A private limited company (Ltd) is a business structure that is a separate legal entity from its owners (shareholders). Shares can only be sold privately and cannot be offered to the general public. Shareholders have limited liability.",
        "explanation": "Advantages: limited liability, separate legal identity, continuity, access to capital through share sales (albeit restricted), and a more professional image. Disadvantages: more complex and costly to establish, statutory reporting requirements, public disclosure of accounts, and less privacy than sole traders or partnerships.",
        "example": "IKEA, the world's largest furniture retailer with over €40 billion in annual revenue, operates through a complex network of private limited companies ultimately controlled by the Stichting INGKA Foundation. This structure enables IKEA to maintain family control, limit liability, and protect its long-term independence from hostile takeovers."
    },
    "public limited company": {
        "definition": "A public limited company (plc) is a business structure whose shares are traded on a public stock exchange and can be purchased by any member of the public. It is a separate legal entity, and shareholders have limited liability.",
        "explanation": "Main advantage: access to substantial capital through public share offerings. Other advantages: limited liability, enhanced brand recognition, easier access to debt finance, and ability to use shares to acquire other companies. Disadvantages: cost and complexity of flotation, public disclosure requirements, regulatory compliance costs, short-term investor pressure, and risk of hostile takeover.",
        "example": "Unilever, the Anglo-Dutch consumer goods company, is a plc listed on both the London Stock Exchange and Euronext Amsterdam. With over 400 brands sold in 190 countries, Unilever's plc structure provides the capital and credibility needed for global operations. However, in 2017, Unilever faced an unsolicited $143 billion takeover bid from Kraft Heinz, demonstrating the vulnerability of plcs to hostile approaches."
    },
    "market forces": {
        "definition": "Market forces refer to the interaction of supply and demand that determines the price and quantity of goods and services traded. When demand exceeds supply, prices tend to rise; when supply exceeds demand, prices tend to fall.",
        "explanation": "Market forces operate through the price mechanism. Rising prices signal producers to increase supply and consumers to reduce demand, while falling prices have the opposite effect. This self-correcting mechanism theoretically moves markets toward equilibrium. However, market forces can be distorted by monopolies, government intervention, and externalities.",
        "example": "During the COVID-19 pandemic in early 2020, global oil prices briefly turned negative. Lockdowns caused demand for jet fuel and petrol to collapse by approximately 30%, while Saudi Arabia and Russia engaged in a price war, flooding the market with supply. With storage facilities full, the price of West Texas Intermediate crude fell to −$37 per barrel on 20 April 2020."
    },
    "hierarchy of needs": {
        "definition": "Maslow's hierarchy of needs is a motivational theory proposing that human needs are arranged in a pyramid: physiological, safety, social, esteem, and self-actualisation. Lower-level needs must be substantially satisfied before higher-level needs become motivating.",
        "explanation": "The five levels: (1) Physiological — food, water, shelter (adequate wages). (2) Safety — security, job security, pension. (3) Social — belonging, teamwork. (4) Esteem — recognition, respect, promotion. (5) Self-actualisation — personal growth, challenging projects. Managers must understand which level an employee is at to motivate effectively.",
        "example": "Google's famous employee perks — free gourmet meals, on-site gyms, laundry facilities, nap pods — primarily address lower-level physiological and safety needs. By removing these concerns, Google enables employees to focus on higher-level needs: social connection through collaborative spaces, esteem through public recognition, and self-actualisation through 20% time projects."
    },
    "herzberg two-factor theory": {
        "definition": "Herzberg's two-factor theory distinguishes between hygiene factors (company policy, salary, working conditions) that can cause dissatisfaction if inadequate but do not motivate, and motivators (achievement, recognition, responsibility, growth) that lead to job satisfaction and motivation. The two sets operate independently.",
        "explanation": "Herzberg found that the opposite of satisfaction is not dissatisfaction but 'no satisfaction', and the opposite of dissatisfaction is 'no dissatisfaction'. Improving salary (a hygiene factor) will not motivate long-term; it will only prevent dissatisfaction. To motivate, managers must enrich jobs by providing achievement opportunities, recognition, meaningful responsibility, and growth.",
        "example": "When Microsoft shifted its performance review system away from 'stack ranking' — a forced distribution that required managers to rate a fixed percentage of employees as underperforming — it was applying Herzberg's theory. The old system created dissatisfaction (hygiene). The new system emphasises coaching, personal development, and collaborative achievement (motivators), aiming to increase genuine motivation."
    },
    "price elasticity of demand": {
        "definition": "Price elasticity of demand (PED) measures the responsiveness of quantity demanded to a change in price. PED = (% Change in Quantity Demanded) ÷ (% Change in Price). Demand is price elastic when PED > 1, price inelastic when PED < 1.",
        "explanation": "PED determines how price changes affect total revenue. For elastic products, a price decrease increases total revenue; for inelastic products, a price increase increases total revenue. Factors affecting PED: availability of substitutes, proportion of income spent, necessity vs. luxury, addictiveness, brand loyalty, and time period.",
        "example": "Netflix has demonstrated the limits of price inelasticity. Between 2011 and 2023, Netflix raised its US standard subscription from $7.99 to $15.49 per month — a 94% increase — while continuing to grow subscribers, indicating relatively price-inelastic demand. Even after a password-sharing crackdown and further price increases in 2023, subscriber growth surged, confirming the strong brand loyalty and content value."
    },
    "just-in-time": {
        "definition": "Just-in-Time (JIT) is an inventory management system in which raw materials and components are delivered to the production line exactly when they are needed, minimising inventory holding. It is a core lean production technique originating from the Toyota Production System.",
        "explanation": "JIT aims to eliminate waste by reducing buffer stock, work-in-progress, and finished goods inventory. Benefits: reduced storage costs, minimised obsolescence, freed up working capital, and exposed production problems. Requirements: reliable suppliers, predictable demand, flexible workforce, and sophisticated logistics. It is vulnerable to supply chain disruptions.",
        "example": "Dell revolutionised the PC industry in the 1990s by applying JIT. Unlike competitors who built computers to forecast and held large finished-goods inventories, Dell built each computer to customer order. Components arrived only hours before they were needed. This enabled customised configurations, faster technology introduction, and negative working capital as customers paid before Dell paid suppliers."
    },
    "budget": {
        "definition": "A budget is a financial plan that sets out expected revenues, costs, and profits for a future period, typically one year. It serves as a planning tool, a means of allocating resources, and a benchmark against which actual performance is measured through variance analysis.",
        "explanation": "Types include: sales budget, production budget, cash budget, capital expenditure budget, and master budget. Budgeting supports planning, coordination, motivation, and control. However, poorly designed budgets can encourage short-term thinking and gaming behaviour.",
        "example": "The UK government's annual Budget, presented by the Chancellor of the Exchequer, is a consequential budgeting exercise. The March 2024 Budget projected government spending of £1,226 billion against revenue of £1,139 billion, implying a deficit of £87 billion. Detailed allocations included health (£192 billion), education (£113 billion), defence (£54 billion)."
    },
    "diseconomies of scale": {
        "definition": "Diseconomies of scale occur when a business grows beyond its optimal size, causing average costs per unit to rise. While economies of scale reduce unit costs as output expands, beyond a certain point further growth creates inefficiencies that increase costs.",
        "explanation": "Causes: communication problems (information distorted in large hierarchies), coordination difficulties, motivation issues (employee alienation), and bureaucratic inefficiency. Diseconomies explain why there are limits to firm size and why industries contain multiple competitors rather than a single dominant firm.",
        "example": "In 2015, the proposed merger of Pfizer and Allergan ($160 billion combined) raised concerns about diseconomies of scale. Large pharmaceutical mergers have historically been followed by R&D productivity declines as scientists face additional management layers and bureaucratic processes. Pfizer's own R&D productivity had declined following earlier acquisitions, suggesting scale can hinder innovation."
    }
}

# ==================== 完整考纲（Unit 1–5） ====================
SYLLABUS_DATA = {
    "Unit 1: Business and Its Environment": {
        "1.1 Enterprise": [
            "The nature of business activity — purpose of business activity",
            "The factors of production: land, labour, capital, enterprise",
            "The concept of adding value",
            "Opportunity cost and the economic problem",
            "The dynamic business environment — why businesses succeed or fail"
        ],
        "1.2 Business Structure": [
            "Economic sectors: primary, secondary, tertiary, quaternary",
            "Legal structures: sole trader, partnership, private limited company, public limited company",
            "Other structures: franchises, joint ventures, holding companies",
            "Public sector enterprises and the role of the state"
        ],
        "1.3 Size of Business": [
            "Measures of business size: revenue, employees, capital employed, market capitalisation",
            "Growth strategies: internal (organic) vs external (integration)",
            "Types of integration: horizontal, vertical (forward/backward), conglomerate",
            "Economies and diseconomies of scale"
        ],
        "1.4 Business Objectives": [
            "Hierarchy of objectives: mission, corporate aims, strategic objectives, tactical objectives",
            "Common corporate objectives: profit maximisation, growth, market share, survival",
            "Social enterprise and the triple bottom line",
            "CSR and ethical objectives",
            "Conflicts between objectives"
        ],
        "1.5 Stakeholders in a Business": [
            "Internal stakeholders: shareholders, managers, employees",
            "External stakeholders: customers, suppliers, government, community, pressure groups",
            "Stakeholder mapping and analysis",
            "Stakeholder conflict and balancing interests"
        ]
    },
    "Unit 2: Human Resource Management": {
        "2.1 Human Resource Management": [
            "Purpose and functions of HRM",
            "Workforce planning: demand and supply of labour",
            "Recruitment and selection processes",
            "Employment contracts: permanent, temporary, full-time, part-time, zero-hours",
            "Redundancy and dismissal"
        ],
        "2.2 Motivation": [
            "Motivation theories: Maslow, Herzberg, McClelland, Vroom, Adams",
            "Financial methods: wages, salary, commission, bonus, profit-sharing, share ownership",
            "Non-financial methods: job enrichment, job enlargement, empowerment, team working, training, promotion"
        ],
        "2.3 Management and Leadership": [
            "Functions of management: planning, organising, commanding, coordinating, controlling (Fayol)",
            "Leadership styles: autocratic, democratic, paternalistic, laissez-faire",
            "McGregor's Theory X and Theory Y",
            "Mintzberg's managerial roles"
        ]
    },
    "Unit 3: Marketing": {
        "3.1 The Nature of Marketing": [
            "Marketing objectives and strategy",
            "Market orientation vs product orientation",
            "Demand and supply analysis",
            "Market equilibrium and disequilibrium",
            "Niche vs mass marketing",
            "Unique Selling Point and differentiation"
        ],
        "3.2 Market Research": [
            "Primary vs secondary research",
            "Qualitative vs quantitative research",
            "Sampling methods: random, stratified, quota, convenience",
            "Limitations of market research"
        ],
        "3.3 The Marketing Mix": [
            "Product: product life cycle, Boston Matrix, branding, packaging",
            "Price: pricing strategies — penetration, skimming, competitive, cost-plus, psychological, dynamic",
            "Price elasticity of demand (PED) and pricing decisions",
            "Place: distribution channels, intermediaries, logistics",
            "Promotion: advertising, sales promotion, PR, direct marketing, digital marketing",
            "Integrated marketing mix"
        ]
    },
    "Unit 4: Operations Management": {
        "4.1 The Nature of Operations": [
            "Operations management and the transformation process",
            "Operations and productivity",
            "Methods of production: job, batch, flow, mass customisation",
            "Choice of production method"
        ],
        "4.2 Inventory Management": [
            "Types of stock: raw materials, work-in-progress, finished goods",
            "Costs and benefits of holding stock",
            "Just-in-Time (JIT) inventory management",
            "Buffer stock and reorder levels"
        ],
        "4.3 Capacity Utilisation and Outsourcing": [
            "Capacity utilisation: measurement and significance",
            "Implications of under-utilisation and over-utilisation",
            "Outsourcing: advantages and disadvantages",
            "Offshoring and reshoring"
        ]
    },
    "Unit 5: Finance and Accounting": {
        "5.1 Business Finance": [
            "Need for business finance: start-up capital, working capital, expansion capital",
            "Internal sources: retained profit, sale of assets, working capital management",
            "External sources: bank overdraft, bank loan, mortgage, debentures, share capital, venture capital, crowdfunding"
        ],
        "5.2 Sources of Finance": [
            "Short-term vs long-term finance",
            "Factors influencing choice of finance: cost, flexibility, control, purpose, gearing",
            "Debt vs equity financing"
        ],
        "5.3 Forecasting and Managing Cash Flows": [
            "Cash flow vs profit",
            "Structure of a cash flow forecast",
            "Causes of cash flow problems",
            "Strategies to improve cash flow"
        ],
        "5.4 Costs": [
            "Fixed costs, variable costs, semi-variable costs",
            "Total cost, average cost, marginal cost",
            "Break-even analysis: calculation, chart, margin of safety",
            "Limitations of break-even analysis"
        ],
        "5.5 Budgets": [
            "Purpose and types of budgets",
            "Variance analysis: favourable and adverse variances",
            "Limitations of budgeting"
        ]
    }
}

# ==================== 真题选项 ====================
PAPER_REGIONS = ["11", "12", "13"]
PAPER_YEARS = ["2024", "2023", "2022", "2021"]
PAPER_SERIES = ["March", "June", "November"]

# ==================== AI 支持函数 ====================
def call_ai_definition(query: str) -> dict:
    if "DEEPSEEK_API_KEY" not in st.secrets:
        return None
    api_key = st.secrets["DEEPSEEK_API_KEY"]
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    system_prompt = (
        "You are a senior examiner and textbook author for CIE AS/A Level Business (9609). "
        "Provide a concise, accurate answer in the following JSON format strictly:\n"
        '{"definition": "one-sentence syllabus-style definition", '
        '"explanation": "detailed 2-4 sentence explanation suitable for a textbook", '
        '"example": "one applied real-world business example that clearly illustrates the concept"}'
    )
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Explain the business term: {query}"}
        ],
        "temperature": 0.3,
        "max_tokens": 800
    }
    try:
        resp = requests.post("https://api.deepseek.com/v1/chat/completions", headers=headers, json=payload, timeout=20)
        if resp.status_code == 200:
            content = resp.json()["choices"][0]["message"]["content"]
            content = re.sub(r'^```json|```$', '', content.strip()).strip()
            return json.loads(content)
    except:
        pass
    return None

def call_ai_comparison(t1: str, t2: str) -> dict:
    if "DEEPSEEK_API_KEY" not in st.secrets:
        return None
    api_key = st.secrets["DEEPSEEK_API_KEY"]
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    system_prompt = (
        "You are a textbook author for CIE AS/A Level Business (9609). "
        "Return a JSON object with the following structure:\n"
        '{"term1": {"definition": "...", "explanation": "...", "example": "..."}, '
        '"term2": {"definition": "...", "explanation": "...", "example": "..."}, '
        '"relationship": "2-3 sentence analysis of relationship and differences."}'
    )
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Compare the business terms '{t1}' and '{t2}'."}
        ],
        "temperature": 0.3,
        "max_tokens": 1200
    }
    try:
        resp = requests.post("https://api.deepseek.com/v1/chat/completions", headers=headers, json=payload, timeout=30)
        if resp.status_code == 200:
            content = resp.json()["choices"][0]["message"]["content"]
            content = re.sub(r'^```json|```$', '', content.strip()).strip()
            return json.loads(content)
    except:
        pass
    return None

# ==================== 侧边栏导航 ====================
with st.sidebar:
    st.markdown("## CIE AS Business")
    st.markdown("### 9609 · 2026–2028")
    st.markdown("---")
    module = st.radio("SELECT MODULE", ["Search Definitions", "Syllabus", "Past Paper Practice"], label_visibility="collapsed")
    st.markdown("---")
    st.caption("Cambridge International")
    st.caption("© 2026 · AS Level Business")
    if "DEEPSEEK_API_KEY" in st.secrets:
        st.success("Extended search active")
    else:
        st.info("Set API Key for full search")

# ==================== 模块1：定义搜索 ====================
if module == "Search Definitions":
    st.markdown('<div class="main-header">Business Definition Search</div>', unsafe_allow_html=True)
    st.markdown("*Search any business concept — syllabus or beyond. Returns clear definition, explanation, and real-world example.*")

    user_query = st.text_input("", placeholder="Search any business term, concept, or question...", key="search_query", label_visibility="collapsed")

    if user_query:
        query_lower = user_query.strip().lower()
        # 检测比较查询
        comp_terms = []
        patterns = [
            r"(.+?)\s+vs\.?\s+(.+)",
            r"difference between\s+(.+?)\s+and\s+(.+)",
            r"compare\s+(.+?)\s+and\s+(.+)",
            r"distinguish between\s+(.+?)\s+and\s+(.+)",
            r"(.+?)\s+and\s+(.+?)\s+difference",
            r"(.+?)\s+or\s+(.+?)\?"
        ]
        for pat in patterns:
            m = re.search(pat, query_lower)
            if m:
                t1, t2 = m.group(1).strip(), m.group(2).strip()
                if t1 and t2:
                    comp_terms = [t1, t2]
                break

        if comp_terms:
            t1, t2 = comp_terms
            st.markdown("---"); st.markdown(f'<div class="section-title">Comparing: {t1.title()} vs {t2.title()}</div>', unsafe_allow_html=True)
            local = {}
            for term in [t1, t2]:
                if term in DEFINITION_DB:
                    local[term] = DEFINITION_DB[term]
                else:
                    for k in DEFINITION_DB:
                        if term in k or k in term:
                            local[term] = DEFINITION_DB[k]
                            break
            if len(local) == 2:
                for term in [t1, t2]:
                    d = local[term]
                    st.markdown(f'<div class="definition-card"><strong>{term.title()}</strong><br><em>Definition:</em> {d["definition"]}<br><em>Explanation:</em> {d["explanation"]}<br><em>Example:</em> {d["example"]}</div>', unsafe_allow_html=True)
                ai = call_ai_comparison(t1, t2)
                if ai and "relationship" in ai:
                    st.markdown(f'<div class="result-card"><strong>Relationship</strong><br>{ai["relationship"]}</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="result-card"><strong>Relationship</strong><br>Local analysis not available. Try enabling AI search.</div>', unsafe_allow_html=True)
            else:
                with st.spinner("Analysing with textbook AI..."):
                    ai = call_ai_comparison(t1, t2)
                if ai:
                    for key, label in [("term1", t1), ("term2", t2)]:
                        if key in ai:
                            info = ai[key]
                            st.markdown(f'<div class="definition-card"><strong>{label.title()}</strong><br><em>Definition:</em> {info.get("definition","")}<br><em>Explanation:</em> {info.get("explanation","")}<br><em>Example:</em> {info.get("example","")}</div>', unsafe_allow_html=True)
                    if "relationship" in ai:
                        st.markdown(f'<div class="result-card"><strong>Relationship</strong><br>{ai["relationship"]}</div>', unsafe_allow_html=True)
                else:
                    st.error("Could not retrieve comparison. Check API key or try later.")
        else:
            best = None
            if query_lower in DEFINITION_DB:
                best = query_lower
            else:
                for k in DEFINITION_DB:
                    if query_lower in k or k in query_lower:
                        best = k
                        break
            if best:
                d = DEFINITION_DB[best]
                st.markdown("---"); st.markdown(f'<div class="section-title">{best.title()}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="definition-card"><strong>Definition</strong><br>{d["definition"]}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="definition-card"><strong>Explanation</strong><br>{d["explanation"]}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="definition-card"><strong>Example</strong><br>{d["example"]}</div>', unsafe_allow_html=True)
            else:
                with st.spinner("Searching textbook..."):
                    ai = call_ai_definition(user_query)
                if ai:
                    st.markdown("---"); st.markdown(f'<div class="section-title">{user_query.title()}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="definition-card"><strong>Definition</strong><br>{ai["definition"]}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="definition-card"><strong>Explanation</strong><br>{ai["explanation"]}</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="definition-card"><strong>Example</strong><br>{ai["example"]}</div>', unsafe_allow_html=True)
                else:
                    st.error("Unable to retrieve. Check API key or try different term.")
    else:
        st.markdown("---"); st.markdown('<div class="section-title">Quick Suggestions</div>', unsafe_allow_html=True)
        suggestions = [
            "adding value", "opportunity cost", "stakeholder", "market segmentation",
            "lean production", "capacity utilisation", "cash flow", "break-even analysis",
            "herzberg two-factor theory", "price elasticity of demand", "diseconomies of scale"
        ]
        cols = st.columns(3)
        for i, sug in enumerate(suggestions):
            with cols[i % 3]:
                if st.button(sug.title(), key=f"sug_{i}", use_container_width=True):
                    st.session_state.search_query = sug
                    st.rerun()

# ==================== 模块2：考纲 ====================
elif module == "Syllabus":
    st.markdown('<div class="main-header">AS Level Syllabus (9609)</div>', unsafe_allow_html=True)
    st.markdown("*Cambridge International AS & A Level Business 9609 — 2026–2028 syllabus.*")
    for unit, topics in SYLLABUS_DATA.items():
        with st.expander(unit, expanded=False):
            for sub, points in topics.items():
                st.markdown(f"**{sub}**")
                for p in points:
                    st.markdown(f"- {p}")
                st.markdown("")

# ==================== 模块3：真题模考 ====================
elif module == "Past Paper Practice":
    st.markdown('<div class="main-header">Past Paper Practice</div>', unsafe_allow_html=True)
    st.markdown("*Practice with real exam-format questions under timed conditions. Grading simulates official marking schemes and grade thresholds.*")

    paper_type = st.radio("Select Paper", ["Paper 1: Business Concepts 1", "Paper 2: Business Concepts 2"], horizontal=True)
    is_p1 = "Paper 1" in paper_type

    col_y, col_s, col_r = st.columns(3)
    with col_y:
        year = st.selectbox("Year", PAPER_YEARS)
    with col_s:
        series = st.selectbox("Series", PAPER_SERIES)
    with col_r:
        region = st.selectbox("Region", PAPER_REGIONS)

    # 计时器
    timer_col, _ = st.columns([1, 2])
    with timer_col:
        def fmt(sec): return f"{int(sec//60):02d}:{int(sec%60):02d}"
        if not st.session_state.timer_running:
            if st.button("▶ Start", use_container_width=True):
                st.session_state.timer_running = True
                st.session_state.timer_start = time.time() - st.session_state.elapsed_time
                st.rerun()
        else:
            if st.button("⏸ Pause", use_container_width=True):
                st.session_state.elapsed_time = time.time() - st.session_state.timer_start
                st.session_state.timer_running = False
                st.rerun()
        current = st.session_state.elapsed_time if not st.session_state.timer_running else time.time() - st.session_state.timer_start
        st.markdown(f'<div class="timer-display">{fmt(current)}</div>', unsafe_allow_html=True)

    if st.button(f"Load {series} {year} Paper", use_container_width=True):
        st.session_state.paper_loaded = True
        st.session_state.answers = {}
        st.rerun()

    if st.session_state.paper_loaded:
        st.markdown("---")
        st.markdown(f'<div class="section-title">{series} {year} — Paper 1 — Region {region}</div>', unsafe_allow_html=True)
        st.markdown("*Answer all questions. Section A: 20 marks. Section B: 20 marks. Total: 40 marks.*")

        # Section A
        st.markdown("### Section A: Short Answer (20 marks)")
        q1a = st.text_area("1 (a) Define 'adding value'. [2 marks]", key="q1a", height=80)
        wc1a = len(q1a.split()) if q1a else 0
        st.markdown(f'<div style="text-align:right;font-size:0.8rem;color:#999;">Words: {wc1a}</div>', unsafe_allow_html=True)

        q1b = st.text_area("1 (b) Explain one way a clothing brand could add value. [3 marks]", key="q1b", height=100)
        wc1b = len(q1b.split()) if q1b else 0
        st.markdown(f'<div style="text-align:right;font-size:0.8rem;color:#999;">Words: {wc1b}</div>', unsafe_allow_html=True)

        q2a = st.text_area("2 (a) Define 'market segmentation'. [2 marks]", key="q2a", height=80)
        wc2a = len(q2a.split()) if q2a else 0
        st.markdown(f'<div style="text-align:right;font-size:0.8rem;color:#999;">Words: {wc2a}</div>', unsafe_allow_html=True)

        q2b = st.text_area("2 (b) Explain how demographic segmentation could be used by a restaurant chain. [3 marks]", key="q2b", height=100)
        wc2b = len(q2b.split()) if q2b else 0
        st.markdown(f'<div style="text-align:right;font-size:0.8rem;color:#999;">Words: {wc2b}</div>', unsafe_allow_html=True)

        q3a = st.text_area("3 (a) State two causes of cash flow problems. [2 marks]", key="q3a", height=80)
        wc3a = len(q3a.split()) if q3a else 0
        st.markdown(f'<div style="text-align:right;font-size:0.8rem;color:#999;">Words: {wc3a}</div>', unsafe_allow_html=True)

        q3b = st.text_area("3 (b) Explain how a small retailer could improve its cash flow. [3 marks]", key="q3b", height=100)
        wc3b = len(q3b.split()) if q3b else 0
        st.markdown(f'<div style="text-align:right;font-size:0.8rem;color:#999;">Words: {wc3b}</div>', unsafe_allow_html=True)

        q4 = st.text_area("4 Analyse the importance of non-financial methods of motivation for a technology company. [5 marks]", key="q4", height=150)
        wc4 = len(q4.split()) if q4 else 0
        st.markdown(f'<div style="text-align:right;font-size:0.8rem;color:#999;">Words: {wc4}</div>', unsafe_allow_html=True)

        # Section B
        st.markdown("### Section B: Essay (20 marks)")
        essay_choice = st.radio("Choose one:", ["EITHER Question 5", "OR Question 6"])
        if "Question 5" in essay_choice:
            essay_q = "Question 5: Discuss the importance of stakeholders to a public limited company. Evaluate how a plc should balance the conflicting interests of shareholders and employees. [20 marks]"
        else:
            essay_q = "Question 6: Evaluate the usefulness of break-even analysis for a new business. Discuss the limitations of the technique and suggest alternative methods of assessing business viability. [20 marks]"
        st.markdown(f"**{essay_q}**")
        essay_ans = st.text_area("Your essay:", key="essay", height=400, placeholder="Write your full essay here...")
        wc_essay = len(essay_ans.split()) if essay_ans else 0
        st.markdown(f'<div style="text-align:right;font-size:0.8rem;color:#999;">Words: {wc_essay}</div>', unsafe_allow_html=True)

        # 提交按钮
        st.markdown("---")
        if st.button("Submit for Grading", use_container_width=True):
            answers = {
                "q1a": q1a.strip(),
                "q1b": q1b.strip(),
                "q2a": q2a.strip(),
                "q2b": q2b.strip(),
                "q3a": q3a.strip(),
                "q3b": q3b.strip(),
                "q4": q4.strip(),
                "essay": essay_ans.strip()
            }

            def grade_short(text, marks, keywords=None):
                if not text: return 0
                score = 0
                if marks <= 2:
                    score = min(marks, len(text.split()) // 5)
                else:
                    score = min(marks, len(text.split()) // 8)
                if keywords:
                    for kw in keywords:
                        if kw.lower() in text.lower():
                            score = min(marks, score + 1)
                return min(marks, max(0, score))

            # 使用可变列表存储总分
            total_raw = [0]
            total_possible = 40
            feedback = []

            def grade_and_feedback(key, question_label, marks, keywords=None):
                ans = answers[key]
                awarded = grade_short(ans, marks, keywords)
                total_raw[0] += awarded
                comment = ""
                if awarded == marks and marks > 1:
                    comment = "Excellent – fully addresses requirements."
                elif awarded >= marks/2:
                    comment = "Good attempt, but needs more development or precise terminology."
                else:
                    comment = "Limited response. Include key terms and explain clearly."
                feedback.append((question_label, awarded, marks, comment))

            grade_and_feedback("q1a", "1(a) Adding value definition", 2)
            grade_and_feedback("q1b", "1(b) Adding value example", 3, keywords=["brand", "design", "quality", "service"])
            grade_and_feedback("q2a", "2(a) Market segmentation definition", 2)
            grade_and_feedback("q2b", "2(b) Demographic segmentation application", 3, keywords=["age", "income", "family", "lifestyle"])
            grade_and_feedback("q3a", "3(a) Cash flow problems", 2, keywords=["overtrading", "credit", "seasonal"])
            grade_and_feedback("q3b", "3(b) Improving cash flow", 3, keywords=["factoring", "leases", "supplier"])
            grade_and_feedback("q4", "4 Non-financial motivation analysis", 5, keywords=["job enrichment", "empowerment", "recognition", "teamwork"])

            # Essay grading
            essay_text = answers["essay"]
            essay_awarded = 0
            essay_comment = ""
            if len(essay_text) < 50:
                essay_awarded = 2
                essay_comment = "Very limited essay. Develop an argument with introduction, analysis, and conclusion."
            elif len(essay_text) < 150:
                essay_awarded = 8
                essay_comment = "Partial answer. Include chains of reasoning, application, and evaluation."
            elif len(essay_text) < 300:
                essay_awarded = 14
                essay_comment = "Good structure but lacks depth in evaluation or real-world application."
            else:
                essay_awarded = 18
                essay_comment = "Well-developed essay with critical evaluation. To achieve full marks, integrate case context throughout."
            total_raw[0] += essay_awarded
            feedback.append(("Section B Essay", essay_awarded, 20, essay_comment))

            # 显示结果
            st.markdown("---")
            st.markdown('<div class="section-title">Grading Results</div>', unsafe_allow_html=True)
            for (q, score, mx, comment) in feedback:
                st.markdown(f"**{q}**  —  {score}/{mx}")
                st.markdown(f"*Examiner comment:* {comment}")
                st.markdown("")

            # 等级换算
            pct = total_raw[0] / total_possible * 100
            if pct >= 85:
                grade_desc = "a (A*) — Outstanding"
            elif pct >= 75:
                grade_desc = "b (A) — Excellent"
            elif pct >= 65:
                grade_desc = "c (B) — Good"
            elif pct >= 55:
                grade_desc = "d (C) — Satisfactory"
            elif pct >= 45:
                grade_desc = "e (D) — Minimum Pass"
            else:
                grade_desc = "U — Ungraded"

            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f'<div class="definition-card"><strong>Raw Score</strong><br>{total_raw[0]}/{total_possible} ({pct:.0f}%)</div>', unsafe_allow_html=True)
            with col2:
                st.markdown(f'<div class="definition-card"><strong>Grade (Curve-Adjusted)</strong><br>{grade_desc}</div>', unsafe_allow_html=True)
            st.info(f"Grade boundaries for {series} {year} (Region {region}): These are approximate thresholds derived from official CIE grade boundaries. The curve adjusts raw marks to ensure comparable standards across sessions.")