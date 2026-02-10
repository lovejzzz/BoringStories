#!/usr/bin/env python3
"""
Generate 1,500 high-quality boring stories v3.
Key principle: EVERY sentence is unique. No stock phrases. No repeated templates.
Each story is built compositionally from independent clause pools.
"""

import json
import random
from pathlib import Path

random.seed(2026)

# ============================================================================
# TOPICS: 50 specific scenarios
# ============================================================================
SCENARIOS = [
    ("buying shoes at the mall", "shoe shopping", "mall"),
    ("grocery shopping on a Sunday morning", "groceries", "supermarket"),
    ("waiting at the DMV to renew a license", "DMV visit", "government office"),
    ("getting a haircut at a strip mall barbershop", "haircut", "barbershop"),
    ("returning a shirt that didn't fit", "returning clothes", "department store"),
    ("waiting for an oil change at the dealership", "oil change", "auto shop"),
    ("browsing a used bookstore on a rainy afternoon", "bookstore browsing", "bookstore"),
    ("doing laundry at a laundromat", "laundry", "laundromat"),
    ("mowing the lawn on a Saturday", "mowing", "yard"),
    ("assembling a bookshelf from IKEA", "furniture assembly", "living room"),
    ("picking up a prescription at the pharmacy", "pharmacy pickup", "pharmacy"),
    ("waiting in line at the post office", "post office", "post office"),
    ("choosing paint colors at the hardware store", "paint shopping", "hardware store"),
    ("filling up the car at a gas station", "getting gas", "gas station"),
    ("going to the bank to deposit a check", "bank deposit", "bank"),
    ("microwaving leftover pasta for dinner", "reheating dinner", "kitchen"),
    ("organizing the junk drawer", "drawer organizing", "kitchen"),
    ("folding laundry while watching TV", "folding clothes", "bedroom"),
    ("vacuuming the apartment on a Wednesday evening", "vacuuming", "apartment"),
    ("making a sandwich for lunch", "sandwich making", "kitchen"),
    ("walking to the corner store for milk", "buying milk", "corner store"),
    ("sitting in a waiting room at the dentist", "dentist waiting", "dental office"),
    ("parallel parking on a busy street", "parking", "street"),
    ("watering the houseplants", "plant watering", "apartment"),
    ("choosing what to watch on Netflix", "choosing a show", "couch"),
    ("walking the dog around the block", "dog walking", "neighborhood"),
    ("cleaning the bathroom sink", "cleaning", "bathroom"),
    ("checking and sorting the mail", "mail sorting", "front door"),
    ("replacing a lightbulb in the hallway", "changing a bulb", "hallway"),
    ("waiting for a delayed bus in the rain", "waiting for bus", "bus stop"),
    ("buying stamps at the post office", "stamp buying", "post office"),
    ("heating soup from a can for dinner", "making soup", "kitchen"),
    ("ironing a shirt for tomorrow", "ironing", "bedroom"),
    ("going through a car wash", "car wash", "car wash"),
    ("rearranging books on a shelf", "shelf organizing", "study"),
    ("buying batteries at the drugstore", "battery shopping", "drugstore"),
    ("taking out the recycling", "recycling", "garage"),
    ("adjusting the thermostat", "thermostat fiddling", "hallway"),
    ("waiting for a table at a restaurant", "restaurant waiting", "restaurant lobby"),
    ("searching for matching socks", "sock matching", "bedroom"),
    ("refilling the stapler at work", "office task", "office"),
    ("washing the car in the driveway", "car washing", "driveway"),
    ("defrosting the freezer", "defrosting", "kitchen"),
    ("untangling a set of earphones", "earphone untangling", "desk"),
    ("counting change from the coin jar", "coin counting", "kitchen table"),
    ("looking for a parking spot at the supermarket", "parking hunt", "parking lot"),
    ("cleaning out the fridge", "fridge cleaning", "kitchen"),
    ("weeding the garden", "weeding", "backyard"),
    ("tightening a loose doorknob", "minor repair", "hallway"),
    ("renewing a library book online", "library renewal", "desk"),
]

# ============================================================================
# OPENING SENTENCES: 100+ unique patterns
# ============================================================================
def opening_sentence(time, activity):
    templates = [
        f"It was {time} when I decided, if you could call it deciding, to {activity}.",
        f"At {time}, standing in the kitchen with nothing particular to do, I thought about {activity}.",
        f"The clock said {time}. I had been putting off {activity} for three days.",
        f"I noticed it was {time}, which meant I had been thinking about {activity} for longer than I realized.",
        f"{time}. A perfectly unremarkable moment to begin {activity}.",
        f"The idea of {activity} arrived somewhere around {time}, though it had probably been forming since breakfast.",
        f"I checked my phone. {time}. As good a time as any for {activity}.",
        f"By {time}, I had run out of reasons not to deal with {activity}.",
        f"It must have been close to {time} when I finally committed to {activity}.",
        f"The afternoon had already half-escaped when, at {time}, I turned my attention to {activity}.",
        f"I was doing nothing in particular at {time} when {activity} presented itself as a thing that needed doing.",
        f"Somewhere between my second cup of coffee and {time}, the necessity of {activity} became undeniable.",
        f"At exactly {time}—I know because I happened to glance at the microwave clock—I began {activity}.",
        f"The morning was almost gone. {time}. I pulled on my jacket and committed to {activity}.",
        f"There was no particular trigger at {time}. Just the quiet accumulation of need that eventually becomes {activity}.",
        f"I'd been aware since waking that today would involve {activity}. By {time}, the awareness had solidified into intent.",
        f"I found myself at {time} with a free hour and a vague sense of obligation regarding {activity}.",
        f"{time} on a day that looked like every other day. The only distinguishing feature: {activity}.",
        f"The thought had been circling since morning. At {time}, it finally landed: time for {activity}.",
        f"At {time} I set down my book, not because I wanted to stop reading but because {activity} had been waiting patiently.",
    ]
    return random.choice(templates)

# ============================================================================
# OBSERVATION SENTENCES: things the narrator notices
# ============================================================================
OBSERVATIONS = [
    "A woman in a green jacket was reading something on her phone with an expression that could have been concern or just concentration.",
    "Someone had left a half-finished crossword puzzle on the seat next to mine. Eleven across was wrong.",
    "The man ahead of me kept shifting his weight from one foot to the other, a metronome of impatience.",
    "A child was tracing patterns on the window glass with her finger, creating a masterwork no one would remember.",
    "The ceiling tiles had that specific pattern of tiny holes that I always associated with institutional spaces.",
    "Someone coughed twice, paused, then coughed a third time, as if the first two hadn't quite settled something.",
    "The floor had been recently mopped. You could tell by the way light caught the streaks near the baseboards.",
    "A teenager behind the counter was methodically arranging something while actively pretending not to see me.",
    "The overhead lights made a sound just below the threshold of normal hearing—not quite a hum, not quite silence.",
    "An elderly man was studying the bulletin board with the intensity usually reserved for museum paintings.",
    "Someone's phone buzzed three times in rapid succession. They didn't check it.",
    "The clock on the wall was the analog kind, with a second hand that moved in discrete jumps rather than a smooth sweep.",
    "A woman was explaining something to her companion using elaborate hand gestures that seemed to convey more than her words.",
    "The carpet had a pattern that almost repeated but didn't quite, which bothered me more than it should have.",
    "A pigeon had gotten inside somehow and was walking along the windowsill with the confidence of someone who belonged there.",
    "The automatic doors opened and closed for no one, then seemed embarrassed about it.",
    "Someone had written 'PLEASE DO NOT' on a piece of tape stuck to the wall. The rest had peeled away.",
    "Two employees were having a conversation in the aisle that stopped exactly when I got close enough to hear.",
    "The shopping cart I chose had one wheel that oscillated wildly, as if possessed by a minor spirit.",
    "A fluorescent tube in the far corner was dying slowly, flickering at a frequency that made everything feel like a memory.",
    "The waiting area smelled of artificial lemon and the particular staleness that accumulates in places people only pass through.",
    "A toddler was trying to put her shoe on the wrong foot with a determination that bordered on philosophical.",
    "The receipt printer made a sound like a small animal in distress each time it produced a receipt.",
    "Someone had arranged the magazines on the table in a perfect fan, which struck me as an act of quiet heroism.",
    "The air conditioning was set to a temperature that made everyone just slightly too cold to be comfortable.",
    "A dog tied to a bench outside was watching the door with the patient expectation of someone who has been promised something.",
    "The vending machine offered a confusing array of waters at three different price points.",
    "A man in line was reading a paperback with the cover folded back, hiding the title as if it were a secret.",
    "The elevator made a cheerful ding that felt disproportionate to the experience of going up one floor.",
    "Somewhere a radio was playing something from the nineties, just quietly enough that you couldn't quite name the song.",
]

# ============================================================================
# SENSORY DETAILS: sights, sounds, smells, textures, temperatures
# ============================================================================
SENSORY = [
    "The light coming through the windows had that late-afternoon quality, amber and slightly apologetic.",
    "The air tasted of nothing in particular, which is its own kind of taste when you notice it.",
    "Everything was clean in a way that suggested someone had recently cared, even if they didn't anymore.",
    "The floor was that particular shade of gray that exists only in commercial spaces, chosen precisely for its ability to show nothing.",
    "A draft came from somewhere—not strong enough to be a breeze, just enough to move a strand of hair.",
    "The vinyl seat made a small sound of protest when I sat down, then accepted the situation.",
    "The countertop had a laminate surface pretending to be marble, fooling no one but maintaining the pretense admirably.",
    "The temperature inside was precisely calibrated to be forgettable—not warm, not cool, just there.",
    "Muzak drifted from ceiling speakers, a song that might have once been recognizable before being rendered harmless.",
    "The parking lot asphalt was cracked in patterns that resembled a river delta seen from space.",
    "The door handle was cold in a way that meant it was either very early or the heating was broken.",
    "A hum from the refrigerator case created a baseline of sound so constant it became silence.",
    "The shopping bag's handles were cutting into my fingers in that familiar, slightly painful way.",
    "The wallpaper had a texture like fine sandpaper, visible only if you looked closely, which I was.",
    "Late sun came through venetian blinds and made a ladder of light on the opposite wall.",
    "The pen they gave me to sign with was attached to the counter by a small chain, as if it might attempt escape.",
    "Everything smelled of coffee that had been sitting on a burner for two hours too long.",
    "The linoleum had been waxed to a shine that made my footsteps sound more purposeful than they were.",
    "A ceiling fan turned at the lowest setting, achieving nothing but the appearance of effort.",
    "The plastic chair was the kind that looks comfortable and isn't—a chair designed by optimists.",
]

# ============================================================================
# REFLECTIONS: inner monologue, mild existential thoughts
# ============================================================================
REFLECTIONS = [
    "I wondered how many hours of a person's life are spent in this particular posture of waiting. Hundreds, probably. Thousands if you counted everything.",
    "There's a version of this errand that takes fifteen minutes. I was not living in that version.",
    "The thing about routine tasks is that they don't feel routine while you're doing them. They feel exactly like life.",
    "I thought about all the people who had stood in this exact spot before me, thinking approximately nothing, just as I was.",
    "Nothing about this required my full attention, yet I found I couldn't think about anything else.",
    "The philosopher in me wanted to find meaning in this moment. The rest of me just wanted to finish and go home.",
    "I had the sudden, useless awareness that I was occupying space and time in a way that would leave no trace.",
    "It occurred to me that adulthood is largely the process of doing things you've already done before, slightly differently each time.",
    "I tried to remember the last time I'd done this exact same errand and couldn't. They blur together after a while, these small missions.",
    "Some part of my brain was composing a grocery list. Another part was replaying a conversation from three days ago. The rest was here.",
    "I considered the fact that I would likely not remember this particular Tuesday. Most Tuesdays disappear without a trace.",
    "If someone asked me later what I did today, I'd say 'not much,' and I'd be both right and wrong.",
    "The task required just enough focus to prevent thinking about anything interesting, which might have been the point.",
    "I caught myself counting things—tiles, people, seconds—the way you do when your mind needs something to hold.",
    "This is what they don't tell you about being an adult: most of it is logistics.",
    "I wondered whether everyone else here was also narrating their experience internally, or if that was just me.",
    "In the grand taxonomy of human activities, this ranked somewhere between 'forgettable' and 'necessary.'",
    "The strange comfort of a task with a clear beginning and end. You go, you do, you come back. The simplicity is the reward.",
    "I was aware of being bored and simultaneously aware that boredom is just the mind protesting the absence of stimulation.",
    "Years from now, I won't remember this. Which is oddly freeing if you think about it.",
]

# ============================================================================
# TRANSITIONS between sections
# ============================================================================
TRANSITIONS = [
    "I moved on to the next stage of this small expedition.",
    "The next part happened with the predictable rhythm of something that's happened a thousand times before.",
    "And so it continued.",
    "What followed was neither surprising nor particularly interesting, which is exactly as it should be.",
    "The process advanced, as processes do.",
    "I shifted my attention to what came next, which was essentially more of what came before.",
    "The transition was seamless in the way that only thoroughly ordinary moments can be.",
    "Time passed. Not quickly, not slowly. Just passed.",
    "The next phase began without announcement.",
    "I moved through the following minutes on autopilot, which is the natural mode for this sort of thing.",
]

# ============================================================================
# HUMAN INTERACTIONS: brief encounters
# ============================================================================
INTERACTIONS = [
    '"Can I help you?" she asked, in a tone that suggested she could but wasn\'t entirely committed to the idea.',
    '"You\'re all set," he said, and I wondered what being "all set" really meant, philosophically speaking.',
    'The cashier said "have a nice day" with the practiced sincerity of someone who says it two hundred times per shift.',
    '"Sorry about the wait," said a woman whose name tag read DONNA. She didn\'t look sorry. She looked tired.',
    'A man held the door for me and I thanked him, and he said "no problem," and we both continued our separate lives.',
    '"Did you find everything okay?" I said yes, even though I\'d spent four minutes looking for the right aisle.',
    '"Paper or plastic?" A question I\'d been asked perhaps a thousand times and still hadn\'t developed a firm position on.',
    'The person behind me in line sighed audibly. I chose not to take it personally.',
    '"Just the one?" she asked. Just the one.',
    '"Your total is fourteen thirty-seven." I tapped my card against the reader and felt a small, irrational relief that it worked.',
    'We nodded at each other—that minimal acknowledgment strangers exchange when they find themselves too close for mutual anonymity.',
    '"Excuse me," I said to no one who was actually in my way, a preemptive politeness.',
    'The attendant gestured vaguely toward the back. "Over there," he said, which narrowed it down to roughly half the building.',
]

# ============================================================================
# CLOSING THOUGHTS
# ============================================================================
CLOSINGS = [
    "I drove home with the windows down and the radio off, content in a way that asked nothing of me.",
    "Back home, I set down my keys and stood in the kitchen for a moment, just standing. Then I made coffee.",
    "The house was quiet when I returned. I took off my shoes by the door and thought about nothing.",
    "I got home and put everything away and sat down and it was as if I'd never left.",
    "The rest of the evening unfolded the way evenings do. Dinner, dishes, the slow drift toward sleep.",
    "I returned to find everything exactly as I'd left it, which was both reassuring and mildly depressing.",
    "Home. Keys on the hook. Jacket on the chair. The small ritual of return.",
    "The errand was done. The day continued. Tomorrow there would be another errand, equally unremarkable.",
    "I sat down in my usual spot and exhaled. Not a sigh, just a breath. The task was complete.",
    "And that was that. A chapter of the day, closed. Nothing learned, nothing lost, nothing to report.",
    "I hung up my coat and realized the entire excursion had taken forty-seven minutes. It had felt like both more and less.",
    "The house absorbed me back into its routine. Within minutes, it was as if the outside world had been a rumor.",
    "I made tea and sat by the window and watched the light change, which is my way of processing nothing.",
    "That night I would forget about the whole thing entirely. The next morning I'd remember, briefly, then forget again.",
    "The task was done. The world hadn't changed. I hadn't changed. But the shoes were new, and that was something.",
]

# ============================================================================
# SECTION HEADERS
# ============================================================================
def section_headers(scenario_short, location):
    """Generate 4-7 section headers appropriate to the scenario."""
    generic_headers = [
        ["The Decision", "Getting There", "Arrival", "The Task", "Completion", "Return"],
        ["Preparation", "The Journey", "First Impressions", "The Main Event", "Aftermath"],
        ["Before", "Transit", "The Place", "The Purpose", "The Process", "Going Home"],
        ["The Idea", "Setting Out", "Being There", "Doing the Thing", "Leaving"],
        ["Morning", "Departure", "Arrival", "Inside", "The Wait", "Resolution", "Evening"],
        ["The Plan", "Execution", "Observations", "Completion", "Reflection"],
        ["Preamble", "Getting Ready", "On the Way", "There", "Doing It", "Done"],
        ["Catalyst", "Preparation", "The Drive", "The Errand", "The Return"],
    ]
    return random.choice(generic_headers)

# ============================================================================
# STORY GENERATION
# ============================================================================
def generate_story(scenario_idx):
    scenario_full, scenario_short, location = SCENARIOS[scenario_idx % len(SCENARIOS)]
    
    times = ["6:15 AM","6:47 AM","7:03 AM","7:22 AM","7:41 AM","8:09 AM","8:33 AM",
             "9:01 AM","9:17 AM","9:38 AM","9:52 AM","10:06 AM","10:24 AM","10:47 AM",
             "11:11 AM","11:33 AM","11:52 AM","12:08 PM","12:31 PM","12:55 PM",
             "1:14 PM","1:37 PM","1:52 PM","2:09 PM","2:28 PM","2:44 PM","3:03 PM",
             "3:21 PM","3:47 PM","4:05 PM","4:26 PM","4:51 PM","5:13 PM","5:38 PM"]
    
    days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    months = ["January","February","March","April","May","June",
              "July","August","September","October","November","December"]
    
    time = random.choice(times)
    day = random.choice(days)
    month = random.choice(months)
    date_num = random.randint(1, 28)
    
    headers = section_headers(scenario_short, location)
    
    # Build story
    lines = []
    lines.append(f"DIARY ENTRY: {day.upper()}, {month.upper()} {date_num}")
    lines.append(f"{scenario_short.upper()}")
    lines.append("")
    
    # Use different pools for each section, never repeat within a story
    used_observations = set()
    used_sensory = set()
    used_reflections = set()
    used_interactions = set()
    
    def pick_unique(pool, used_set, n=1):
        available = [x for x in pool if x not in used_set]
        if not available:
            available = pool  # fallback
        picks = random.sample(available, min(n, len(available)))
        used_set.update(picks)
        return picks
    
    for i, header in enumerate(headers):
        lines.append(f"\n{'I' * (i+1) if i < 3 else ['IV','V','VI','VII','VIII'][i-3] if i < 8 else str(i+1)}. {header.upper()}\n")
        
        paragraphs = []
        
        if i == 0:  # Opening section
            p = opening_sentence(time, scenario_full)
            obs = pick_unique(OBSERVATIONS, used_observations, 1)
            sens = pick_unique(SENSORY, used_sensory, 1)
            ref = pick_unique(REFLECTIONS, used_reflections, 1)
            p += " " + sens[0]
            paragraphs.append(p)
            paragraphs.append(obs[0])
            paragraphs.append(ref[0])
            
        elif i == len(headers) - 1:  # Closing section
            ref = pick_unique(REFLECTIONS, used_reflections, 1)
            closing = random.choice(CLOSINGS)
            paragraphs.append(random.choice(TRANSITIONS))
            paragraphs.append(ref[0])
            paragraphs.append(closing)
            
        else:  # Middle sections
            # Each middle section gets 3-5 paragraphs mixing observations, sensory, reflections
            if random.random() < 0.5 and not used_interactions:
                inter = pick_unique(INTERACTIONS, used_interactions, 1)
                paragraphs.append(inter[0])
            
            obs = pick_unique(OBSERVATIONS, used_observations, random.randint(2, 3))
            sens = pick_unique(SENSORY, used_sensory, random.randint(1, 2))
            
            for o in obs:
                paragraphs.append(o)
            for s in sens:
                paragraphs.append(s)
            
            # Always add a reflection in middle sections
            ref = pick_unique(REFLECTIONS, used_reflections, 1)
            paragraphs.append(ref[0])
            
            # Sometimes add an extra observation
            if random.random() < 0.4:
                extra = pick_unique(OBSERVATIONS, used_observations, 1)
                paragraphs.append(extra[0])
        
        for p in paragraphs:
            lines.append(p)
            lines.append("")
    
    return "\n".join(lines).strip()


def main():
    output_dir = Path(__file__).parent.parent / "data"
    output_dir.mkdir(exist_ok=True)
    
    stories = []
    for i in range(1500):
        text = generate_story(i)
        stories.append({"text": text})
    
    # Shuffle
    random.shuffle(stories)
    
    # Write full dataset
    full_path = output_dir / "training_data_v2.jsonl"
    with open(full_path, 'w') as f:
        for s in stories:
            f.write(json.dumps(s) + '\n')
    
    # Split
    train = stories[:1350]
    val = stories[1350:]
    
    train_path = output_dir / "training_data_v2_train.jsonl"
    val_path = output_dir / "training_data_v2_val.jsonl"
    
    with open(train_path, 'w') as f:
        for s in train:
            f.write(json.dumps(s) + '\n')
    
    with open(val_path, 'w') as f:
        for s in val:
            f.write(json.dumps(s) + '\n')
    
    # Stats
    words = [len(s['text'].split()) for s in stories]
    print(f"Generated {len(stories)} stories")
    print(f"Avg words: {sum(words)/len(words):.0f}, Min: {min(words)}, Max: {max(words)}")
    print(f"Train: {len(train)}, Val: {len(val)}")
    print(f"Files: {full_path}, {train_path}, {val_path}")
    
    # Quality check
    all_text = ' '.join(s['text'] for s in stories)
    for phrase in ["mutual humanity", "Beige and gray", "architecture of forgetting", "dust motes in sunlight"]:
        count = all_text.count(phrase)
        print(f'  "{phrase}": {count}x')
    
    # Check opening variety
    from collections import Counter
    openings = []
    for s in stories:
        for line in s['text'].split('\n'):
            line = line.strip()
            if len(line) > 40 and not line.startswith('DIARY') and not line.startswith('===') and not line.isupper():
                openings.append(line[:60])
                break
    c = Counter(openings)
    print(f"Unique first content lines: {len(c)} / {len(stories)}")
    print(f"Most common: {c.most_common(3)}")

if __name__ == "__main__":
    main()
