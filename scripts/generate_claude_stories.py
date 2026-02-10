#!/usr/bin/env python3
"""
Generate high-quality boring diary stories using Claude API.
Each story is unique, on-topic, and QA'd before saving.
"""

import json
import os
import sys
import time
import random
import re
import subprocess

OUTPUT_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "claude_stories.jsonl")
PROGRESS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "generation_progress.json")

# 100 diverse mundane topics
TOPICS = [
    "buying shoes at the mall",
    "waiting at the DMV to renew a license",
    "grocery shopping on a Sunday morning",
    "folding laundry while watching nothing",
    "organizing a desk drawer",
    "commuting on the subway during off-peak hours",
    "getting a haircut at a new barber",
    "returning a package at the post office",
    "waiting for a delayed flight at the airport",
    "browsing a bookstore without buying anything",
    "doing dishes after dinner",
    "walking the dog around the neighborhood",
    "sitting in a doctor's waiting room",
    "assembling flat-pack furniture",
    "pumping gas at a quiet station",
    "picking up a prescription at the pharmacy",
    "mowing the lawn on a Saturday afternoon",
    "standing in line at a coffee shop",
    "parallel parking on a busy street",
    "cleaning the bathroom",
    "riding an elevator with a stranger",
    "waiting for the oil change at the mechanic",
    "choosing paint colors at the hardware store",
    "eating lunch alone at a diner",
    "ironing shirts for the week",
    "renewing a library card",
    "sorting through old mail",
    "sitting on a park bench during lunch break",
    "watering houseplants",
    "looking for matching socks",
    "driving through a car wash",
    "microwaving leftovers for dinner",
    "walking through a home improvement store",
    "taking out the recycling",
    "sitting in the car waiting for someone",
    "printing documents at a copy shop",
    "checking the tire pressure",
    "brushing teeth before bed",
    "vacuuming the living room",
    "feeding the cat",
    "walking to the corner store for milk",
    "sitting through a long red light",
    "reheating coffee that went cold",
    "untangling headphone wires",
    "looking for a parking spot downtown",
    "reading the back of a cereal box",
    "scheduling a dentist appointment",
    "wiping down kitchen counters",
    "waiting for a table at a restaurant",
    "tying shoelaces in the morning",
    "carrying groceries up the stairs",
    "adjusting the thermostat",
    "checking the mailbox and finding nothing",
    "sharpening a kitchen knife",
    "watching clothes tumble in the dryer",
    "counting change from a jar",
    "moving the car for street cleaning",
    "choosing which mug to use for coffee",
    "flipping through channels and finding nothing",
    "opening a window to let in fresh air",
    "peeling potatoes for dinner",
    "trying to find the right Allen wrench",
    "walking across a parking lot in light rain",
    "filling out a form at the bank",
    "replacing a light bulb",
    "waiting for the bus in mild weather",
    "scanning items at self-checkout",
    "defrosting something for dinner",
    "stretching after sitting too long",
    "looking for a pen that works",
    "sweeping the front porch",
    "putting gas station air in a tire",
    "standing in a hotel lobby waiting to check in",
    "organizing spices in the kitchen",
    "searching for a matching Tupperware lid",
    "dusting shelves in the living room",
    "taking the stairs instead of the elevator",
    "buying stamps at the post office counter",
    "selecting a shopping cart with good wheels",
    "adjusting the rearview mirror",
    "waiting for a crosswalk signal",
    "wrapping a gift in newspaper",
    "measuring a wall for a shelf",
    "cleaning glasses with a shirt hem",
    "testing pens at an office supply store",
    "sitting in a laundromat watching clothes spin",
    "locking up the house before leaving",
    "comparing prices of two nearly identical products",
    "holding the door for a stream of people",
    "plugging in a phone charger in the dark",
    "watching someone else's dog while they go inside a store",
    "standing in a slow-moving queue at the bank",
    "picking up dry cleaning",
    "choosing a seat on a half-empty train",
    "wiping fog off the bathroom mirror",
    "rolling coins into paper wrappers",
    "reading instruction manuals",
    "labeling moving boxes",
    "waiting for the microwave to finish",
    "taking a number at the deli counter",
]

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS = ["January", "February", "March", "April", "May", "June", 
          "July", "August", "September", "October", "November", "December"]

SYSTEM_PROMPT = """You are a writer creating boring diary entries designed to help people fall asleep. Your style:

- First person, present tense mixing with past tense naturally
- Overthinking narrator who notices too many mundane details
- Literary prose quality — each sentence should be well-crafted
- Roman numeral sections (I through V), each section 3-5 paragraphs
- ~500-700 words total
- The narrator actually does/experiences the topic — the story must be ABOUT the topic
- Observations are specific and original — never generic
- Gentle, meditative pace — like a warm bath for the brain
- No drama, no conflict, no excitement — just the quiet texture of ordinary life
- End with a sense of gentle completion, the task done, the day winding down

CRITICAL RULES:
- Every sentence must be UNIQUE — never reuse phrases across stories
- The story MUST be about the given topic, not generic errand observations
- No made-up words, no grammatical errors
- Section titles should relate to the actual story content
- Must have exactly 5 sections (I-V) with descriptive titles
- DO NOT include the diary entry header — just start with "I. [TITLE]"
"""

def call_claude(topic, day, month, date):
    """Call Claude API to generate a story."""
    prompt = f"Write a boring diary entry about: {topic}\n\nDiary date: {day}, {month} {date}\n\nRemember: 5 sections (I-V), ~500-700 words, every sentence unique and original. The story must actually be about {topic}."
    
    # Use the anthropic API via curl since we're on Claude Max
    import urllib.request
    import urllib.error
    
    # Read API key from environment or use the openclaw session
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    
    body = json.dumps({
        "model": "claude-3-haiku-20240307",
        "max_tokens": 2048,
        "system": SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": prompt}]
    })
    
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=body.encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01"
        }
    )
    
    try:
        resp = urllib.request.urlopen(req, timeout=120)
        data = json.loads(resp.read().decode("utf-8"))
        return data["content"][0]["text"]
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8") if e.fp else ""
        print(f"  API error {e.code}: {error_body[:200]}")
        return None
    except Exception as e:
        print(f"  Error: {e}")
        return None


def qa_story(story, topic):
    """Quality check a story. Returns (pass, issues) tuple."""
    issues = []
    
    # Check minimum length
    words = len(story.split())
    if words < 300:
        issues.append(f"Too short: {words} words")
    if words > 1200:
        issues.append(f"Too long: {words} words")
    
    # Check for Roman numeral sections
    sections_found = 0
    for num in ["I.", "II.", "III.", "IV.", "V."]:
        if num in story:
            sections_found += 1
    if sections_found < 4:
        issues.append(f"Only {sections_found}/5 sections found")
    
    # Check topic relevance (at least some topic words appear)
    topic_words = [w.lower() for w in topic.split() if len(w) > 3]
    topic_matches = sum(1 for w in topic_words if w in story.lower())
    if topic_matches == 0 and len(topic_words) > 0:
        issues.append(f"Topic words not found in story")
    
    # Check for common bad patterns
    bad_patterns = [
        "mutual humanity",
        "in the grand taxonomy",
        "they don't tell you about being an adult",
        "muzak drifted from ceiling speakers",
    ]
    for pattern in bad_patterns:
        if pattern.lower() in story.lower():
            issues.append(f"Contains stock phrase: '{pattern}'")
    
    # Check for sentence-level repetition within the story
    sentences = [s.strip() for s in re.split(r'[.!?]+', story) if len(s.strip()) > 20]
    seen = set()
    dupes = 0
    for s in sentences:
        normalized = s.lower().strip()
        if normalized in seen:
            dupes += 1
        seen.add(normalized)
    if dupes > 2:
        issues.append(f"{dupes} duplicate sentences within story")
    
    passed = len(issues) == 0
    return passed, issues


def load_progress():
    """Load generation progress."""
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r") as f:
            return json.load(f)
    return {"completed": 0, "failed": 0, "topics_used": []}


def save_progress(progress):
    """Save generation progress."""
    with open(PROGRESS_FILE, "w") as f:
        json.dump(progress, f)


def main():
    target = int(sys.argv[1]) if len(sys.argv) > 1 else 500
    
    # Check for API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ERROR: Set ANTHROPIC_API_KEY environment variable")
        sys.exit(1)
    
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    
    progress = load_progress()
    print(f"Starting from {progress['completed']} completed stories")
    print(f"Target: {target} stories")
    print(f"Output: {OUTPUT_FILE}")
    print()
    
    # Build topic list — cycle through topics multiple times if needed
    all_topics = []
    while len(all_topics) < target:
        shuffled = TOPICS.copy()
        random.shuffle(shuffled)
        all_topics.extend(shuffled)
    all_topics = all_topics[:target]
    
    # Skip already completed
    start_idx = progress["completed"]
    
    # Open output file in append mode
    with open(OUTPUT_FILE, "a") as f:
        for i in range(start_idx, target):
            topic = all_topics[i]
            day = random.choice(DAYS)
            month = random.choice(MONTHS)
            date = random.randint(1, 28)
            
            header = f"DIARY ENTRY: {day}, {month} {date}"
            
            print(f"[{i+1}/{target}] Generating: {topic}...")
            
            # Try up to 2 times
            story = None
            for attempt in range(2):
                raw = call_claude(topic, day, month, date)
                if raw is None:
                    print(f"  Attempt {attempt+1} failed (API error)")
                    time.sleep(5)
                    continue
                
                passed, issues = qa_story(raw, topic)
                if passed:
                    story = raw
                    break
                else:
                    print(f"  Attempt {attempt+1} QA failed: {'; '.join(issues)}")
                    if attempt == 1:
                        # Accept on second attempt even with minor issues
                        # (only reject if truly broken)
                        if len(issues) == 1 and "Too long" in issues[0]:
                            story = raw
                            print(f"  Accepting with minor issue")
                            break
            
            if story:
                # Format the full story with header
                full_text = f"{header}\n{topic.upper()}\n\n{story}"
                
                record = {
                    "text": full_text,
                    "topic": topic,
                    "header": header,
                    "words": len(story.split()),
                    "index": i
                }
                f.write(json.dumps(record) + "\n")
                f.flush()
                
                progress["completed"] = i + 1
                progress["topics_used"].append(topic)
                save_progress(progress)
                
                print(f"  ✅ {len(story.split())} words")
            else:
                progress["failed"] = progress.get("failed", 0) + 1
                save_progress(progress)
                print(f"  ❌ Skipped after 2 attempts")
            
            # Rate limiting — be gentle
            time.sleep(1)
    
    print(f"\nDone! {progress['completed']} stories saved to {OUTPUT_FILE}")
    print(f"Failed: {progress.get('failed', 0)}")


if __name__ == "__main__":
    main()
