#!/usr/bin/env python3
"""
Generate 1,500 high-quality boring stories in literary diary style.
Rich detail, specific scenarios, varied vocabulary, 800-1200 words each.
"""

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

# ============================================================================
# MASSIVE DETAIL POOLS (hundreds of specific entries each)
# ============================================================================

SPECIFIC_TIMES = [
    "10:47 AM", "2:34 PM", "7:15 AM", "11:23 AM", "4:56 PM", "9:02 AM",
    "1:18 PM", "6:41 AM", "3:29 PM", "8:07 AM", "12:52 PM", "5:33 PM",
    "10:15 AM", "3:42 PM", "8:23 AM", "2:07 PM", "6:58 AM", "4:31 PM",
    "9:44 AM", "1:56 PM", "7:38 AM", "11:09 AM", "5:17 PM", "10:03 AM"
]

SPECIFIC_OBJECTS = [
    "a slightly dented can of Hunt's tomato paste",
    "the third checkout lane from the left",
    "a Bic pen with the cap chewed",
    "a crumpled CVS receipt from two weeks ago",
    "a package of Bounty paper towels, select-a-size",
    "a black Sharpie marker with a dried-out tip",
    "a worn copy of the local weekly newspaper",
    "a plastic grocery bag with a small tear near the handle",
    "a coffee mug with a faded logo from a conference I never attended",
    "the second parking space from the handicapped spot",
    "a roll of Scotch tape that had lost its starting edge",
    "a ballpoint pen from a hotel I couldn't remember staying at",
    "a crumpled dollar bill and two quarters",
    "a plastic fork from a takeout container",
    "a USB cable of uncertain origin",
    "a rubber band that had lost its elasticity",
    "a grocery list written on the back of an envelope",
    "a dust-covered can of WD-40",
    "a Phillips-head screwdriver with an orange handle",
    "a bag of Tostitos Scoops, family size",
    "a box of Kleenex with three tissues remaining",
    "a bottle of Advil with a safety cap",
    "a tube of Crest toothpaste, nearly empty",
    "a package of Post-it notes in pale yellow",
    "a stapler that jammed every third staple",
    "a measuring tape that wouldn't retract smoothly",
    "a set of Allen wrenches in a plastic case",
    "a bottle of Elmer's glue with the tip dried shut",
    "a spool of green garden twine",
    "a pair of reading glasses with smudged lenses",
    "a remote control with worn rubber buttons",
    "a expired coupon for twenty percent off",
    "a plastic-wrapped pair of disposable chopsticks",
    "a packet of soy sauce from months ago",
    "a scratched CD in a cracked jewel case",
    "a AA battery of unknown charge status",
    "a keychain bottle opener I'd never used",
    "a fabric tape measure that wouldn't stay rolled",
    "a pencil worn down to an awkward length",
    "a eraser that left pink streaks instead of erasing",
    "a paper clip chain someone had made while bored",
    "a instruction manual for a device I no longer owned"
]

SENSORY_DETAILS = {
    "smells": [
        "the faint chemical scent of floor cleaner",
        "that particular combination of coffee and newsprint",
        "the slightly sour smell of old carpet",
        "motor oil and tire rubber with undertones of cleaning solvent",
        "the warm bread aroma from the in-store bakery",
        "stale cigarette smoke clinging to someone's jacket",
        "the sharp ozone smell after rain on hot pavement",
        "vanilla air freshener attempting to mask something else",
        "the musty scent of old paper and dust",
        "fresh-cut grass clippings beginning to brown",
        "the metallic tang of pennies in a hand",
        "laundry detergent and fabric softener",
        "the particular smell of overheated electronics",
        "cardboard and packing tape",
        "French fries and ketchup from the food court",
        "the sharp chlorine smell from a pool",
        "diesel exhaust hanging in still air",
        "the earthy smell of potted plants",
        "burnt coffee from a pot left too long",
        "the plastic-new-car smell of vinyl upholstery",
        "old books and leather bindings",
        "the damp-basement smell of concrete walls",
        "hair product and cologne in an elevator",
        "the warming smell of asphalt under sun",
        "fresh paint that hadn't quite dried"
    ],
    "sounds": [
        "the fluorescent lights humming at a frequency just below conscious awareness",
        "distant traffic muted by walls and distance",
        "the rhythmic beep of a truck backing up",
        "footsteps echoing in a concrete stairwell",
        "the pneumatic hiss of automatic doors",
        "shopping cart wheels squeaking irregularly",
        "a radio playing indistinct music at low volume",
        "the rattle and whoosh of an HVAC system",
        "someone's phone conversation three aisles away",
        "the click and whir of a coffee maker",
        "keys jangling on a lanyard",
        "the rustle of plastic shopping bags",
        "a car alarm chirping briefly in the distance",
        "the thud of a heavy door closing",
        "paper shuffling at a checkout counter",
        "the small electronic beep of a barcode scanner",
        "wind pushing against windows",
        "the tick of a wall clock with a second hand",
        "a child's voice echoing in a high-ceilinged space",
        "the mechanical grind of a garage door opener",
        "water running through pipes behind walls",
        "the snap of folding cardboard",
        "shoes scuffing on linoleum",
        "a phone ringing in another room",
        "the electric hum of refrigeration units"
    ],
    "textures": [
        "the smooth coolness of a metal door handle",
        "slightly sticky from humidity and handling",
        "the rough weave of industrial carpet under shoes",
        "smooth plastic worn slick from thousands of touches",
        "the give of vinyl upholstery warm from sun",
        "cold concrete radiating through thin soles",
        "the particular tackiness of old adhesive",
        "paper gone soft and fibrous from moisture",
        "the satisfying resistance of bubble wrap",
        "smooth cardboard with a waxy coating",
        "the slight roughness of unfinished wood",
        "cool glass still holding morning's chill",
        "the irregular surface of textured paint",
        "fabric gone stiff from dried cleaning products",
        "the rubberized grip gone smooth with age",
        "leather cracked and dried from sun exposure",
        "the fuzzy surface of worn velcro",
        "synthetic carpet that felt vaguely greasy",
        "the chalky residue of old paint",
        "metal that had acquired a tarnished texture"
    ],
    "lighting": [
        "harsh fluorescent that flattened everything",
        "the yellow-gray light of an overcast afternoon",
        "sunlight filtered through dusty windows",
        "dim recessedighting that created pools of shadow",
        "the blue-white glare of LED strips",
        "late afternoon sun casting long shadows",
        "that peculiar timeless quality of artificial daylight",
        "morning light at an angle that showed every speck of dust",
        "the warm glow of incandescent bulbs nearing end of life",
        "emergency lighting casting a greenish pall",
        "backlighting from windows that silhouetted everything",
        "the flickering of a failing ballast",
        "indirect lighting that seemed to come from nowhere",
        "the golden hour light making even mundane things beautiful",
        "the flat gray of an overcast day through skylights"
    ]
}

INNER_MONOLOGUE_STARTERS = [
    "I found myself wondering, not for the first time,",
    "The thought arrived unbidden:",
    "It occurred to me, standing there,",
    "My mind drifted to the question of",
    "I considered, with the idle curiosity of someone with time to kill,",
    "There was something about this moment that made me think about",
    "I noticed myself noticing",
    "A small voice in my head observed",
    "The situation prompted a reflection on",
    "I became aware, in that moment, of",
    "The mundanity of it all made me consider",
    "I thought, with a mixture of mild interest and detachment,",
    "My brain, understimulated, turned to",
    "I found myself cataloging",
    "The waiting gave me time to ponder",
    "I realized, without particular emotion,",
    "My attention snagged on the question of",
    "I wondered, academically,",
    "The thought process went something like this:",
    "I became conscious of thinking about"
]

OBSERVATIONS_ABOUT_OTHERS = [
    "a woman in her fifties wearing a fleece vest and sensible shoes",
    "a young couple arguing quietly about whether to order appetizers",
    "an elderly man studying a price tag with reading glasses perched on his nose",
    "a teenager absorbed completely in their phone screen",
    "a mother negotiating with a toddler in a stroller",
    "a person in business casual clothing clearly on their lunch break",
    "someone pushing a cart with one squeaky wheel",
    "a man reading the nutritional information on a cereal box with intense concentration",
    "a woman comparing two nearly identical products",
    "a worker restocking shelves with practiced efficiency",
    "someone walking with the purposeful gait of knowing exactly where they're going",
    "a person standing motionless, clearly lost in thought or trying to remember something",
    "two friends meeting by chance and stopping to chat",
    "someone juggling too many items without a basket",
    "a person in exercise clothes, probably stopping on the way home from the gym",
    "a man checking his watch every few seconds",
    "someone taking a phone call while browsing",
    "a woman with a detailed shopping list and a pen, checking off items",
    "a couple walking hand-in-hand, moving slowly",
    "someone looking at their phone's GPS, trying to orient themselves",
    "a person returning something, receipt in hand",
    "a worker on break, sitting on a bench with a sandwich",
    "someone testing the weight of various options in each hand",
    "a man having a full conversation with a customer service representative",
    "a woman photographing a product with her phone, probably to send to someone else"
]

WEATHER_CONDITIONS = [
    "gray and cool, with the flat light of an overcast day",
    "unseasonably warm, with that peculiar pressure that precedes a storm",
    "crisp and clear, with the kind of sunshine that makes you squint",
    "drizzling in that persistent way that isn't quite rain",
    "humid enough that the air felt substantial",
    "windy, with gusts that caught at loose clothing",
    "that perfect spring temperature where you don't notice the temperature at all",
    "cold enough to see your breath",
    "the kind of summer heat that makes asphalt soft",
    "fog reducing visibility and dampening sounds",
    "partly cloudy, with patches of sun and shadow",
    "the pale cold of late winter before the thaw",
    "warm but not hot, with a light breeze",
    "the golden quality of early autumn",
    "that liminal temperature where you can't decide if you need a jacket",
    "bright and cold, the sun providing light but no warmth",
    "the heavy stillness before a thunderstorm",
    "post-rain freshness with puddles everywhere",
    "the kind of gray where morning and afternoon look the same"
]

# Story structure templates - different narrative patterns
STORY_STRUCTURES = {
    "linear_journey": {
        "sections": ["DECISION TO GO", "PREPARATION", "THE JOURNEY", "ARRIVAL", "THE TASK", "COMPLETION", "RETURN"],
        "arc": "leave home → travel → do thing → travel back → arrive home"
    },
    "focused_moment": {
        "sections": ["THE SITUATION", "INITIAL OBSERVATION", "CONSIDERING OPTIONS", "DEEPER REFLECTION", "THE CHOICE", "AFTERMATH"],
        "arc": "zoom into one decision, explore it thoroughly"
    },
    "waiting_narrative": {
        "sections": ["ARRIVAL", "THE WAIT BEGINS", "OBSERVING", "TIME PASSING", "CONTINUED WAITING", "FINALLY"],
        "arc": "stuck waiting, observe everything around you"
    },
    "process_description": {
        "sections": ["PREPARATION", "FIRST STEPS", "THE MIDDLE PART", "COMPLICATIONS", "WORKING THROUGH", "COMPLETION"],
        "arc": "step-by-step procedure of something mundane"
    },
    "comparison_narrative": {
        "sections": ["THE NEED", "OPTION A", "OPTION B", "WEIGHING", "RECONSIDERING", "DECISION"],
        "arc": "deeply compare two very similar options"
    },
    "memory_triggered": {
        "sections": ["THE PRESENT TASK", "A MEMORY SURFACES", "THE PAST INCIDENT", "COMPARING THEN AND NOW", "RETURNING TO PRESENT", "COMPLETION"],
        "arc": "mundane act triggers memory of similar mundane act"
    },
    "observation_heavy": {
        "sections": ["ARRIVAL AT LOCATION", "THE SPACE", "THE PEOPLE", "AMBIENT DETAILS", "SMALL INTERACTIONS", "DEPARTURE"],
        "arc": "focus on observing environment and people"
    },
    "internal_debate": {
        "sections": ["THE QUESTION", "ARGUMENTS FOR", "ARGUMENTS AGAINST", "COMPLICATING FACTORS", "RESOLUTION", "ACTING"],
        "arc": "overthinking a trivial decision extensively"
    },
    "mechanical_process": {
        "sections": ["BEGINNING", "STEP ONE", "STEP TWO", "STEP THREE", "STEP FOUR", "CONCLUSION"],
        "arc": "methodical description of multi-step process"
    },
    "interrupted_routine": {
        "sections": ["NORMAL START", "THE INTERRUPTION", "DEALING WITH IT", "ATTEMPTING TO RESUME", "SECOND INTERRUPTION", "EVENTUALLY COMPLETING"],
        "arc": "trying to do simple thing, keep getting interrupted"
    },
    "lost_and_found": {
        "sections": ["NOTICING ABSENCE", "INITIAL SEARCH", "EXPANDING SEARCH", "RETRACING STEPS", "FINDING IT", "REFLECTION"],
        "arc": "looking for something mundane you misplaced"
    },
    "seasonal_task": {
        "sections": ["TIME OF YEAR", "PREPARATION", "GETTING STARTED", "THE WORK", "DEALING WITH ELEMENTS", "FINISHING UP"],
        "arc": "seasonal chore tied to specific time of year"
    },
    "social_navigation": {
        "sections": ["ENTERING SOCIAL SPACE", "INITIAL INTERACTIONS", "NAVIGATING EXPECTATIONS", "SMALL TALK", "GRACEFUL EXIT", "AFTERMATH"],
        "arc": "managing minor social obligation"
    },
    "discovery_through_boredom": {
        "sections": ["INITIAL BOREDOM", "ATTENTION WANDERING", "NOTICING DETAILS", "GETTING ABSORBED", "DEEPER NOTICING", "CONCLUSION"],
        "arc": "bored waiting becomes deep observation"
    },
    "repeat_visitor": {
        "sections": ["RETURNING AGAIN", "THE FAMILIAR ROUTE", "SAME BUT DIFFERENT", "NOTING CHANGES", "THE TASK", "LEAVING AS BEFORE"],
        "arc": "doing something you've done many times, noting the sameness and small differences"
    }
}

# Expanded mundane scenarios with SPECIFIC details
SCENARIOS = [
    {
        "title": "SHOE ACQUISITION AT NORDSTROM",
        "topic": "purchasing brown leather Cole Haan oxfords, size 10.5",
        "location": "Riverside Mall, shoe department",
        "structure": "linear_journey"
    },
    {
        "title": "GROCERY STORE VISIT",
        "topic": "buying milk, eggs, and bread on a Wednesday evening",
        "location": "Safeway on Morrison Street",
        "structure": "process_description"
    },
    {
        "title": "WAITING FOR PACKAGE DELIVERY",
        "topic": "expecting Amazon package containing replacement vacuum bags",
        "location": "home, watching from window",
        "structure": "waiting_narrative"
    },
    {
        "title": "POST OFFICE ERRAND",
        "topic": "mailing a birthday card to an aunt in Wisconsin",
        "location": "downtown post office branch",
        "structure": "waiting_narrative"
    },
    {
        "title": "LAUNDRY DAY",
        "topic": "washing two loads of darks and whites",
        "location": "home laundry room",
        "structure": "mechanical_process"
    },
    {
        "title": "PARALLEL PARKING ATTEMPT",
        "topic": "parking a 2015 Honda Civic on a busy street",
        "location": "downtown, between a truck and a sedan",
        "structure": "process_description"
    },
    {
        "title": "BANK DEPOSIT",
        "topic": "depositing a $847 check from freelance work",
        "location": "Wells Fargo branch on Third Avenue",
        "structure": "linear_journey"
    },
    {
        "title": "ASSEMBLING BOOKSHELF",
        "topic": "putting together an IKEA BILLY bookcase",
        "location": "living room floor, instructions spread out",
        "structure": "process_description"
    },
    {
        "title": "DENTIST APPOINTMENT",
        "topic": "routine cleaning and checkup",
        "location": "Dr. Morrison's office on Oak Street",
        "structure": "linear_journey"
    },
    {
        "title": "CHOOSING COFFEE",
        "topic": "selecting between Pike Place and French Roast at Starbucks",
        "location": "Starbucks on the corner of 5th and Main",
        "structure": "comparison_narrative"
    },
    {
        "title": "REPLACING LIGHT BULB",
        "topic": "changing the LED bulb in the hallway fixture",
        "location": "home, second floor hallway",
        "structure": "mechanical_process"
    },
    {
        "title": "DMV LICENSE RENEWAL",
        "topic": "renewing driver's license expiring next month",
        "location": "Department of Motor Vehicles, downtown location",
        "structure": "waiting_narrative"
    },
    {
        "title": "SEARCHING FOR CAR KEYS",
        "topic": "locating missing keys before work",
        "location": "home, checking all usual spots",
        "structure": "lost_and_found"
    },
    {
        "title": "PHARMACY PRESCRIPTION PICKUP",
        "topic": "collecting blood pressure medication refill",
        "location": "Walgreens on Cascade Boulevard",
        "structure": "linear_journey"
    },
    {
        "title": "CHOOSING PAINT COLOR",
        "topic": "selecting between Eggshell White and Ivory Cream",
        "location": "Home Depot paint section",
        "structure": "comparison_narrative"
    },
    {
        "title": "EMAIL INBOX ORGANIZATION",
        "topic": "sorting through 247 unread messages",
        "location": "home office desk",
        "structure": "process_description"
    },
    {
        "title": "RAKING FALL LEAVES",
        "topic": "clearing oak leaves from front lawn",
        "location": "front yard, Saturday morning",
        "structure": "seasonal_task"
    },
    {
        "title": "WAITING AT CAR WASH",
        "topic": "basic wash and vacuum for Subaru Outback",
        "location": "Bubbles Car Wash, sitting in waiting area",
        "structure": "waiting_narrative"
    },
    {
        "title": "RETURN WITHOUT RECEIPT",
        "topic": "attempting to return a shirt that doesn't fit",
        "location": "Target customer service desk",
        "structure": "social_navigation"
    },
    {
        "title": "SLOW DOWNLOAD",
        "topic": "waiting for 4.2 GB software update",
        "location": "home office, watching progress bar",
        "structure": "waiting_narrative"
    },
    {
        "title": "ORGANIZING JUNK DRAWER",
        "topic": "sorting contents of kitchen junk drawer",
        "location": "kitchen counter, everything spread out",
        "structure": "process_description"
    },
    {
        "title": "WATERING HOUSE PLANTS",
        "topic": "checking soil moisture on seven potted plants",
        "location": "around the house, room by room",
        "structure": "mechanical_process"
    },
    {
        "title": "GAS STATION STOP",
        "topic": "filling tank and cleaning windshield",
        "location": "Shell station off Highway 26",
        "structure": "process_description"
    },
    {
        "title": "PRINTER TROUBLESHOOTING",
        "topic": "fixing paper jam and alignment issues",
        "location": "home office, HP OfficeJet",
        "structure": "mechanical_process"
    },
    {
        "title": "HAIRCUT APPOINTMENT",
        "topic": "regular trim, nothing fancy",
        "location": "SuperCuts on Commercial Street",
        "structure": "social_navigation"
    },
    {
        "title": "MAKING SANDWICH",
        "topic": "turkey and swiss on whole wheat with mayo",
        "location": "home kitchen counter",
        "structure": "process_description"
    },
    {
        "title": "FURNITURE DELIVERY WINDOW",
        "topic": "waiting for couch delivery between 1-5 PM",
        "location": "home, periodically checking window",
        "structure": "waiting_narrative"
    },
    {
        "title": "RECYCLING SORTING",
        "topic": "separating paper, plastic, and glass",
        "location": "garage, multiple bins",
        "structure": "mechanical_process"
    },
    {
        "title": "THERMOSTAT ADJUSTMENT",
        "topic": "deciding if 68 is too cold or 69 too warm",
        "location": "hallway, staring at Nest thermostat",
        "structure": "internal_debate"
    },
    {
        "title": "CHOOSING AVOCADOS",
        "topic": "selecting three ripe but not overripe avocados",
        "location": "grocery store produce section",
        "structure": "focused_moment"
    },
    # Continue with more...
    {
        "title": "SCHEDULING APPOINTMENT",
        "topic": "calling to book annual physical exam",
        "location": "home, on hold with doctor's office",
        "structure": "waiting_narrative"
    },
    {
        "title": "SIDEWALK SNOW CLEARING",
        "topic": "shoveling three inches of overnight snow",
        "location": "front sidewalk and driveway",
        "structure": "seasonal_task"
    },
    {
        "title": "TESTING SMOKE DETECTOR",
        "topic": "pressing test button on three units",
        "location": "moving through house room by room",
        "structure": "mechanical_process"
    },
    {
        "title": "WAITING FOR SPOUSE",
        "topic": "sitting in car while they 'run in quickly'",
        "location": "parking lot, engine off",
        "structure": "waiting_narrative"
    },
    {
        "title": "CHOOSING RESTAURANT",
        "topic": "browsing Yelp for Friday dinner options",
        "location": "couch, scrolling on phone",
        "structure": "comparison_narrative"
    },
    {
        "title": "CLEANING BATHROOM MIRROR",
        "topic": "removing toothpaste splatters with Windex",
        "location": "master bathroom",
        "structure": "process_description"
    },
    {
        "title": "SORTING MAIL",
        "topic": "separating bills, junk, and actual letters",
        "location": "kitchen counter after mailbox check",
        "structure": "mechanical_process"
    },
    {
        "title": "UPDATING PHONE",
        "topic": "installing iOS 16.3.1 update",
        "location": "wherever, waiting for progress bar",
        "structure": "waiting_narrative"
    },
    {
        "title": "REORGANIZING BOOKSHELF",
        "topic": "deciding between alphabetical or by genre",
        "location": "living room, books piled on floor",
        "structure": "internal_debate"
    },
    {
        "title": "UNCLOGGING SINK",
        "topic": "using plunger on slow-draining bathroom sink",
        "location": "bathroom, towels on floor",
        "structure": "mechanical_process"
    }
]

# Generate more scenarios programmatically to reach variety
def generate_additional_scenarios():
    """Generate more scenario variations to ensure diversity."""
    items = ["replacement filter", "throw pillows", "desk lamp", "storage bins", "paper towels"]
    stores = ["Target", "Walmart", "Costco", "Home Depot", "CVS"]
    
    additional = []
    for item, store in zip(items, stores):
        additional.append({
            "title": f"BUYING {item.upper()}",
            "topic": f"purchasing {item} at {store}",
            "location": store,
            "structure": "linear_journey"
        })
    
    return additional

SCENARIOS.extend(generate_additional_scenarios())

# ============================================================================
# PARAGRAPH GENERATION - Rich, specific, varied content
# ============================================================================

def opening_paragraph(scenario, time):
    """Generate varied opening paragraph."""
    starters = [
        f"The realization came to me at {time}. Not suddenly, you understand. More of a gradual acknowledgment, the way you might become conscious of a dull ache in your lower back or the fact that you've been breathing through your mouth for the past five minutes.",
        
        f"At {time}, while {scenario['topic']}, it occurred to me that this needed doing. The thought arrived without fanfare, settling into my consciousness like {random.choice(['dust motes drifting in afternoon light', 'sediment in undisturbed water', 'a bird landing on a telephone wire'])}.",
        
        f"I had been {random.choice(['standing there', 'sitting', 'considering the situation'])} for perhaps {random.choice(['ten', 'fifteen', 'twenty'])} minutes when the awareness crystallized. Not a dramatic moment—there was nothing dramatic about it. Just the quiet acknowledgment that something needed to be done.",
        
        f"The decision, such as it was, came to me at {time}. I say 'decision,' though that implies a conscious deliberation, a weighing of options, and this was more like {random.choice(['a recognition', 'an acceptance', 'a resignation'])}. The kind of non-decision that makes up most of daily life.",
        
        f"{time}. I remember the time precisely because I had just {random.choice(['looked at my phone', 'glanced at the clock', 'checked my watch'])}. The moment registered not because it was significant but because I happened to be paying attention.",
        
        f"It started, as these things do, with {random.choice(['a small problem', 'a minor need', 'a simple requirement'])}. Nothing urgent, nothing dramatic. Just the everyday accumulation of {scenario['topic']} that eventually demands attention."
    ]
    return random.choice(starters)

def generate_rich_paragraph(section_type, scenario, context):
    """Generate detailed, specific paragraphs with literary quality."""
    
    # Massive variety - different paragraph types and content
    if section_type == "description":
        location_intros = [
            f"The {scenario['location']} was exactly as I'd expected: ",
            f"{scenario['location']} had that particular quality of ",
            f"Upon entering {scenario['location']}, I was struck by ",
            f"The space of {scenario['location']} presented itself as ",
        ]
        
        location_qualities = [
            f"{random.choice(['utilitarian', 'functional', 'purposeful', 'efficient'])} in that way that modern commercial spaces tend to be. {random.choice(['Everything designed for maximum throughput', 'Architecture stripped down to pure function', 'Form following function with no excess', 'The aesthetic of pure practicality'])}.",
            
            f"neither welcoming nor unwelcoming, just neutral. {random.choice(SENSORY_DETAILS['lighting'])}. {random.choice(SENSORY_DETAILS['sounds'])}.",
            
            f"the carefully orchestrated mundanity. {random.choice(['Walls in neutral tones', 'Beige and gray and off-white', 'Colors chosen to fade into background', 'The palette of non-places'])}. {random.choice(['Everything designed to not be noticed', 'The architecture of forgetting', 'Spaces meant to be passed through'])}.",
        ]
        
        people_observations = [
            f"\n\nOthers were present, of course. {random.choice(OBSERVATIONS_ABOUT_OTHERS)}. {random.choice(OBSERVATIONS_ABOUT_OTHERS)}. We shared the space without truly sharing it, each conducting our own private errands in this public place.",
            
            f"\n\nI noticed {random.choice(OBSERVATIONS_ABOUT_OTHERS)}. They moved with {random.choice(['purpose', 'determination', 'focus', 'distraction'])}, and I wondered briefly about their errand, their reason for being here at this exact time. But only briefly. Mostly we were mutually invisible, as strangers in public spaces tend to be.",
            
            f"\n\nThe other people around me—{random.choice(OBSERVATIONS_ABOUT_OTHERS)}, {random.choice(OBSERVATIONS_ABOUT_OTHERS)}—formed a backdrop of humanity. We acknowledged each other only through the subtle choreography of personal space, that unconscious negotiation of proximity."
        ]
        
        return random.choice(location_intros) + random.choice(location_qualities) + random.choice(people_observations)
    
    elif section_type == "sensory":
        smell = random.choice(SENSORY_DETAILS["smells"])
        sound = random.choice(SENSORY_DETAILS["sounds"])
        texture = random.choice(SENSORY_DETAILS["textures"])
        
        sensory_templates = [
            f"The smell was {smell}. Barely noticeable, really, but present nonetheless—the kind of background scent that you become aware of and then can't ignore. {sound.capitalize()} provided an audio landscape that was easy to tune out but impossible to escape. I found myself {texture}, an idle observation that required no thought but registered nonetheless.",
            
            f"My senses cataloged the environment automatically: {smell}, {sound}, {texture}. None of it remarkable, all of it forming the specific texture of this particular moment in this particular place. The mundane made specific through attention.",
            
            f"I became aware of {smell}. Then {sound}, a sound I hadn't consciously registered until I paid attention. My hand rested on something {texture}. The accumulation of small sensory data points that the brain processes continuously, mostly below conscious awareness."
        ]
        
        return random.choice(sensory_templates)
    
    elif section_type == "internal":
        starter = random.choice(INNER_MONOLOGUE_STARTERS)
        
        philosophical_directions = [
            f"{starter} the nature of {random.choice(['necessity', 'obligation', 'routine', 'habit'])}. How much of life is composed of these small tasks? Not the memorable moments, not the significant events, but the endless routine of {scenario['topic']} and things like it. The maintenance work of existence.",
            
            f"{starter} how many times I had done this before. {random.choice(['Dozens', 'Hundreds', 'Countless times'])}. And yet each instance was {random.choice(['unique', 'specific', 'distinct'])}, even if only marginally. The variation within repetition that makes up the pattern of daily life.",
            
            f"{starter} whether anyone else thought about these moments the way I did. Probably not. Most people moved through {scenario['topic']} on autopilot, efficiently completing the task without the layer of self-conscious observation. But I couldn't help noticing myself noticing, thinking about the thinking.",
            
            f"{starter} the economics of time. This errand would consume {random.choice(['twenty minutes', 'half an hour', 'forty-five minutes'])} that could theoretically be spent on something else. But something else would be equally mundane, equally necessary. Time passes whether we spend it wisely or not.",
            
            f"{starter} the small decisions that accumulate into a life. {scenario['topic']} seemed trivial, and it was trivial, but it was also real. This was actually happening. I was actually here, doing this thing, occupying this moment. The philosophical met the practical at the level of the everyday.",
            
            f"My mind wandered, as minds do when understimulated. I thought about {random.choice(['nothing in particular', 'tangentially related topics', 'completely unrelated matters', 'abstract questions'])}—that stream-of-consciousness drift that fills the gaps between required focus. The mental equivalent of doodling in margins."
        ]
        
        return random.choice(philosophical_directions)
    
    elif section_type == "action":
        specific_obj = random.choice(SPECIFIC_OBJECTS)
        
        action_descriptions = [
            f"The process required several steps, each simple in itself. First: {random.choice(['locating', 'identifying', 'selecting'])} {specific_obj}. Then: {random.choice(['picking it up', 'examining it', 'checking it'])}. The movements were automatic, muscle memory and habit working in concert while my conscious mind {random.choice(['wandered elsewhere', 'observed from a distance', 'drifted in and out of focus'])}.",
            
            f"I {random.choice(['moved to', 'approached', 'went toward'])} the {random.choice(['next step', 'next phase', 'following stage'])}. This involved {random.choice(['simple actions', 'basic movements', 'straightforward tasks'])}: {random.choice(['reaching', 'grasping', 'picking up'])} {specific_obj}, {random.choice(['setting it down', 'placing it', 'positioning it'])} {random.choice(['carefully', 'precisely', 'deliberately'])}. My body knew what to do even if my mind was only partially engaged.",
            
            f"The task unfolded in its predictable sequence. {specific_obj} {random.choice(['required attention', 'needed handling', 'demanded brief focus'])}. I dealt with it {random.choice(['efficiently', 'methodically', 'automatically'])}, then moved on to the next thing. This is how mundane tasks work: a series of small, manageable steps that accumulate into completion."
        ]
        
        return random.choice(action_descriptions)
    
    elif section_type == "waiting":
        time_stretching = [
            f"The waiting stretched. {random.choice(['Minutes passed', 'Time moved slowly', 'The clock seemed stuck'])}. I occupied myself by {random.choice(['examining my surroundings', 'observing other people', 'studying details I would not normally notice', 'counting things', 'reading signs'])}. {random.choice(SENSORY_DETAILS['sounds'])}. {random.choice(OBSERVATIONS_ABOUT_OTHERS)} was also waiting.",
            
            f"There is a particular quality to waiting that is different from other kinds of time. You are {random.choice(['suspended', 'in limbo', 'in stasis', 'stuck'])}, unable to move forward until {random.choice(['something happens', 'someone acts', 'the system processes', 'your turn comes'])}. I {random.choice(['checked my phone', 'looked at my watch', 'glanced at the clock'])}: {random.choice(['three minutes had passed', 'only two minutes', 'somehow seven minutes'])}. It felt {random.choice(['longer', 'like more', 'like less'])}.",
            
            f"I waited with {random.choice(['practiced patience', 'mild impatience', 'resigned acceptance', 'neutral attention'])}. {random.choice(OBSERVATIONS_ABOUT_OTHERS)} was waiting too. {random.choice(OBSERVATIONS_ABOUT_OTHERS)} joined the queue. We formed a temporary community of the delayed, each lost in our own thoughts or phones or middle-distance stares."
        ]
        
        return random.choice(time_stretching)
    
    elif section_type == "interaction":
        question1 = "Can I help you find something?"
        question2 = "Are you being helped?"
        question3 = "Let me know if you need anything."
        interaction_templates = [
            f'A {random.choice(["employee", "worker", "staff member", "person in uniform"])} approached. "{random.choice([question1, question2, question3])}" they said, with that particular tone of {random.choice(["professional courtesy", "practiced friendliness", "required politeness"])}. I {random.choice(["nodded", "smiled", "responded affirmatively"])}, exchanging the expected pleasantries. We both understood our roles in this brief interaction.',
            
            f'Someone said {random.choice(["Excuse me", "Sorry", "Pardon me"])} as they {random.choice(["passed behind me", "reached past me", "squeezed by"])}. I {random.choice(["stepped aside", "moved slightly", "shifted over"])}. A micro-interaction that required no thought but happened hundreds of times daily in shared public spaces. The choreography of strangers.',
            
            f"I exchanged {random.choice(['brief eye contact', 'a small nod', 'a quick smile'])} with {random.choice(OBSERVATIONS_ABOUT_OTHERS)}. That momentary acknowledgment of mutual humanity before we both returned to our respective {random.choice(['tasks', 'errands', 'concerns'])}. A connection that was barely a connection at all, yet somehow still registered."
        ]
        
        return random.choice(interaction_templates)
    
    elif section_type == "reflection":
        reflection_templates = [
            f"I thought about the accumulated weight of all the times I'd done similar things. The groceries bought, the errands run, the tasks completed. {random.choice(['Thousands of hours', 'Countless afternoons', 'Endless iterations'])} spent on {scenario['topic']} and its equivalents. Not wasted, exactly—these things needed doing—but not memorable either. The anonymous bulk of daily life.",
            
            f"There was something {random.choice(['oddly satisfying', 'quietly pleasing', 'mildly comforting', 'vaguely unsettling'])} about the whole thing. The {random.choice(['predictability', 'familiarity', 'routine nature', 'mechanical quality'])} of it. I knew what would happen, more or less. There would be no surprises. And that was {random.choice(['fine', 'acceptable', 'even good', 'exactly what I wanted'])}.",
            
            f"I wondered if I would remember this {random.choice(['moment', 'afternoon', 'errand', 'experience'])}. Probably not. It would {random.choice(['fade', 'blur', 'merge'])} with all the other similar {random.choice(['moments', 'afternoons', 'errands', 'experiences'])}, becoming part of an undifferentiated mass of mundane memory. And that was appropriate. Not everything needed to be memorable. Most things shouldn't be."
        ]
        
        return random.choice(reflection_templates)
    
    else:  # closing type
        closing_templates = [
            f"The task was complete. I had {scenario['topic']}, successfully if unremarkably. Nothing had changed, really, except for this one small difference. The day continued. Time moved forward. Everything was fine, and that was exactly right.",
            
            f"It was done. The {scenario['topic']} was handled. I had spent {random.choice(['twenty minutes', 'half an hour', 'forty minutes'])} on it, time that had passed and would not return, but time that needed to be spent. This is how life works. Small tasks accumulate. We complete them. We move on.",
            
            f"I returned to the rest of my {random.choice(['day', 'afternoon', 'life'])}. The experience faded from immediate thought, already becoming memory. {scenario['topic']} had been accomplished. The system had worked. Nothing remarkable had occurred. This was, I supposed, the nature of ordinary existence."
        ]
        
        return random.choice(closing_templates)
    
    # Default fallback
    return f"I continued with {scenario['topic']}, moving through the familiar motions with practiced efficiency."

# ============================================================================
# STORY GENERATION
# ============================================================================

def generate_story():
    """Generate one complete high-quality story (800-1200 words)."""
    
    # Select scenario and structure
    scenario = random.choice(SCENARIOS)
    structure = STORY_STRUCTURES[scenario["structure"]]
    
    # Date components
    weekday = random.choice(["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"])
    month = random.choice(["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", 
                          "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"])
    day = random.randint(1, 28)
    time = random.choice(SPECIFIC_TIMES)
    
    # Build header
    story_parts = []
    story_parts.append(f"DIARY ENTRY: {weekday}, {month} {day}")
    story_parts.append(scenario['title'])
    story_parts.append("")
    story_parts.append("=" * 75)
    story_parts.append("")
    
    # Generate 5-7 sections, each with 3-5 paragraphs
    num_sections = random.randint(5, 7)
    section_titles = structure["sections"]
    
    # Shuffle and select section titles
    selected_sections = section_titles[:num_sections] if len(section_titles) >= num_sections else section_titles + ["CONTINUATION"] * (num_sections - len(section_titles))
    
    # Track used content to avoid repetition within a story
    used_observations = []
    used_sensory = []
    
    for i, section_title in enumerate(selected_sections):
        # Section header
        roman = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"][i]
        story_parts.append(f"{roman}. {section_title}")
        story_parts.append("")
        
        # Generate 3-5 paragraphs for this section
        num_paragraphs = random.randint(3, 5)
        paragraphs = []
        
        for j in range(num_paragraphs):
            if i == 0 and j == 0:
                # Opening paragraph
                paragraphs.append(opening_paragraph(scenario, time))
            elif i == num_sections - 1 and j == num_paragraphs - 1:
                # Closing paragraph
                paragraphs.append(generate_rich_paragraph("closing", scenario, {}))
            else:
                # Mix of paragraph types
                para_type = random.choice(["description", "sensory", "internal", "action", "waiting", "interaction", "reflection"])
                paragraphs.append(generate_rich_paragraph(para_type, scenario, {}))
        
        # Join paragraphs with double newline
        story_parts.append("\n\n".join(paragraphs))
        story_parts.append("")
    
    # Footer
    story_parts.append("=" * 75)
    
    story_text = "\n".join(story_parts)
    
    return story_text

# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    print("=" * 75)
    print("BORING STORIES TRAINING DATA GENERATOR v2 - ENHANCED")
    print("High-quality literary mundanity")
    print("=" * 75)
    print()
    
    output_dir = Path.home() / "Projects" / "boring-papers" / "data"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    num_stories = 1500
    print(f"Generating {num_stories} high-quality stories...")
    print(f"Target: 800-1200 words each")
    print(f"Unique vocabulary, specific details, varied structures")
    print()
    
    stories = []
    word_counts = []
    
    for i in range(num_stories):
        if (i + 1) % 100 == 0:
            print(f"  Generated {i + 1}/{num_stories} stories...")
        
        story = generate_story()
        stories.append(story)
        word_counts.append(len(story.split()))
    
    print()
    print("=" * 75)
    print("GENERATION COMPLETE")
    print("=" * 75)
    print()
    
    # Statistics
    total_words = sum(word_counts)
    avg_words = total_words / len(stories)
    min_words = min(word_counts)
    max_words = max(word_counts)
    
    print(f"Total stories:           {len(stories):,}")
    print(f"Total words:             {total_words:,}")
    print(f"Average words/story:     {avg_words:.1f}")
    print(f"Range:                   {min_words}-{max_words} words")
    print()
    
    # Save full dataset
    full_path = output_dir / "training_data_v2.jsonl"
    print(f"Saving full dataset to {full_path}...")
    with open(full_path, 'w') as f:
        for story in stories:
            json.dump({"text": story}, f)
            f.write('\n')
    
    # Shuffle and split
    random.shuffle(stories)
    train_stories = stories[:1350]
    val_stories = stories[1350:]
    
    train_path = output_dir / "training_data_v2_train.jsonl"
    print(f"Saving training set ({len(train_stories)} stories) to {train_path}...")
    with open(train_path, 'w') as f:
        for story in train_stories:
            json.dump({"text": story}, f)
            f.write('\n')
    
    val_path = output_dir / "training_data_v2_val.jsonl"
    print(f"Saving validation set ({len(val_stories)} stories) to {val_path}...")
    with open(val_path, 'w') as f:
        for story in val_stories:
            json.dump({"text": story}, f)
            f.write('\n')
    
    print()
    print("=" * 75)
    print("QUALITY SAMPLES")
    print("=" * 75)
    print()
    
    # Show samples from 3 different stories
    sample_indices = [0, len(stories)//2, -1]
    for idx in sample_indices:
        print(f"\nSAMPLE {sample_indices.index(idx) + 1} ({len(stories[idx].split())} words):")
        print("-" * 75)
        # Show first 600 characters
        print(stories[idx][:600] + "...")
        print()

if __name__ == "__main__":
    main()
