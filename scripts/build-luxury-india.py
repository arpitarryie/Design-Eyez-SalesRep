#!/usr/bin/env python3
"""Builds luxury-india.html from the content below.

Photos live in images/luxury-india/ and their licence/author details in
images/luxury-india/credits.json (one entry per photo key). A photo only
appears on the page if both the file and its credit entry exist.

Run:  python3 scripts/build-luxury-india.py
"""
import html, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(ROOT, "images", "luxury-india")
CREDITS = json.load(open(os.path.join(IMG_DIR, "credits.json"), encoding="utf-8"))
UPDATED = "December 2026"
E = html.escape


def has(key):
    return key in CREDITS and os.path.exists(os.path.join(IMG_DIR, key + ".jpg"))


def credit_line(key):
    c = CREDITS[key]
    if c.get("ai"):
        return ""
    if c.get("brand"):
        return f"Image: {E(c['brand'])}"
    return (f'Photo: <a href="{E(c["source"])}" target="_blank" rel="noopener">{E(c["author"])}</a>, '
            f'<a href="{E(c["license_url"])}" target="_blank" rel="noopener">{E(c["license"])}</a>, via Wikimedia Commons')


def fig(key, caption, cls="", ratio=None):
    if not has(key):
        return ""
    style = f' style="aspect-ratio:{ratio}"' if ratio else ""
    return (f'<figure class="li-fig {cls}"><div class="li-img"{style}>'
            f'<img src="images/luxury-india/{key}.jpg" alt="{E(caption)}" loading="lazy"></div>'
            f'<figcaption><span>{caption}</span>' + (f'<small>{credit_line(key)}</small>' if credit_line(key) else '') + '</figcaption></figure>')


def gallery(items, cls=""):
    figs = "".join(fig(k, c) for k, c in items if has(k))
    return f'<div class="li-gallery {cls}">{figs}</div>' if figs else ""


def src(*links):
    return '<p class="li-src">Sources: ' + " · ".join(
        f'<a href="{E(u)}" target="_blank" rel="noopener">{E(t)}</a>' for t, u in links) + "</p>"


def story(key, title, text, tag, flip=False):
    if not has(key):
        return ""
    cred = credit_line(key)
    small = f'<small>{cred}</small>' if cred else ''
    return (f'<article class="li-story{" flip" if flip else ""}"><figure class="li-story-img"><img src="images/luxury-india/{key}.jpg" alt="{E(title)}" loading="lazy">{small}</figure>'
            f'<div class="li-story-text"><p class="li-card-tag">{tag}</p><h3>{title}</h3><p>{text}</p></div></article>')


def head(eyebrow, title, right=""):
    r = f'<p class="sec-head-right">{right}</p>' if right else ""
    return (f'<div class="sec-head"><div><p class="eyebrow rule-line">{eyebrow}</p>'
            f'<h2>{title}</h2></div>{r}</div>')


def cards(items, cls=""):
    out = []
    for it in items:
        tag = f'<p class="li-card-tag">{it[2]}</p>' if len(it) > 2 and it[2] else ""
        out.append(f'<article class="li-card">{tag}<h3>{it[0]}</h3><p>{it[1]}</p></article>')
    return f'<div class="li-cards {cls}">' + "".join(out) + "</div>"


# ─────────────────────────────── CONTENT ───────────────────────────────

STATS = [
    ("US$10–12 bn", "Luxury goods market, 2025<br>(IMARC; Rediffusion)"),
    ("19,877", "Ultra-high-net-worth Indians<br>(US$30m+), 6th in the world"),
    ("207", "Billionaires in 2026,<br>3rd in the world"),
    ("US$238", "Khan Market rent per sq ft a year,<br>24th priciest street globally"),
    ("₹7.5 lakh cr", "Estimated spend in the 2026<br>wedding season (CAIT)"),
    ("+25.2%", "Growth in Swiss watch exports<br>to India in 2024 (FH)"),
]

WHY_INDIA = [
    ("The world’s largest population", "More than 1.4 billion people, and one of the youngest of any major economy: the median age is under 30. Tomorrow’s luxury customers are already here.", "Scale"),
    ("Fastest-growing major economy", "India has been the fastest-growing large economy for several years and now ranks among the world’s five largest. Growth is creating new wealth every year.", "Growth"),
    ("Wealth at the top is compounding", "India has 207 billionaires, third most in the world, and nearly 20,000 ultra-high-net-worth individuals. Both counts are forecast to rise by a quarter to a half by 2031.", "Wealth"),
    ("Open to foreign brands", "100% foreign ownership is allowed in single-brand retail through the automatic route, so global houses can run their own stores without an Indian partner, though many still choose one.", "Access"),
    ("New trade agreements", "The India–EFTA agreement (in force since October 2025) and the India–UK trade agreement signed in July 2025 lower duties on European and British goods, from Swiss watches to Scotch whisky.", "Trade"),
    ("A global diaspora", "The Indian diaspora is the largest in the world, at over 30 million people. A brand that wins India also wins customers in London, Dubai, New York and Singapore.", "Reach"),
    ("Weddings and festivals", "No other market has a luxury calendar like India’s: tens of lakhs of weddings each season, plus Diwali and the festive season, drive jewellery, couture, watches and gifting.", "Occasions"),
    ("Craft that luxury already relies on", "From Dior’s embroidery to Prada’s Kolhapuri sandals, Indian craftspeople already make much of global luxury. India is both a market and a source.", "Craft"),
    ("Early-mover advantage", "With only about 2% of global personal luxury sales today, India is where China was two decades ago: brands that build relationships now will own the market later.", "Timing"),
]

TIMELINE = [
    ("2008", "Hermès opens its first Indian boutique, at the Oberoi in New Delhi."),
    ("2011", "Hermès opens its Mumbai flagship at Horniman Circle, in the Fort district."),
    ("2017", "Hermès moves its Delhi store to The Chanakya in Chanakyapuri."),
    ("Oct 2022", "Sabyasachi opens its first international store: a 5,800 sq ft flagship in New York’s West Village."),
    ("Nov 2023", "Reliance opens Jio World Plaza in Mumbai: 66 luxury brands across 750,000 sq ft. RIMOWA opens its first Indian boutique there with Ethos."),
    ("Spring 2024", "Hermès opens its third Indian store, at Jio World Plaza."),
    ("Jul 2024", "The Ambani–Merchant wedding in Mumbai becomes a global headline for Indian luxury spending."),
    ("Oct 2025", "The India–EFTA trade agreement comes into force and Swiss watch duties begin falling year by year."),
    ("Nov 2025", "Galeries Lafayette opens its first Indian store at Kala Ghoda, Mumbai, with Aditya Birla Fashion & Retail. RIMOWA opens its second boutique, at DLF Emporio. Lenskart lists on the stock exchange."),
    ("Apr 2026", "Prada launches its Made in India × Inspired by Kolhapuri Chappals collection in 40 stores worldwide."),
    ("Dec 2026", "Audemars Piguet opens its first Indian boutique, at Jio World Plaza. OMEGA opens a Bengaluru flagship on Lavelle Road, and RIMOWA reaches Bengaluru."),
]

MALLS = [
    ("Jio World Plaza, Mumbai",
     "Reliance’s 750,000 sq ft luxury mall in Bandra Kurla Complex, opened November 2023. Its tenants include Louis Vuitton (the brand’s largest Indian store), Cartier, Dior, Bulgari, Gucci, Hermès, Tiffany &amp; Co., Valentino, Balenciaga and Versace. RIMOWA and, since December 2026, Audemars Piguet are also here.",
     "Mumbai · 2023"),
    ("DLF Emporio, New Delhi",
     "Delhi’s original luxury mall in Vasant Kunj. Houses Louis Vuitton, Cartier, Dior, Gucci, Bottega Veneta, Fendi, Tom Ford, Christian Louboutin, Jimmy Choo and Bulgari, with RIMOWA added in 2025. An expansion would roughly double its space, but is not expected before the end of 2028.",
     "Delhi · 2008"),
    ("The Chanakya, New Delhi",
     "A compact luxury address in diplomatic Chanakyapuri, home to Hermès’s Delhi boutique since 2017.",
     "Delhi"),
    ("UB City, Bengaluru",
     "Its Collection wing is often described as India’s first dedicated luxury retail space. Tenants include Louis Vuitton, Burberry, Versace, Jimmy Choo and Ferragamo.",
     "Bengaluru"),
    ("Phoenix Palladium &amp; Mall of Asia",
     "The Phoenix Mills’ premium malls: Palladium in Lower Parel, Mumbai, and Mall of Asia in Bengaluru, where RIMOWA opened its first Bengaluru boutique in 2026.",
     "Mumbai · Bengaluru"),
    ("Galeries Lafayette, Mumbai",
     "A department store rather than a mall: about 90,000 sq ft across two restored heritage buildings at Kala Ghoda, with around 250 international and Indian brands. Opened November 2025.",
     "Mumbai · 2025"),
]

BRAND_ADDRESSES = [
    ("Hermès", "Horniman Circle, Mumbai · Jio World Plaza, Mumbai · The Chanakya, New Delhi"),
    ("Louis Vuitton", "Jio World Plaza, Mumbai (largest) · DLF Emporio, New Delhi · UB City, Bengaluru"),
    ("Cartier", "Jio World Plaza, Mumbai · DLF Emporio, New Delhi"),
    ("Dior", "Jio World Plaza, Mumbai · DLF Emporio, New Delhi"),
    ("Bulgari", "Jio World Plaza, Mumbai · DLF Emporio, New Delhi"),
    ("Audemars Piguet", "Jio World Plaza, Mumbai (first boutique, Dec 2026, with Kapoor Watch Company)"),
    ("RIMOWA", "Jio World Plaza, Mumbai · DLF Emporio, New Delhi · Phoenix Mall of Asia, Bengaluru"),
]

STREETS = [
    ("Khan Market, New Delhi", "India’s most expensive high street and 24th in the world in Cushman &amp; Wakefield’s 2026 ranking. Rents rose 14% to about US$238 per sq ft a year.", "Delhi"),
    ("Connaught Place, New Delhi", "The colonnaded Inner Circle commands about ₹1,150–1,250 per sq ft a month and remains Delhi’s flagship address for global brands.", "Delhi"),
    ("Galleria Market, Gurugram", "One of the fastest risers in 2025, with rents up 14% as Gurugram’s affluent residential belt keeps growing.", "Gurugram"),
    ("Kala Ghoda &amp; Fort, Mumbai", "Heritage streets that host Galeries Lafayette and Hermès’s Horniman Circle flagship, Mumbai’s answer to a European luxury quarter.", "Mumbai"),
    ("Linking Road, Mumbai", "Recorded the fastest rental growth in Asia-Pacific in Cushman &amp; Wakefield’s 2026 report.", "Mumbai"),
    ("Jubilee Hills, Hyderabad", "Road No. 36 and its neighbours form Hyderabad’s premium high street, lined with designer flagships, cafés and car showrooms. A dedicated luxury mall is also in the works in the city.", "Hyderabad"),
    ("Lavelle Road, Bengaluru", "Bengaluru’s luxury corridor beside UB City, chosen by OMEGA for its Bengaluru flagship in December 2026.", "Bengaluru"),
]

GROUPS = [
    ("LVMH", "Present through its own stores. Louis Vuitton’s Jio World Plaza store was its fourth and largest in India when it opened, and the first to carry ready-to-wear and fine jewellery. Dior, Bulgari and Tiffany &amp; Co. sit alongside, and RIMOWA has grown with retail partner Ethos.", "France"),
    ("Kering", "Gucci entered India in 2007 through a franchise and moved to a joint venture in 2009. Kering’s 2025 filing lists its Indian retail company at 51% ownership. In 2026 it brought its Kering Generation Award for sustainable start-ups to India with Reliance Brands.", "France"),
    ("Richemont", "Entered single-brand retail in India in 2014. Cartier runs boutiques at Jio World Plaza and DLF Emporio, and IWC is also at Jio World Plaza. Its watch brands also reach clients through multi-brand specialists.", "Switzerland"),
    ("Reliance", "India’s most important luxury partner: landlord of Jio World Plaza and, through Reliance Brands, operator or partner for many global labels. Lease documents reported by Reuters in 2023 showed brands sharing 4–12% of monthly revenue with Reliance.", "India"),
    ("Aditya Birla", "Brought Galeries Lafayette to India, owns 51% of Sabyasachi (since 2021) and has a stake in Tarun Tahiliani, positioning itself as a house of Indian luxury.", "India"),
    ("The watch specialists", "Multi-brand retailers such as Ethos, Kapoor Watch Company and Titan’s Helios Luxe are how most Swiss brands reach Indian clients, now including smaller cities such as Bhopal.", "India"),
]

AMBASSADORS = [
    ("Deepika Padukone", "Louis Vuitton house ambassador and a Cartier global ambassador, one of very few people to represent both houses."),
    ("Alia Bhatt", "Gucci’s first Indian global ambassador, appointed in 2023."),
    ("Priyanka Chopra Jonas", "Bulgari global ambassador since 2021 and a fixture at the Met Gala."),
    ("Ranveer Singh", "Tiffany &amp; Co. ambassador, and one of Bollywood’s boldest dressers."),
    ("Aishwarya Rai Bachchan", "Named JW Marriott’s global brand ambassador in June 2026."),
    ("Triptii Dimri", "Victoria’s Secret’s first Indian brand ambassador, April 2026."),
    ("Ishaan Khatter", "The first Indian face of a BOSS global campaign (Fall/Winter 2025)."),
    ("Farhan Akhtar", "Emporio Armani Watches ambassador for India, October 2026."),
]

GLOBAL_INDIANS = [
    ("Leena Nair", "Global CEO of Chanel since January 2022, the first Indian-born leader of one of fashion’s most private houses. Previously Unilever’s chief human resources officer.", "Luxury"),
    ("Priyanka Chopra Jonas", "Actor, producer and Bulgari global ambassador, with a career spanning Bollywood and Hollywood.", "Culture"),
    ("Rishi Sunak", "Prime Minister of the United Kingdom from October 2022 to July 2024, the first British prime minister of Indian heritage.", "Politics"),
    ("Sundar Pichai", "CEO of Google and its parent company Alphabet.", "Technology"),
    ("Satya Nadella", "Chairman and CEO of Microsoft.", "Technology"),
    ("Ajay Banga", "President of the World Bank since 2023 and former CEO of Mastercard.", "Finance"),
    ("Indra Nooyi", "Former chair and CEO of PepsiCo, one of the most influential business leaders of her generation.", "Business"),
    ("Shah Rukh Khan", "Made his Met Gala debut in 2025 in an all-black look by Sabyasachi, described as the first Bollywood actor to attend.", "Culture"),
    ("Diljit Dosanjh", "Also at the 2025 Met Gala, in a look inspired by the Maharaja of Patiala, reported as the first turban-wearing Indian man to attend. In 2023 he became the first Punjabi artist to perform at Coachella, and his Dil-Luminati tour has sold out arenas from North America to the UK.", "Culture"),
]

DESIGNERS = [
    ("Sabyasachi Mukherjee", "India’s most powerful luxury label. Aditya Birla Fashion &amp; Retail bought 51% in 2021 for ₹398 crore, and in 2022 it opened a 5,800 sq ft New York flagship in the West Village. Around a third of its clients were already in the US. Dressed Shah Rukh Khan for his 2025 Met Gala debut.", "Kolkata · New York"),
    ("Tarun Tahiliani", "A pioneer of Indian couture and the modern bridal look, blending Indian drape with Western tailoring. Aditya Birla Fashion &amp; Retail became a shareholder in 2021.", "Delhi"),
    ("Gaurav Gupta", "Known for sculptural, fluid couture that has become a favourite of international stars on red carpets. A regular on the official Paris haute couture calendar.", "Delhi · Paris"),
    ("Rahul Mishra", "The first Indian designer invited onto the official Paris Haute Couture Week calendar, and the first Indian to win the International Woolmark Prize (2014). Known for hand-embroidered, nature-inspired couture made with artisan communities.", "Delhi · Paris"),
    ("Manish Malhotra", "Bollywood’s favourite couturier, now also in beauty and jewellery. Reliance Brands took a 40% stake in his business in 2021.", "Mumbai"),
    ("Karishma Swali / Chanakya", "The Mumbai atelier and craft school behind Dior’s Indian embroidery. Dior staged its Pre-Fall 2023 show at the Gateway of India with Chanakya’s artisans.", "Mumbai"),
    ("Vaishali S", "Vaishali Shadangule has shown on the Paris Haute Couture Week calendar, taking Indian handloom textiles to the couture stage.", "Mumbai · Paris"),
    ("Rohit Bal (1961–2024)", "The Kashmir-born ‘master of drama’ whose lotus and peacock motifs defined Indian couture for three decades. His final show was in October 2024.", "Delhi"),
]

CRAFT = [
    ("Prada × Kolhapuri chappals",
     "In June 2025 Prada’s Spring/Summer 2026 menswear show in Milan featured sandals strikingly similar to Kolhapuri chappals, a GI-tagged craft from Maharashtra and Karnataka, and drew criticism for not crediting it. Prada responded by partnering with LIDCOM and LIDKAR, the state bodies that hold the GI tag. The result, “Made in India × Inspired by Kolhapuri Chappals”, launched in April 2026 in 40 Prada stores and online, made by artisans in both states. Prada also funds a three-year training programme for 180 artisans at NIFT and KILT.",
     "2025–2026"),
    ("Dior × Chanakya",
     "Dior has worked for years with Mumbai’s Chanakya atelier on embroidery. In March 2023 it staged its Pre-Fall collection at the Gateway of India, a rare case of a European house crediting Indian craftspeople on its own runway.",
     "2023"),
    ("Louis Vuitton SS26 menswear",
     "Pharrell Williams’s Spring/Summer 2026 show for Louis Vuitton drew openly on India, from a Snakes &amp; Ladders runway to Indian talent on and behind the scenes.",
     "2025"),
    ("The attribution debate",
     "Not every story is a happy one. Embroidery made in India often ends up in designer pieces without credit, and Fendi’s Baguette made with Chanakya drew public criticism. The lesson for brands: India’s craft is now a selling point, and it expects to be named.",
     "Ongoing"),
]

EYE_STATS = [
    ("US$0.9 bn", "Luxury eyewear sales in India,<br>2024 (MarkNtel Advisors)"),
    ("US$1.7 bn", "Forecast for 2030: about<br>11.7% growth a year"),
    ("67%", "Share of luxury eyewear<br>that is sunglasses"),
    ("76%", "Luxury eyewear bought<br>in stores, not online"),
    ("₹1.48 lakh cr", "Whole eyewear market by FY30,<br>up from ₹79,000 cr in FY25"),
    ("48%", "Urban Indian children forecast<br>to be short-sighted by 2050"),
]

EYE_PLAYERS = [
    ("EssilorLuxottica", "The world’s largest eyewear group, behind Ray-Ban, Oakley, Persol and Oliver Peoples and licensed eyewear for houses such as Prada and Chanel. In India it works with Reliance to run LensCrafters franchises, and in 2026 it began rolling out its Stellest myopia-control lenses from the metros to cities such as Pune, Kochi and Chandigarh.", "France · Italy"),
    ("Kering Eyewear", "Designs and makes eyewear for around 15 brands, including Gucci, Saint Laurent, Bottega Veneta and Cartier, whose frames it has produced since 2017 at Cartier’s own eyewear workshop in France. It runs its India business from an office at Worldmark 1, Aerocity, New Delhi.", "France"),
    ("The specialist distributors", "Much international luxury eyewear reaches Indian opticians through specialists. Eternity Lifestyles, founded in 1988, is credited with introducing Bulgari and Chanel eyewear to India and has since handled names such as Chrome Hearts, DITA and Maybach.", "India"),
    ("Titan Eye+", "Tata’s eyecare chain ran 108 premium stores by late 2024 and opened a Bengaluru flagship with more than 20 international labels, including Cartier, Gucci and Tom Ford. Its RUNWAY stores sell only premium sunglasses, a segment Titan sizes at about ₹800 crore.", "India"),
    ("Lenskart", "Listed on the stock market in November 2025. It bought a majority of Japan’s OWNDAYS in 2022 for about US$400 million, runs the premium John Jacobs label, and is building a ₹1,500 crore plant in Telangana billed as the world’s largest eyewear factory.", "India"),
    ("The independent optician", "Family-run opticians in Mumbai, Delhi, Bengaluru, Hyderabad and a growing list of smaller cities still sell most luxury frames: chosen in person, fitted by an optometrist and serviced for years. This is where independent design houses belong.", "Everywhere"),
]

EYE_STORIES = [
    ("ai-eyewear-jewel", "Eyewear is the new jewellery",
     "In a country that buys gold by the tonne, it was only a matter of time before frames were bought the way jewellery is. Clients now ask about metals, plating and stones: gold-toned stainless steel and titanium, hand-polished acetate, a discreet sparkle on the temple. Cartier’s eyewear, made in France by Kering Eyewear, sits naturally beside the watch and the bracelet. For many Indian buyers, a pair of glasses is a piece they wear every single day, and they want it to feel precious.",
     "Trend"),
    ("ai-eyewear-pool", "Sunglasses lead the way",
     "Two-thirds of India’s luxury eyewear spending goes on sunglasses. They are often a client’s first purchase from a luxury house: easier to buy than couture, worn on holiday, at destination weddings and through a long Indian summer. Resort travel keeps demand high, and a good pair of sunglasses travels in every carry-on.",
     "Demand"),
    ("ai-eyewear-boutique", "Why the boutique still matters",
     "Three in four luxury frames are still bought in a store, and for good reason: prescription eyewear has to be measured, fitted and adjusted. India’s best opticians are investing in calm, gallery-like interiors, in-house eye testing and premium lens fitting. The model to follow is the brand flagship that pairs a full collection with an eye clinic and lens lab under one roof, as VAVA does in Porto.",
     "Retail"),
    ("brand-mykita-manufactory", "The rise of the independent house",
     "A new kind of client in India wants design, not logos. Independent houses answer that. MYKITA, founded in Berlin in 2003, makes every frame in its own Modern Manufactory in Kreuzberg, where more than 110 craftspeople work with no outsourced supply chain. VAVA pairs craft with high technology, with frames handmade in Italy and a bio-based nylon made from castor oil grown in Gujarat. Garrett Leight California Optical, founded in Los Angeles in 2010, brings the ease of the California coast. These are the houses design.eyez represents in India.",
     "design.eyez"),
    ("ai-eyewear-craft", "Craft, and the fight against fakes",
     "Counterfeits and cheaper look-alikes are among the biggest challenges for luxury eyewear in India. The answer is craft that can be seen and service that can’t be copied: hand-finished acetate, precise hinges, authorised stockists, proper warranties and after-care such as MYKITA’s MYCARE service, which offers free cleaning, adjustments and replacement parts.",
     "Craft"),
    ("ai-eyewear-man", "The menswear moment",
     "Indian men have discovered eyewear as their signature accessory. A fine stainless steel and titanium frame with a bandhgala at a wedding, sculptural sunglasses on a film set, a classic acetate in the boardroom: for many men, eyewear is the one luxury item they wear every day. Grooms now choose frames for the wedding the way they once chose a watch.",
     "Style"),
]

EYE_NEXT = [
    ("Myopia and children", "With nearly half of urban Indian children forecast to be short-sighted by 2050, eyecare for children is becoming a premium category of its own, led by myopia-control lenses such as Essilor’s Stellest.", "Health"),
    ("Smart glasses", "Ray-Ban Meta glasses arrived in India in May 2025 from ₹29,990, with a second generation in December 2025. Eyewear is becoming a technology purchase as well as a fashion one.", "Tech"),
    ("Beyond the metros", "Luxury frames are following luxury watches and jewellery into India’s second-tier cities, where well-run family opticians are often the most trusted retailer in town.", "Reach"),
    ("Brand boutiques", "As luxury malls multiply, expect more eyewear-only brand boutiques and shop-in-shops, where a full collection, an optometrist and the brand’s own service sit together.", "Retail"),
]

RUNWAY = [
    ("Lakmé Fashion Week", "Held in Mumbai twice a year, it is where Indian labels present their seasonal collections and where young designers get their break. Grand finales are among the most-watched shows of the year.", "Mumbai"),
    ("India Couture Week", "The FDCI’s couture week in Delhi is the showcase for India’s most expensive clothing: bridal lehengas, sherwanis and hand-embroidered couture that can take thousands of hours to make.", "Delhi"),
    ("The showstopper", "Indian shows close with a film star wearing the key look. For designers it guarantees headlines, and for brands it is a preview of who might become their next ambassador.", "Culture"),
]

WEDDING_FACTS = [
    ("52 lakh", "Weddings expected in the 2026 season (21 Nov – 15 Dec), per CAIT"),
    ("₹7.5 lakh cr", "Estimated spending in that season, up from ₹3.75 lakh crore in 2022"),
    ("₹1.2 lakh cr", "Share of the 2026 season spent on jewellery, the single biggest category"),
    ("₹4–5 cr+", "Typical budget for a premium wedding, per CAIT"),
]

JEWELLERY = [
    ("The world’s diamond workshop", "Surat in Gujarat cuts and polishes the large majority of the world’s diamonds, and Mumbai’s Bharat Diamond Bourse is one of the biggest diamond trading centres anywhere.", "Diamonds"),
    ("Gold, by the tonne", "India and China are the world’s two largest consumers of gold jewellery. In India, gold is both adornment and savings, and the bride’s jewellery is the centrepiece of every wedding.", "Gold"),
    ("Jaipur’s gemstones", "Jaipur is a global centre for cutting coloured gemstones, especially emeralds, and the home of kundan and meenakari, the Mughal-era setting and enamelling techniques.", "Gemstones"),
    ("India in European high jewellery", "Cartier’s Tutti Frutti style grew out of carved Indian gemstones, and the house’s 1928 Patiala Necklace, made for the Maharaja of Patiala, remains one of the most famous jewels of the 20th century.", "Heritage"),
]

WATCH_POINTS = [
    ("Duties falling", "The India–EFTA trade agreement, in force since October 2025, is phasing out the 22% duty on Swiss watches in equal yearly steps until 2031. Most top brands keep prices aligned globally, so the effect shows up gradually rather than as sudden price cuts.", "Trade"),
    ("Fast growth", "Swiss watch exports to India rose 25.2% to CHF 274 million in 2024, according to the Federation of the Swiss Watch Industry, and grew another 12.7% in the first half of 2025, while the global market was flat to slightly down.", "Data"),
    ("New boutiques", "Audemars Piguet returned with its first dedicated Indian boutique at Jio World Plaza in December 2026, a 102 m² store run with Kapoor Watch Company and designed around a lotus motif. The same month OMEGA opened a Bengaluru flagship on Lavelle Road.", "Retail"),
    ("Beyond the metros", "Titan’s Helios Luxe opened a luxury watch store in Bhopal in November 2026, one sign that luxury watch demand is spreading to India’s second-tier cities.", "Reach"),
]

EYEWEAR = [
    ("A market coming of age", "India’s eyewear market was worth about ₹79,000 crore in FY25 and is forecast to reach about ₹1.48 lakh crore by FY30. Most of it is still unorganised, which leaves room for considered, design-led brands.", "Market"),
    ("Lenskart goes public", "Lenskart listed on 10 November 2025, raising ₹7,278 crore with an issue about 28 times subscribed. That is the clearest sign yet that eyewear is now a mainstream investment story in India.", "Capital"),
    ("Independent luxury", "Beyond the big logos, a growing circle of Indian opticians now stocks independent design houses such as MYKITA, VAVA and Garrett Leight, the space design.eyez was set up to serve.", "design.eyez"),
]

KJO = ("Karan Johar: India’s eyewear buff",
       "If one person has made statement eyewear a talking point in India, it’s the filmmaker Karan Johar. He has been photographed in oversized and avant-garde frames from Bottega Veneta, Valentino, Tom Ford, Balmain and Loewe, has worn LED-lit sunglasses to a runway show, and chose 24-karat gold-plated Anna-Karin Karlsson sunglasses for the Met Gala. He even lent his name to a mass-market “Karan Johar Favorites” edit with Lenskart. For him, glasses are the outfit, not an accessory.")

FUTURE = [
    ("Not enough luxury malls", "Brands want space faster than India can build it. A March 2026 report counted only four luxury-focused malls in the pipeline, including the DLF Emporio expansion and projects in Mumbai, Hyderabad and Gurugram, and most will take years. Worldmark Aerocity Phase 2 in Delhi is due in 2027.", "Retail"),
    ("A wider premium base", "About 20 premium malls with 12.3 million sq ft of space are due across eight cities by the end of 2026, per Cushman &amp; Wakefield. These are the stepping stones for brands entering India.", "Retail"),
    ("Wealth keeps compounding", "Knight Frank forecasts India’s ultra-wealthy population will grow from 19,877 to 25,217 by 2031, and billionaires from 207 to 313.", "Wealth"),
    ("How big by 2030?", "Forecasts vary with definitions. For personal luxury goods, Euromonitor-based estimates point past US$20 bn by 2030 and Redseer sees US$24–26 bn by FY29. Bain, counting all luxury, expects the market to reach about 3.5 times today’s size by 2030.", "Outlook"),
    ("Smaller cities", "Openings in Bhopal, Visakhapatnam and other second-tier cities show luxury buyers are spreading well beyond Mumbai, Delhi and Bengaluru.", "Reach"),
    ("Cheaper Swiss imports", "Every year to 2031 the watch and chocolate duty cuts under the EFTA agreement take another step, making Switzerland’s best-known exports steadily more competitive in India.", "Trade"),
]

SOURCES = [
    ("Market size", [("IMARC — India luxury goods market", "https://www.imarcgroup.com/india-luxury-goods-market"),
                     ("Capgemini World Wealth Report 2026 (via analysis)", "https://www.firstresort.in/blogs/research/india-luxury-fashion-consumers-2026"),
                     ("Fibre2Fashion — Is India the next big luxury market?", "https://www.fibre2fashion.com/news/prime-content/fashion-news/is-india-the-next-big-luxury-fashion-market--308032-newsdetails.htm")]),
    ("Wealth", [("Knight Frank — Wealth sizing model 2026", "https://www.knightfrank.com/research/article/2026/4/wealth-sizing-model-2026-results"),
                ("Tribune — India’s ultra-wealthy forecast to 2031", "https://www.tribuneindia.com/news/business/indias-ultra-wealthy-population-forecast-to-reach-25217-by-2031-up-by-26-9-report/")]),
    ("Retail &amp; malls", [("Cushman &amp; Wakefield — Khan Market 2026", "https://www.cushmanwakefield.com/en/india/news/2026/12/khan-market-retains-among-world-most-expensive-retail-streets"),
                        ("Outlook Business — Khan Market &amp; Galleria rents 2025", "https://www.outlookbusiness.com/news/delhis-khan-market-sees-8-retail-rent-growth-in-2025-gurugrams-galleria-market-up-14-cushman-wakefield"),
                        ("Business Standard — LVMH, Gucci at Reliance’s mall (Reuters)", "https://www.business-standard.com/companies/news/lvmh-gucci-to-expand-in-india-with-new-outlets-in-reliance-s-luxury-mall-123091501377_1.html"),
                        ("Telangana Today — Jio World Plaza opens", "https://telanganatoday.com/jio-world-plaza-opened-grandly-in-mumbai-66-luxury-brands-flagship-stores-world-convention-centre"),
                        ("FashionUnited — Galeries Lafayette opens in Mumbai", "https://fashionunited.in/news/retail/galeries-lafayette-opens-first-department-store-in-india-in-mumbai/2025112052265"),
                        ("Taipei Times — India lacks mall space for luxury", "https://www.taipeitimes.com/News/biz/archives/2026/03/29/2003854632"),
                        ("Retail4Growth — 20 new premium malls by 2026", "https://www.retail4growth.com/news/top-8-cities-to-see-20-new-premium-malls-by-end-of-2026-7244"),
                        ("FashionNetwork — Hermès opens new Delhi store", "https://in.fashionnetwork.com/news/Hermes-opens-new-delhi-store,876250.html"),
                        ("Luxus Plus — Hermès’s second Mumbai boutique", "https://luxus-plus.com/hermes-a-inaugure-sa-deuxieme-boutique-a-mumbai/"),
                        ("Business of Fashion — Luxury bets on Bengaluru", "https://businessoffashion.com/articles/global-markets/luxury-bets-on-indias-silicon-valley/")]),
    ("Groups", [("Fashion Audit — Gucci in India", "https://fashionaudit.com/gucci-brand-audit/"),
                ("Luxury Daily — Kering Generation Award India", "https://www.luxurydaily.com/kering-brings-generation-award-to-india-with-reliance"),
                ("Apparel Resources — India, darling destination for luxury", "https://apparelresources.com/business-news/retail/darling-destination-luxury-brands/")]),
    ("RIMOWA, watches &amp; eyewear", [("Marketscreener — Ethos opens RIMOWA’s first Indian boutique", "https://in.marketscreener.com/quote/stock/ETHOS-LIMITED-138639351/news/Ethos-Limited-Announces-Opening-of-Rimowa-s-First-Boutique-in-India-45256775/"),
                                   ("Elle India — RIMOWA in Delhi", "https://elle.in/fashion/a-new-chapter-in-movement-rimowa-brings-its-iconic-german-craftsmanship-to-delhi-10621948"),
                                   ("Franchise India — RIMOWA Bengaluru", "https://www.franchiseindia.com/insights/en/news/rimowa-opens-first-bengaluru-store-at-phoenix-mall-of-asia.600385"),
                                   ("Business Today — Audemars Piguet at Jio World Plaza", "https://www.businesstoday.in/trending/story/nita-ambani-brings-151-year-old-swiss-watchmaker-audemars-piguet-to-jio-world-plaza-571494-2026-12-06"),
                                   ("The Luxury Chronicle — OMEGA Bengaluru flagship", "https://www.theluxurychronicle.com/india-omega-expands-its-indian-presence-with-a-bengaluru-flagship/"),
                                   ("Luxury Tribune — India’s lower tariffs on Swiss watches", "https://www.luxurytribune.com/en/the-impact-of-indias-lower-tariffs-on-swiss-watches"),
                                   ("Tribune — Swiss watches cheaper as EFTA pact begins", "https://www.tribuneindia.com/news/business/swiss-watches-chocolates-to-get-cheaper-as-india-efta-pact-comes-into-force"),
                                   ("Business Standard — Lenskart IPO subscription", "https://www.business-standard.com/markets/capital-market-news/lenskart-solutions-ipo-concludes-with-strong-28-26x-subscription-125110500564_1.html"),
                                   ("Elara Securities — Lenskart report", "https://investmentguruindia.com/editorial/uploads/news-pdf/c1f2c733_Lenskart%20Solutions%20-%20Elara%20Securities%20-%2026%20May%202026.pdf"),
                                   ("Filmfare Middle East — Karan Johar’s sunglasses", "https://filmfaremiddleeast.com/the-style-quotient-of-k-jos-sunglasses-has-us-beat-here-are-some-of-his-recent-best")]),
("Luxury eyewear", [("MarkNtel Advisors — India luxury eyewear market", "https://www.marknteladvisors.com/press-release/india-luxury-eyewear-market-growth"),
                         ("Time trends on the prevalence of myopia in India — prediction model for 2050", "https://pubmed.ncbi.nlm.nih.gov/33860952/"),
                         ("EssilorLuxottica expands retail partnership with Reliance Brands", "https://www.ewintelligence.com/retail-and-distribution/essilorluxottica-expands-retail-partnership-with-reliance-brands-in-india/107705.article"),
                         ("Essilor Stellest myopia lens in India", "https://www.indianpharmapost.com/news/essilor-stellest-lens-positioned-as-key-breakthrough-in-myopia-control-in-india-19965"),
                         ("Kering partners with Cartier on eyewear (2017)", "https://moodiedavittreport.com/double-vision-kering-partners-with-maison-cartier-in-new-eyewear-licensing-agreement/"),
                         ("Kering Eyewear India — Amarbir Singh in Optician India", "https://www.tribuneindia.com/news/business/optician-india-magazine-features-redefining-luxury-eyewear-by-amarbir-singh/"),
                         ("Eternity Lifestyles: pioneers of luxury eyewear in India", "https://visionplusmag.com/?p=162190"),
                         ("Titan Eye+ premium flagship format", "https://www.passionateinmarketing.com/titan-eye-accelerates-premiumisation-journey-with-new-flagship-store-format/index.php"),
                         ("Titan launches RUNWAY premium sunglasses retail", "https://www.afaqs.com/news/brands/titan-company-forays-into-premium-sunglasses-retail-with-runway"),
                         ("Lenskart acquires OWNDAYS", "https://inc42.com/buzz/lenskart-acquires-japans-eyewear-brand-owndays-in-a-400-mn-deal"),
                         ("Lenskart’s Telangana manufacturing facility", "https://www.business-standard.com/companies/start-ups/lenskart-plans-to-build-largest-eyewear-manufacturing-facility-in-telangana-124120901149_1.html"),
                         ("Ray-Ban Meta glasses come to India (Meta)", "https://about.fb.com/news/2025/05/ray-ban-meta-glasses-come-to-india-experience-the-future-with-meta-ai-integrated-and-multiple-styles-on-offer/")]),
    ("People &amp; designers", [("Tatler Asia — Bollywood luxury ambassadors", "https://www.tatlerasia.com/style/fashion/bollywood-stars-who-are-luxury-brand-ambassadors"),
                            ("Luxebook — Why every luxury brand wants an Indian face", "https://luxebook.in/why-does-every-luxury-brand-wants-an-indian-face-right-now/"),
                            ("Outlook Luxe — SRK &amp; Diljit at the Met Gala 2025", "https://luxe.outlookindia.com/fashion-beauty/cultural-pride-and-panache-how-shah-rukh-khan-and-diljit-dosanjh-represented-india-at-the-met-gala-2025"),
                            ("YourStory — ABFRL acquires 51% of Sabyasachi", "https://yourstory.com/weekender/aditya-birla-fashion-and-retail-acquires-designer-brand-sabyasachi"),
                            ("FashionNetwork — Sabyasachi opens in New York", "https://in.fashionnetwork.com/news/Sabyasachi-opens-first-international-store-in-new-york,1450123.html")]),
    ("Craft &amp; weddings", [("Prada Group — Made in India × Inspired by Kolhapuri Chappals", "https://www.pradagroup.com/en/news-media/press-releases-documents/2026/26-04-27-prada-kolhapuri-educational-project.html"),
                          ("Business Standard — Prada partners with LIDCOM, LIDKAR", "https://www.business-standard.com/industry/news/prada-lidcom-lidkar-kolhapuri-collaboration-125121100894_1.html"),
                          ("Robb Report India — Luxury products that celebrate Indian craft", "https://www.robbreportindia.com/style/jewellery-and-accessories/10-luxury-products-that-are-a-love-letter-to-india"),
                          ("The Week — Indian craft and luxury appropriation", "https://www.theweek.in/leisure/lifestyle/2026/04/21/indian-crafts-luxury-appropriation.html"),
                          ("CAIT — Wedding season 2025", "https://cait.in/wedding-season-2025-to-generate-₹6-5-lakh-crore-business-from-46-lakh-weddings-across-india-cait-delhi-alone-to-witness-₹1-8-lakh-crore-trade-from-4-8-lakh-weddings-indian/"),
                          ("Business Today — Where India’s wedding money goes (2026)", "https://www.businesstoday.in/latest/trends/photo/jewellery-alone-is-rs1-2-lakh-crore-where-indias-wedding-season-money-goes-569723-2026-11-26"),
                          ("The National — How much did the Ambani wedding cost?", "https://www.thenationalnews.com/lifestyle/2024/07/14/how-much-did-the-ambani-wedding-cost")]),
]

# ─────────────────────────────── PAGE ───────────────────────────────

CSS = r"""
:root{--ink:#0f0f0f;--ink-soft:#3a3a3a;--mid:#888;--rule:#e0e0e0;--bg:#fff;--bg-2:#f7f7f5;--warm:#8e7f6b;--warm-lt:#b9a98f;
--serif:'Cormorant Garamond',Georgia,serif;--sans:'Inter','Helvetica Neue',sans-serif;--max:1380px;--gutter:88px}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth;scroll-padding-top:72px}
body{font-family:var(--sans);font-weight:300;font-size:13px;line-height:1.75;color:var(--ink);background:var(--bg);-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
img{display:block;max-width:100%}
/* nav */
.li-nav{position:fixed;top:0;left:0;right:0;z-index:50;height:64px;display:flex;align-items:center;justify-content:space-between;gap:24px;
 padding:0 40px;background:rgba(255,255,255,.94);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid var(--rule)}
.wordmark{display:flex;align-items:baseline;font-family:var(--serif);font-size:22px;font-weight:300;letter-spacing:.02em;white-space:nowrap}
.wordmark i{color:var(--warm);font-style:normal}.wordmark em{font-style:italic}
.li-nav ul{display:flex;gap:22px;list-style:none;overflow-x:auto;scrollbar-width:none}
.li-nav ul::-webkit-scrollbar{display:none}
.li-nav ul a{font-size:9.5px;letter-spacing:.2em;text-transform:uppercase;color:var(--mid);white-space:nowrap;transition:color .3s}
.li-nav ul a:hover{color:var(--warm)}
.li-back{font-size:9.5px;letter-spacing:.2em;text-transform:uppercase;border-bottom:1px solid var(--ink);padding-bottom:2px;white-space:nowrap}
.li-back:hover{color:var(--warm);border-color:var(--warm)}
/* hero */
.li-hero{position:relative;min-height:92vh;display:flex;align-items:flex-end;color:#fff;overflow:hidden;background:#1d1a16}
.li-hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:.78}
.li-hero::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.15) 30%,rgba(0,0,0,.72))}
.li-hero-copy{position:relative;z-index:1;max-width:var(--max);width:100%;margin:0 auto;padding:0 var(--gutter) 80px}
.li-hero .eyebrow{color:rgba(255,255,255,.8)}.li-hero .rule-line::before{background:rgba(255,255,255,.6)}
.li-hero h1{font-family:var(--serif);font-weight:200;font-size:clamp(52px,8vw,120px);line-height:.95;letter-spacing:.01em;margin:18px 0 22px}
.li-hero h1 em{font-style:italic}
.li-hero p.lede{max-width:560px;font-size:14px;line-height:1.85;color:rgba(255,255,255,.86)}
.li-hero-credit{position:absolute;right:20px;bottom:14px;z-index:1;font-size:9px;color:rgba(255,255,255,.6);letter-spacing:.04em}
.li-hero-credit a{text-decoration:underline}
/* sections */
section{padding:104px 0 0}
section.alt{background:var(--bg-2);padding-bottom:104px;margin-top:104px}
section.alt + section{padding-top:104px}
.sec-head{max-width:var(--max);margin:0 auto;padding:0 var(--gutter) 34px;display:flex;justify-content:space-between;align-items:flex-end;gap:24px}
.eyebrow{font-size:10.5px;font-weight:300;letter-spacing:.24em;text-transform:uppercase;color:var(--warm)}
.rule-line{display:flex;align-items:center;gap:14px}.rule-line::before{content:"";width:36px;height:1px;background:var(--warm)}
h2{font-family:var(--serif);font-weight:300;font-size:clamp(34px,4vw,56px);line-height:1.08;letter-spacing:.01em;margin-top:12px}
.sec-head-right{font-size:10px;letter-spacing:.2em;text-transform:uppercase;color:var(--mid);text-align:right}
.wrap{max-width:var(--max);margin:0 auto;padding:0 var(--gutter)}
.lede-p{max-width:720px;font-size:14px;line-height:1.9;color:var(--ink-soft);margin-bottom:40px}
/* stats */
.li-stats{display:grid;grid-template-columns:repeat(3,1fr);border-top:1px solid var(--rule);border-left:1px solid var(--rule)}
.li-stat{padding:34px 28px 30px;border-right:1px solid var(--rule);border-bottom:1px solid var(--rule)}
.li-stat b{display:block;font-family:var(--serif);font-weight:200;font-size:clamp(34px,3.4vw,50px);line-height:1.05}
.li-stat span{display:block;margin-top:12px;font-size:9.5px;letter-spacing:.18em;text-transform:uppercase;color:var(--mid);line-height:1.7}
.li-note{margin-top:16px;font-size:11.5px;color:var(--mid);max-width:820px}
/* cards */
.li-cards{display:grid;grid-template-columns:repeat(3,1fr);gap:0;border-top:1px solid var(--rule);border-left:1px solid var(--rule)}
.li-cards.two{grid-template-columns:repeat(2,1fr)}
.li-cards.four{grid-template-columns:repeat(4,1fr)}
.li-card{padding:30px 28px 32px;border-right:1px solid var(--rule);border-bottom:1px solid var(--rule);background:var(--bg)}
section.alt .li-card{background:var(--bg-2)}
.li-card-tag{font-size:9px;letter-spacing:.22em;text-transform:uppercase;color:var(--warm);margin-bottom:10px}
.li-card h3{font-family:var(--serif);font-weight:400;font-size:23px;line-height:1.2;margin-bottom:10px}
.li-card p{font-size:12.5px;line-height:1.8;color:var(--ink-soft)}
/* timeline */
.li-tl{list-style:none;border-top:1px solid var(--rule)}
.li-tl li{display:grid;grid-template-columns:160px 1fr;gap:32px;padding:18px 0;border-bottom:1px solid var(--rule);align-items:baseline}
.li-tl b{font-family:var(--serif);font-weight:400;font-size:20px;color:var(--warm)}
.li-tl span{font-size:13px;line-height:1.8;color:var(--ink-soft)}
/* table */
.li-table{width:100%;border-collapse:collapse;margin-top:48px}
.li-table caption{text-align:left;font-size:10.5px;letter-spacing:.24em;text-transform:uppercase;color:var(--warm);padding-bottom:14px}
.li-table th,.li-table td{text-align:left;padding:15px 0;border-bottom:1px solid var(--rule);vertical-align:baseline}
.li-table th{font-family:var(--serif);font-weight:400;font-size:19px;width:220px;padding-right:24px}
.li-table td{font-size:12.5px;color:var(--ink-soft)}
/* figures */
.li-gallery{display:grid;grid-template-columns:repeat(3,1fr);gap:18px;margin:48px 0 0}
.li-gallery.two{grid-template-columns:repeat(2,1fr)}
.li-gallery.wide{grid-template-columns:2fr 1fr}
.li-gallery.four{grid-template-columns:repeat(4,1fr)}
.li-gallery.tall .li-img img,.li-gallery.four .li-img img{object-position:50% 22%}
.li-gallery.four .li-img{aspect-ratio:3/4}
.li-gallery.sq .li-img{aspect-ratio:1/1}
.li-gallery.sq .li-img img{object-position:50% 50%}
.li-sub{margin-top:64px;font-size:10.5px;letter-spacing:.24em;text-transform:uppercase;color:var(--warm)}
.li-sub + .li-gallery{margin-top:18px}
.li-fig{margin:0}
.li-img{aspect-ratio:4/3;overflow:hidden;background:#e9e6e0}
.li-gallery.tall .li-img{aspect-ratio:3/4}
.li-img img{width:100%;height:100%;object-fit:cover;transition:transform 1.2s ease}
.li-fig:hover .li-img img{transform:scale(1.03)}
.li-fig figcaption{margin-top:10px;display:flex;flex-direction:column;gap:3px}
.li-fig figcaption span{font-family:var(--serif);font-size:16px;color:var(--ink)}
.li-fig figcaption small{font-size:9.5px;color:var(--mid);letter-spacing:.02em}
.li-fig figcaption small a{text-decoration:underline;text-decoration-color:rgba(0,0,0,.2)}
.li-split{display:grid;grid-template-columns:1.1fr 1fr;gap:72px;align-items:start}
/* quote */
.li-quote{margin:56px auto 0;max-width:900px;text-align:center;font-family:var(--serif);font-weight:300;font-style:italic;font-size:clamp(22px,2.4vw,32px);line-height:1.45;color:var(--ink)}
.li-quote small{display:block;margin-top:14px;font-family:var(--sans);font-style:normal;font-size:9.5px;letter-spacing:.22em;text-transform:uppercase;color:var(--mid)}
/* spotlight */
.li-hero-link{display:inline-block;margin-top:22px;font-size:10px;letter-spacing:.22em;text-transform:uppercase;color:#fff;border-bottom:1px solid rgba(255,255,255,.7);padding-bottom:3px}
.li-hero-link:hover{color:var(--warm-lt);border-color:var(--warm-lt)}
.li-feature{position:relative;margin:0 0 48px;aspect-ratio:16/8;overflow:hidden;background:#eee6dd}
.li-feature img{width:100%;height:100%;object-fit:cover}
.li-feature::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(40,28,22,.62),rgba(40,28,22,.15) 70%)}
.li-feature figcaption{position:absolute;left:48px;bottom:44px;z-index:1;max-width:520px;color:#fff}
.li-feature figcaption span{display:block;font-size:10px;letter-spacing:.24em;text-transform:uppercase;color:var(--warm-lt);margin-bottom:10px}
.li-feature figcaption b{font-family:var(--serif);font-weight:300;font-size:clamp(22px,2.6vw,34px);line-height:1.25}
.li-eye-intro{gap:56px;margin-bottom:8px}
.li-story{display:grid;grid-template-columns:1fr 1fr;gap:72px;align-items:center;padding:56px 0;border-top:1px solid var(--rule)}
.li-story:first-child{border-top:0;padding-top:8px}
.li-story.flip .li-story-img{order:2}
.li-story-img{margin:0}
.li-story-img img{width:100%;aspect-ratio:1/1;object-fit:cover;background:#eee6dd}
.li-story-img small{display:block;margin-top:8px;font-size:9.5px;color:var(--mid)}
.li-story-text h3{font-family:var(--serif);font-weight:300;font-size:clamp(28px,3vw,42px);line-height:1.1;margin:6px 0 18px}
.li-story-text p:last-child{font-size:14px;line-height:1.9;color:var(--ink-soft);max-width:520px}
.li-spot{display:grid;grid-template-columns:1fr 1.3fr;gap:0;border:1px solid var(--rule);margin-top:48px;background:var(--bg)}
.li-spot-mark{background:#141210;color:#fff;display:flex;flex-direction:column;justify-content:flex-end;padding:40px;min-height:420px;position:relative;overflow:hidden}
.li-spot-mark img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 25%}
.li-spot-mark.photo::after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,transparent 45%,rgba(0,0,0,.75))}
.li-spot-mark span,.li-spot-mark b{position:relative;z-index:1}
.li-spot-mark.photo svg{display:none}
.li-spot-mark svg{position:absolute;left:50%;top:42%;width:min(78%,340px);transform:translate(-50%,-50%);color:var(--warm-lt)}
.li-spot-mark span{font-size:9.5px;letter-spacing:.24em;text-transform:uppercase;color:var(--warm-lt)}
.li-spot-mark b{font-family:var(--serif);font-weight:300;font-size:30px;line-height:1.15;margin-top:8px}
.li-spot-body{padding:40px 44px}
.li-spot-body p{font-size:14px;line-height:1.9;color:var(--ink-soft)}
/* sources & credits */
.li-src{margin-top:22px;font-size:10.5px;color:var(--mid);line-height:1.9}
.li-src a{text-decoration:underline;text-decoration-color:rgba(0,0,0,.18)}
.li-src a:hover{color:var(--warm)}
.li-sources{columns:2;column-gap:72px}
.li-sources div{break-inside:avoid;margin-bottom:28px}
.li-sources h4{font-family:var(--serif);font-weight:400;font-size:19px;margin-bottom:6px}
.li-sources a{display:block;font-size:11.5px;line-height:1.7;color:var(--ink-soft);padding:3px 0}
.li-sources a:hover{color:var(--warm)}
.li-disclaimer{margin-top:28px;font-size:11px;color:var(--mid);max-width:880px;line-height:1.8}
.li-cta{margin-top:56px;display:flex;flex-wrap:wrap;gap:14px}
.li-btn{font-size:10px;letter-spacing:.22em;text-transform:uppercase;padding:14px 22px;border:1px solid var(--ink);transition:all .3s}
.li-btn:hover{background:var(--ink);color:#fff}
footer{margin-top:104px;border-top:1px solid var(--rule);padding:36px 40px;display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;font-size:10px;letter-spacing:.18em;text-transform:uppercase;color:var(--mid)}
footer a:hover{color:var(--warm)}
@media (max-width:1100px){.li-nav ul{display:none}}
@media (max-width:1000px){
 :root{--gutter:28px}
 .li-cards,.li-cards.four{grid-template-columns:repeat(2,1fr)}
 .li-stats{grid-template-columns:repeat(2,1fr)}
 .li-split{grid-template-columns:1fr;gap:40px}
 .li-spot{grid-template-columns:1fr}
 .li-story{grid-template-columns:1fr;gap:28px;padding:40px 0}
 .li-story.flip .li-story-img{order:0}
 .li-feature{aspect-ratio:4/5}
 .li-feature figcaption{left:22px;right:22px;bottom:26px}
 .li-sources{columns:1}
 .li-gallery.four{grid-template-columns:repeat(2,1fr)}
}
@media (max-width:600px){
 :root{--gutter:20px}
 .li-nav{padding:0 18px;height:56px}
 .wordmark{font-size:19px}
 .li-hero{min-height:82vh}
 .li-hero-copy{padding-bottom:56px}
 section{padding-top:72px}
 section.alt{margin-top:72px;padding-bottom:72px}
 section.alt + section{padding-top:72px}
 .sec-head{flex-direction:column;align-items:flex-start;gap:6px}
 .sec-head-right{text-align:left}
 .li-cards,.li-cards.two,.li-cards.four{grid-template-columns:1fr}
 .li-stat{padding:24px 18px}
 .li-tl li{grid-template-columns:1fr;gap:2px}
 .li-table th{display:block;width:auto;border:0;padding-bottom:0}
 .li-table td{display:block;padding-top:4px}
 .li-gallery,.li-gallery.two,.li-gallery.wide{grid-template-columns:1fr}
 .li-gallery.four{grid-template-columns:repeat(2,1fr);gap:12px}
 .li-gallery.four .li-fig figcaption span{font-size:14px}
 .li-spot-body{padding:28px 22px}
 footer{padding:28px 20px}
}
"""

NAV = [("glance", "At a glance"), ("why", "Why India"), ("eyewear", "Eyewear"), ("retail", "Retail"), ("malls", "Malls"), ("streets", "High streets"), ("groups", "Groups"),
       ("faces", "Faces"), ("designers", "Designers"), ("runway", "Runway"), ("craft", "Craft"), ("weddings", "Weddings"), ("jewellery", "Jewellery"), ("watches", "Watches"),
       ("future", "Outlook")]


def build():
    hero_key = "umaid-bhawan" if has("umaid-bhawan") else None
    hero_img = (f'<img src="images/luxury-india/{hero_key}.jpg" alt="Umaid Bhawan Palace, Jodhpur" fetchpriority="high">'
                if hero_key else "")
    hero_credit = f'<p class="li-hero-credit">{credit_line(hero_key)}</p>' if hero_key else ""
    stats = "".join(f'<div class="li-stat"><b>{n}</b><span>{l}</span></div>' for n, l in STATS)
    timeline = "".join(f"<li><b>{d}</b><span>{t}</span></li>" for d, t in TIMELINE)
    brand_rows = "".join(f"<tr><th>{b}</th><td>{a}</td></tr>" for b, a in BRAND_ADDRESSES)
    eye_stats = "".join(f'<div class="li-stat"><b>{n}</b><span>{l}</span></div>' for n, l in EYE_STATS)
    stories = "".join(story(k, t, x, g, flip=(n % 2 == 1)) for n, (k, t, x, g) in enumerate(EYE_STORIES))
    wedding_stats = "".join(f'<div class="li-stat"><b>{n}</b><span>{l}</span></div>' for n, l in WEDDING_FACTS)
    sources = "".join(
        f'<div><h4>{grp}</h4>' + "".join(f'<a href="{E(u)}" target="_blank" rel="noopener">{t} ↗</a>' for t, u in links) + "</div>"
        for grp, links in SOURCES)
    nav = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in NAV)

    body = f"""
<nav class="li-nav">
  <a class="wordmark" href="index.html">design<i>.</i><em>eyez</em></a>
  <ul>{nav}</ul>
  <a class="li-back" href="index.html">← Main site</a>
</nav>

<header class="li-hero">
  {hero_img}
  <div class="li-hero-copy">
    <p class="eyebrow rule-line">A design.eyez briefing</p>
    <h1>Luxury in <em>India</em></h1>
    <p class="lede">The state of the world’s most talked-about new luxury market: the numbers, the new stores and malls,
    the people and designers putting India on the global map, and where it all goes next. With a special focus on luxury eyewear.</p>
    <a class="li-hero-link" href="#eyewear">Read the eyewear feature →</a>
  </div>
  {hero_credit}
</header>

<section id="glance">
  {head("At a glance", "India’s luxury moment, in numbers", "Updated " + UPDATED)}
  <div class="wrap">
    <p class="lede-p">India is still a small luxury market by global standards: it accounts for only about 2% of global personal luxury sales.
    But it is one of the fastest-growing. Wealth is compounding, global houses are opening their largest stores yet,
    and Indian talent is shaping luxury from Paris to New York.</p>
    <div class="li-stats">{stats}</div>
    <p class="li-note">Market-size estimates vary widely with definitions: from about US$10–12 bn for luxury goods
    to far larger totals once luxury travel, cars and real estate are included. Figures are from the sources listed at the end of the page.</p>
  </div>
</section>

<section id="why" class="alt">
  {head("For international readers", "Why the world is watching India", "Nine reasons")}
  <div class="wrap">
    <p class="lede-p">For global luxury houses, investors and travellers, India combines scale, growing wealth and a culture of celebration
    with a market that is still early. The reasons it is on every luxury group’s agenda:</p>
    {cards(WHY_INDIA)}
  </div>
</section>

<section id="eyewear">
  {head("The eyewear feature", "Luxury eyewear in India", "Our world")}
  <div class="wrap">
    <figure class="li-feature">{'<img src="images/luxury-india/ai-eyewear-stilllife.jpg" alt="Fine optical frames and sunglasses on pastel marble" loading="lazy">' if has('ai-eyewear-stilllife') else ''}
      <figcaption><span>Seen differently</span><b>India is learning to buy eyewear the way it buys jewellery and watches: slowly, knowledgeably, and for keeps.</b></figcaption></figure>
    <div class="li-split li-eye-intro">
      <p class="lede-p">Eyewear is one of the most personal luxury purchases: worn on the face, every day, made to a prescription. In India it is also one of the fastest-growing.
      The organised market is still small next to a vast unorganised trade, but premium frames and sunglasses are growing faster than the market as a whole,
      driven by young, affluent and well-travelled buyers who see glasses as a statement rather than a medical necessity.</p>
      <p class="lede-p">Estimates of the luxury segment vary widely, from about US$0.46 bn to US$0.9 bn for 2024 depending on the research firm and how it defines luxury,
      but every forecast points the same way: steady, high single-digit to double-digit growth for the rest of the decade.</p>
    </div>
    <div class="li-stats">{eye_stats}</div>
    <p class="li-note">Luxury segment figures from MarkNtel Advisors; whole-market figures from Elara Securities; myopia forecast from a 2021 study of urban Indian children. Other estimates differ.</p>
  </div>
</section>

<section id="eyeplayers">
  {head("Who sells it", "The groups, the chains<br>and the independents")}
  <div class="wrap">
    {cards(EYE_PLAYERS)}
  </div>
</section>

<section id="eyestories">
  {head("Stories", "Six stories shaping<br>luxury eyewear in India")}
  <div class="wrap">
    {stories}
    <p class="li-sub">From the houses design.eyez represents</p>
    {gallery([("brand-mykita", "MYKITA, Berlin"),
              ("brand-glco", "Garrett Leight California Optical, Los Angeles"),
              ("brand-vava", "VAVA Eyewear")])}
  </div>
</section>

<section id="eyefaces">
  {head("Faces &amp; frames", "Eyewear as a statement")}
  <div class="wrap">
    {gallery([("ai-eyewear-woman", "Sculptural sunglasses, a silk saree and a palace terrace"),
              ("ai-eyewear-fitting", "Every luxury frame is still fitted by hand")], "two")}
    <div class="li-spot">
      <div class="li-spot-mark{' photo' if has('kjo-cannes-sunglasses') else ''}">{'<img src="images/luxury-india/kjo-cannes-sunglasses.jpg" alt="Karan Johar in tinted sunglasses at Cannes, 2025" loading="lazy">' if has('kjo-cannes-sunglasses') else ''}<svg viewBox="0 0 340 120" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M14 34 C14 22 22 18 36 18 H136 C150 18 156 24 154 40 L148 78 C145 96 132 104 112 104 H62 C38 104 24 94 20 76 Z"/><path d="M326 34 C326 22 318 18 304 18 H204 C190 18 184 24 186 40 L192 78 C195 96 208 104 228 104 H278 C302 104 316 94 320 76 Z"/><path d="M154 38 C162 30 178 30 186 38"/><path d="M14 30 L2 26"/><path d="M326 30 L338 26"/></svg><span>Eyewear spotlight</span><b>Karan Johar</b></div>
      <div class="li-spot-body"><p class="li-card-tag">{KJO[0]}</p><p>{KJO[1]}</p>{('<p class="li-src">Pictured at the 2025 Cannes Film Festival. ' + credit_line('kjo-cannes-sunglasses') + '</p>') if has('kjo-cannes-sunglasses') else ''}</div>
    </div>
    <p class="li-sub">What comes next for luxury eyewear</p>
    {cards(EYE_NEXT, "four")}
    <div class="li-cta">
      <a class="li-btn" href="index.html#mykita">Our brands</a>
      <a class="li-btn" href="index.html#stores">Find a stockist</a>
      <a class="li-btn" href="index.html#contact">Become a stockist</a>
    </div>
  </div>
</section>

<section id="retail">
  {head("Retail milestones", "From one Hermès boutique<br>to a luxury mall in Mumbai", "2008 – 2026")}
  <div class="wrap li-split">
    <ul class="li-tl">{timeline}</ul>
    <div>
      {fig("jio-interior", "Inside Jio World Centre, Mumbai, home to India’s largest luxury mall", ratio="3/4")}
    </div>
  </div>
</section>

<section id="malls">
  {head("Luxury malls", "Where the flagships are", "Mumbai · Delhi · Bengaluru")}
  <div class="wrap">
    <p class="lede-p">India has very few malls built for luxury. That is why one opening, Reliance’s Jio World Plaza, changed the market:
    it gave brands like Louis Vuitton, Cartier and Dior the space for true flagships.</p>
    {cards(MALLS)}
    {gallery([("jio-world-centre", "Jio World Centre, Mumbai: Jio World Plaza sits within this complex"),
              ("jio-interior", "The luxury atrium at Jio World Centre")], "two")}
    <table class="li-table"><caption>Selected standalone boutiques</caption>{brand_rows}</table>
    <p class="li-note">Store line-ups change. Check each brand’s own store locator before visiting.</p>
  </div>
</section>

<section id="streets" class="alt">
  {head("High streets", "India’s most coveted addresses", "Cushman &amp; Wakefield 2025–26")}
  <div class="wrap">{cards(STREETS)}</div>
</section>

<section id="groups">
  {head("The groups", "LVMH, Kering, Richemont and their Indian partners")}
  <div class="wrap">
    <p class="lede-p">The world’s biggest luxury groups enter India in different ways, some through their own stores and some through joint ventures or partners.
    Behind almost every opening sits an Indian partner: Reliance, Aditya Birla or a specialist retailer.</p>
    {cards(GROUPS)}
  </div>
</section>

<section id="faces" class="alt">
  {head("The faces", "Indian ambassadors for global luxury")}
  <div class="wrap">
    <p class="lede-p">Luxury brands now want an Indian face, both to reach Indian buyers and to reach the Indian diaspora around the world.</p>
    {cards(AMBASSADORS, "four")}
    {gallery([("alia-bhatt", "Alia Bhatt, Gucci’s first Indian global ambassador, at the IIFA Awards in New York, 2017"),
              ("kjo-met-gala-2", "Karan Johar at the 2026 Met Gala, New York"),
              ("diljit-new-york", "Diljit Dosanjh at the IIFA Awards in New York, 2017"),
              ("manish-malhotra", "Couturier Manish Malhotra at the IIFA Awards in New York, 2017")], "four")}
  </div>
  {head("Global Indians", "Indians at the very top, worldwide")}
  <div class="wrap">{cards(GLOBAL_INDIANS)}</div>
</section>

<section id="designers">
  {head("Indian designers", "Ultra-luxury, made in India,<br>worn around the world")}
  <div class="wrap">
    <p class="lede-p">India’s couturiers are no longer only bridal specialists. They show in Paris, run flagships in New York,
    dress the Met Gala and attract investment from India’s largest groups.</p>
    {cards(DESIGNERS, "four")}
    {gallery([("kjo-met-gala", "Karan Johar in a gold-embroidered Manish Malhotra cape at the 2026 Met Gala"),
              ("sabyasachi-lfw", "Sabyasachi Mukherjee takes his bow at a Lakmé Fashion Week grand finale"),
              ("lfw-rahul-mishra", "Rahul Mishra’s show, the grand finale of Lakmé Fashion Week 2024"),
              ("lfw-manish-malhotra", "On the runway for Manish Malhotra, Lakmé Fashion Week 2018")], "four")}
  </div>
</section>

<section id="runway">
  {head("Runway &amp; couture", "Lakmé Fashion Week<br>and the couture calendar", "Mumbai · Delhi")}
  <div class="wrap">
    <p class="lede-p">India’s fashion calendar is where designers launch bridal and couture collections and where film stars walk as showstoppers.
    Lakmé Fashion Week in Mumbai, run with the Fashion Design Council of India (FDCI) since 2023, is the country’s best-known show.
    The FDCI’s India Couture Week in Delhi is devoted to couture and bridal wear, the collections that dress India’s biggest weddings.</p>
    {cards(RUNWAY)}
    {gallery([("lfw-aditi-lehenga", "Aditi Rao Hydari as showstopper, Lakmé Fashion Week 2024"),
              ("lfw-kareena", "Kareena Kapoor Khan at the Lakmé Fashion Week 2018 grand finale"),
              ("lfw-madhuri", "Madhuri Dixit as showstopper, Lakmé Fashion Week 2024"),
              ("lfw-kiara", "Kiara Advani on the runway, Lakmé Fashion Week 2023")], "four")}
  </div>
</section>

<section id="craft" class="alt">
  {head("Craft goes global", "Indian origin,<br>global luxury price tag", "Prada · Dior · Louis Vuitton")}
  <div class="wrap li-split">
    <div>{cards(CRAFT, "two")}</div>
    <div>{fig("rambagh-corridor", "Hand-painted walls at Rambagh Palace, Jaipur: Indian craft at its most luxurious", ratio="4/3")}</div>
  </div>
</section>

<section id="weddings">
  {head("Weddings", "The big Indian wedding")}
  <div class="wrap li-split">
    <div>
      <p class="lede-p">Weddings are India’s biggest luxury occasion, driving jewellery, couture, watches, travel and hospitality.
      The Ambani–Merchant celebrations of 2024, with a pre-wedding party in Jamnagar, a Mediterranean cruise and a wedding
      at Jio World Centre in Mumbai, became the global symbol of that spending. Press estimates of the total cost range from about
      ₹1,200 crore to US$600 million or more. These are reported estimates, not audited figures.</p>
      <div class="li-stats" style="grid-template-columns:repeat(2,1fr)">{wedding_stats}</div>
    </div>
    <div>{gallery([("umaid-lanterns", "Umaid Bhawan Palace, Jodhpur, one of India’s most sought-after wedding venues"),
                   ("umaid-columns", "The palace colonnades, built for celebration")], "tall")}</div>
  </div>
  <div class="wrap">
    {gallery([("umaid-moon", "Umaid Bhawan Palace under a full moon"),
                              ("rambagh-courtyard", "Rambagh Palace, Jaipur: the former maharaja’s residence, now a hotel and wedding destination"),
                              ("rambagh-thali", "A royal Rajasthani thali, served in silver at Rambagh Palace")])}
    <p class="li-sub">The bride: couture, crystal and heirloom jewels</p>
    {gallery([("ai-bride-blush", "Blush-pink lehenga in crystal and pearl, with polki and emerald necklaces"),
              ("ai-bride-blue", "Powder-blue lehenga with an uncut-diamond choker and pearl rani haar"),
              ("ai-bride-mandap", "Sage-green couture beneath a pastel floral mandap")], "tall")}
    {gallery([("ai-bride-sheesh", "A crystal-edged veil through a mirrored palace hall"),
              ("ai-bride-nath", "Pearl nath, jhoomar and a kundan choker with pink spinels"),
              ("ai-bride-hands", "Mehendi, diamond bangles and emerald rings on a crystal-embroidered lehenga")], "tall")}
  </div>
</section>

<section id="jewellery">
  {head("Gems &amp; jewellery", "From Mughal emeralds<br>to bridal gold", "Jaipur · Surat · Mumbai")}
  <div class="wrap">
    <p class="lede-p">Jewellery is the single largest luxury category in India, and the country sits at the centre of the global trade:
    it cuts and polishes most of the world’s diamonds, is one of the two largest buyers of gold, and Jaipur is a global hub for coloured gemstones.
    India’s jewels have also shaped European high jewellery for a century.</p>
    {cards(JEWELLERY)}
    <p class="li-sub">Indian high jewellery</p>
    {gallery([("ai-jewel-polki", "A polki diamond and emerald bridal set with pearl drops"),
              ("ai-jewel-choker", "Kundan and pastel meenakari choker with pink spinels and pearls"),
              ("ai-jewel-ranihaar", "A layered rani haar of diamonds, pearls and pink tourmaline")], "sq")}
    {gallery([("ai-jewel-chandbali", "Diamond chandbali earrings with pearl and emerald drops"),
              ("ai-jewel-case", "Diamond kadas, a ruby and an emerald ring, and pearls"),
              ("ai-gems-jaipur", "Emeralds, rubies, pink sapphires and diamonds at a Jaipur gem atelier")], "sq")}
  </div>
</section>

<section id="watches" class="alt">
  {head("Luxury watches", "Swiss watches find their<br>fastest-growing market", "India–EFTA · 2025–2031")}
  <div class="wrap">{cards(WATCH_POINTS, "two")}</div>
</section>

<section id="future" class="alt">
  {head("Outlook", "What comes next", "2027 and beyond")}
  <div class="wrap">
    {cards(FUTURE)}
    <p class="li-quote">India is not a luxury market waiting to happen.<br>It is one already happening, just faster than its malls.<small>design.eyez</small></p>
  </div>
</section>

<section id="sources">
  {head("Sources", "Sources &amp; notes")}
  <div class="wrap">
    <div class="li-sources">{sources}</div>
    <p class="li-disclaimer">Compiled by design.eyez in {UPDATED} from public reports, company announcements and news coverage. Figures are estimates
    from the cited sources and may differ between them. Where sources disagree, this page gives a range or the most cited figure.
    Brand names are trademarks of their owners. design.eyez is independent and not affiliated with the brands, groups or people
    mentioned other than the eyewear houses it represents. Photos are used under the free licences shown with each one; the bridal and jewellery images are AI-generated illustrations created for this page. Photos of public figures show them at public events; their inclusion does not imply any endorsement of, or connection with, design.eyez.</p>
  </div>
</section>

<footer>
  <a href="index.html">design.eyez · Independent luxury eyewear representation, India</a>
  <a href="#top">Back to top ↑</a>
</footer>
"""
    # alternate section backgrounds in page order
    import re as _re
    _n = [0]
    def _alt(m):
        _n[0] += 1
        return f'<section id="{m.group(1)}"' + (' class="alt">' if _n[0] % 2 == 0 else '>')
    body = _re.sub(r'<section id="([a-z-]+)"(?: class="alt")?>', _alt, body)
    page = f"""<!DOCTYPE html>
<html lang="en"><head>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-T7NG6D5GN6"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','G-T7NG6D5GN6');</script>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Luxury in India {UPDATED[-4:]}: market, malls, brands, designers &amp; weddings | design.eyez</title>
<meta name="description" content="A design.eyez briefing on luxury in India: market size, wealth, luxury malls and high streets, LVMH, Kering and Richemont, Indian ambassadors and designers, weddings, watches, eyewear and the outlook.">
<link rel="canonical" href="https://salesrep.designeyez.in/luxury-india.html">
<meta property="og:title" content="Luxury in India — a design.eyez briefing">
<meta property="og:description" content="Numbers, new stores and malls, the people and designers, and where Indian luxury goes next.">
<meta property="og:url" content="https://salesrep.designeyez.in/luxury-india.html">
{'<meta property="og:image" content="https://salesrep.designeyez.in/images/luxury-india/' + hero_key + '.jpg">' if hero_key else ''}
<meta property="og:type" content="article">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,200;0,300;0,400;1,200;1,300&family=Inter:wght@200;300;400&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body id="top">
{body}
</body></html>
"""
    open(os.path.join(ROOT, "luxury-india.html"), "w", encoding="utf-8").write(page)
    used = [k for k in CREDITS if has(k) and f"images/luxury-india/{k}.jpg" in page]
    print("written luxury-india.html;", len(page) // 1024, "KB; photos used:", ", ".join(used))


if __name__ == "__main__":
    build()
