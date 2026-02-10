#!/usr/bin/env python3
"""
Boring Stories - A cozy web interface for generating mundane diary entries
"""
import os
import random
import webbrowser
import io
import zipfile
from datetime import datetime
from threading import Timer
from typing import Optional

# Disable MPS on Mac to avoid compatibility issues
os.environ['PYTORCH_ENABLE_MPS_FALLBACK'] = '1'

from flask import Flask, render_template_string, request, jsonify, Response, send_file
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

# Force CPU usage
torch.set_default_device('cpu')

app = Flask(__name__)

# Global model variables
tokenizer = None
model = None

# Days of the week and months for prompt generation
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS = ["January", "February", "March", "April", "May", "June", 
          "July", "August", "September", "October", "November", "December"]

# Chapter title templates for different story parts
CHAPTER_TITLES = {
    'beginning': [
        "The Decision", "Getting Started", "First Thoughts", "The Idea",
        "Morning Plans", "The Beginning", "Initial Preparations"
    ],
    'early': [
        "Getting There", "The Journey", "Preparations", "Setting Out",
        "Early Steps", "The Approach", "Moving Forward"
    ],
    'middle': [
        "Arrival", "The Main Event", "Getting Down to Business", "The Process",
        "In the Thick of It", "The Experience", "Observations"
    ],
    'late': [
        "The Task", "Continuing On", "Further Developments", "Progress",
        "The Work Continues", "More Details", "The Routine"
    ],
    'end': [
        "Wrapping Up", "Finishing Touches", "The Conclusion", "Heading Home",
        "Final Thoughts", "The End", "Reflections"
    ]
}

# HTML template with embedded CSS
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Boring Stories - A Diary Generator</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Georgia', 'Crimson Text', serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #0f0f1e 100%);
            color: #e8e6e3;
            min-height: 100vh;
            padding: 2rem;
            line-height: 1.8;
        }
        
        .container {
            max-width: 900px;
            margin: 0 auto;
            background: rgba(30, 30, 46, 0.8);
            border-radius: 20px;
            padding: 3rem;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5);
            backdrop-filter: blur(10px);
        }
        
        h1 {
            font-size: 2.5rem;
            color: #f9e2af;
            text-align: center;
            margin-bottom: 0.5rem;
            font-weight: 400;
            letter-spacing: 2px;
        }
        
        .subtitle {
            text-align: center;
            color: #a6a6c0;
            font-size: 1rem;
            margin-bottom: 2.5rem;
            font-style: italic;
        }
        
        .input-group {
            margin-bottom: 1.5rem;
        }
        
        label {
            display: block;
            margin-bottom: 0.75rem;
            color: #cdd6f4;
            font-size: 1.1rem;
        }
        
        input[type="text"] {
            width: 100%;
            padding: 1rem 1.25rem;
            background: rgba(17, 17, 27, 0.6);
            border: 2px solid #45475a;
            border-radius: 12px;
            color: #e8e6e3;
            font-size: 1rem;
            font-family: inherit;
            transition: all 0.3s ease;
        }
        
        input[type="text"]:focus {
            outline: none;
            border-color: #89b4fa;
            background: rgba(17, 17, 27, 0.8);
            box-shadow: 0 0 0 3px rgba(137, 180, 250, 0.1);
        }
        
        input[type="text"]::placeholder {
            color: #6c6f85;
        }
        
        .length-selector {
            display: flex;
            gap: 1rem;
            margin-bottom: 2rem;
        }
        
        .length-option {
            flex: 1;
            padding: 1rem;
            background: rgba(17, 17, 27, 0.6);
            border: 2px solid #45475a;
            border-radius: 12px;
            color: #a6a6c0;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s ease;
            font-family: inherit;
            font-size: 1rem;
        }
        
        .length-option:hover {
            border-color: #74c7ec;
        }
        
        .length-option.selected {
            background: rgba(137, 180, 250, 0.2);
            border-color: #89b4fa;
            color: #e8e6e3;
        }
        
        .length-option .chapters {
            font-size: 0.85rem;
            color: #6c6f85;
            margin-top: 0.25rem;
        }
        
        button {
            width: 100%;
            padding: 1.25rem;
            background: linear-gradient(135deg, #89b4fa 0%, #74c7ec 100%);
            border: none;
            border-radius: 12px;
            color: #1a1a2e;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            font-family: inherit;
            letter-spacing: 1px;
        }
        
        button:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 25px rgba(137, 180, 250, 0.3);
        }
        
        button:active {
            transform: translateY(0);
        }
        
        button:disabled {
            background: #45475a;
            cursor: not-allowed;
            transform: none;
        }
        
        .progress-container {
            margin-top: 2rem;
            padding: 1.5rem;
            background: rgba(17, 17, 27, 0.4);
            border-radius: 15px;
            border: 1px solid #313244;
            display: none;
        }
        
        .progress-container.visible {
            display: block;
        }
        
        .progress-text {
            text-align: center;
            color: #a6a6c0;
            font-style: italic;
            margin-bottom: 1rem;
        }
        
        .progress-bar {
            width: 100%;
            height: 8px;
            background: rgba(69, 71, 90, 0.5);
            border-radius: 10px;
            overflow: hidden;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, #89b4fa, #74c7ec);
            width: 0%;
            transition: width 0.5s ease;
        }
        
        .story-container {
            margin-top: 2.5rem;
            padding: 2rem;
            background: rgba(17, 17, 27, 0.4);
            border-radius: 15px;
            border: 1px solid #313244;
            display: none;
        }
        
        .story-container.visible {
            display: block;
        }
        
        .story-text {
            color: #e8e6e3;
            font-size: 1.05rem;
            line-height: 1.9;
            white-space: pre-wrap;
        }
        
        .story-text h2 {
            color: #f9e2af;
            font-size: 1.5rem;
            margin-top: 2rem;
            margin-bottom: 1rem;
            font-weight: 500;
        }
        
        .story-text h2:first-child {
            margin-top: 0;
        }
        
        .story-header {
            color: #89b4fa;
            font-size: 1.2rem;
            margin-bottom: 1.5rem;
            text-align: center;
            font-weight: 600;
        }
        
        .download-buttons {
            display: flex;
            gap: 1rem;
            margin-top: 2rem;
        }
        
        .download-btn {
            flex: 1;
            padding: 1rem;
            background: linear-gradient(135deg, #a6e3a1 0%, #94e2d5 100%);
            border: none;
            border-radius: 12px;
            color: #1a1a2e;
            font-size: 1rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            font-family: inherit;
            text-decoration: none;
            display: inline-block;
            text-align: center;
        }
        
        .download-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(166, 227, 161, 0.3);
        }
        
        .download-btn:active {
            transform: translateY(0);
        }
        
        .spinner {
            text-align: center;
            padding: 3rem;
        }
        
        .spinner-icon {
            display: inline-block;
            width: 50px;
            height: 50px;
            border: 4px solid #45475a;
            border-top-color: #89b4fa;
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }
        
        .spinner-text {
            margin-top: 1rem;
            color: #a6a6c0;
            font-style: italic;
        }
        
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        
        .footer {
            text-align: center;
            margin-top: 2rem;
            color: #6c6f85;
            font-size: 0.9rem;
        }
        
        .error {
            background: rgba(243, 139, 168, 0.1);
            border: 1px solid #f38ba8;
            color: #f38ba8;
            padding: 1rem;
            border-radius: 10px;
            margin-top: 1rem;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>✨ Boring Stories ✨</h1>
        <p class="subtitle">A diary of delightfully mundane moments</p>
        
        <div class="input-group">
            <label for="topic">What mundane topic shall we explore today?</label>
            <input 
                type="text" 
                id="topic" 
                placeholder="e.g., buying shoes at the mall, organizing my desk drawer..."
                autocomplete="off"
            />
        </div>
        
        <div class="input-group">
            <label>Story length:</label>
            <div class="length-selector">
                <div class="length-option" data-length="short">
                    <div>Short</div>
                    <div class="chapters">5 chapters</div>
                </div>
                <div class="length-option selected" data-length="medium">
                    <div>Medium</div>
                    <div class="chapters">8 chapters</div>
                </div>
                <div class="length-option" data-length="long">
                    <div>Long</div>
                    <div class="chapters">12 chapters</div>
                </div>
            </div>
        </div>
        
        <button onclick="generateStory()" id="generateBtn">
            Generate Story
        </button>
        
        <div id="progressContainer" class="progress-container">
            <div class="progress-text" id="progressText">Generating chapter 1 of 8...</div>
            <div class="progress-bar">
                <div class="progress-fill" id="progressFill"></div>
            </div>
        </div>
        
        <div id="storyContainer" class="story-container">
            <div id="storyContent"></div>
        </div>
        
        <div class="footer">
            Powered by SmolLM2-360M + LoRA fine-tuning
        </div>
    </div>
    
    <script>
        const topicInput = document.getElementById('topic');
        const generateBtn = document.getElementById('generateBtn');
        const progressContainer = document.getElementById('progressContainer');
        const progressText = document.getElementById('progressText');
        const progressFill = document.getElementById('progressFill');
        const storyContainer = document.getElementById('storyContainer');
        const storyContent = document.getElementById('storyContent');
        
        let selectedLength = 'medium';
        let currentStoryData = null;
        
        // Length selector
        document.querySelectorAll('.length-option').forEach(option => {
            option.addEventListener('click', function() {
                document.querySelectorAll('.length-option').forEach(o => o.classList.remove('selected'));
                this.classList.add('selected');
                selectedLength = this.getAttribute('data-length');
            });
        });
        
        // Allow Enter key to trigger generation
        topicInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                generateStory();
            }
        });
        
        async function generateStory() {
            const topic = topicInput.value.trim();
            
            if (!topic) {
                alert('Please enter a topic first!');
                return;
            }
            
            // Reset state
            generateBtn.disabled = true;
            generateBtn.textContent = 'Generating...';
            progressContainer.classList.add('visible');
            storyContainer.classList.remove('visible');
            progressFill.style.width = '0%';
            currentStoryData = null;
            
            try {
                const response = await fetch('/generate', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ 
                        topic: topic,
                        length: selectedLength
                    })
                });
                
                const reader = response.body.getReader();
                const decoder = new TextDecoder();
                let buffer = '';
                
                while (true) {
                    const { done, value } = await reader.read();
                    if (done) break;
                    
                    buffer += decoder.decode(value, { stream: true });
                    const lines = buffer.split('\\n');
                    buffer = lines.pop();
                    
                    for (const line of lines) {
                        if (line.startsWith('data: ')) {
                            const data = JSON.parse(line.substring(6));
                            
                            if (data.type === 'progress') {
                                progressText.textContent = `Generating chapter ${data.current} of ${data.total}...`;
                                const percent = (data.current / data.total) * 100;
                                progressFill.style.width = percent + '%';
                            } else if (data.type === 'complete') {
                                currentStoryData = data;
                                displayStory(data);
                                progressContainer.classList.remove('visible');
                            } else if (data.type === 'error') {
                                throw new Error(data.error);
                            }
                        }
                    }
                }
            } catch (error) {
                progressContainer.classList.remove('visible');
                storyContainer.classList.add('visible');
                storyContent.innerHTML = `<div class="error">Failed to generate story: ${error.message}</div>`;
            } finally {
                generateBtn.disabled = false;
                generateBtn.textContent = 'Generate Story';
            }
        }
        
        function displayStory(data) {
            const { story, header, topic } = data;
            
            storyContainer.classList.add('visible');
            
            let html = `<div class="story-header">${escapeHtml(header)}</div>`;
            html += '<div class="story-text">';
            
            // Split into chapters and format
            const chapters = story.split(/(?=\\n[IVX]+\\. )/);
            for (const chapter of chapters) {
                if (!chapter.trim()) continue;
                
                const lines = chapter.split('\\n');
                for (const line of lines) {
                    const trimmed = line.trim();
                    if (!trimmed) {
                        html += '<br>';
                    } else if (/^[IVX]+\\./.test(trimmed)) {
                        html += '<h2>' + escapeHtml(trimmed) + '</h2>';
                    } else {
                        html += '<p>' + escapeHtml(trimmed) + '</p>';
                    }
                }
            }
            
            html += '</div>';
            
            // Add download buttons
            html += `
                <div class="download-buttons">
                    <a href="/download/txt?topic=${encodeURIComponent(topic)}" class="download-btn">
                        📄 Download TXT
                    </a>
                    <a href="/download/epub?topic=${encodeURIComponent(topic)}" class="download-btn">
                        📚 Download EPUB
                    </a>
                </div>
            `;
            
            storyContent.innerHTML = html;
        }
        
        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
        
        // Focus the input on load
        topicInput.focus();
    </script>
</body>
</html>
"""


# Store the last generated story for downloads
last_story = {
    'header': '',
    'story': '',
    'topic': ''
}


def load_model():
    """Load the base model and LoRA adapter"""
    global tokenizer, model
    
    print("Loading tokenizer from base model...")
    tokenizer = AutoTokenizer.from_pretrained('HuggingFaceTB/SmolLM2-360M-Instruct')
    
    print("Loading base model...")
    base_model = AutoModelForCausalLM.from_pretrained(
        'HuggingFaceTB/SmolLM2-360M-Instruct',
        torch_dtype=torch.float32
    )
    base_model = base_model.to('cpu')
    
    print("Loading LoRA adapter from checkpoints/final...")
    model = PeftModel.from_pretrained(base_model, 'checkpoints/final')
    model = model.to('cpu')
    model.eval()
    
    print("Model loaded successfully!")


def get_chapter_title(chapter_num, total_chapters, position):
    """Get an appropriate chapter title based on position in story"""
    if chapter_num == 1:
        return random.choice(CHAPTER_TITLES['beginning'])
    elif chapter_num == total_chapters:
        return random.choice(CHAPTER_TITLES['end'])
    elif chapter_num <= total_chapters * 0.3:
        return random.choice(CHAPTER_TITLES['early'])
    elif chapter_num >= total_chapters * 0.7:
        return random.choice(CHAPTER_TITLES['late'])
    else:
        return random.choice(CHAPTER_TITLES['middle'])


def number_to_roman(num):
    """Convert number to Roman numeral"""
    val = [1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1]
    syms = ['M', 'CM', 'D', 'CD', 'C', 'XC', 'L', 'XL', 'X', 'IX', 'V', 'IV', 'I']
    roman_num = ''
    i = 0
    while num > 0:
        for _ in range(num // val[i]):
            roman_num += syms[i]
            num -= val[i]
        i += 1
    return roman_num


def trim_to_last_sentence(text):
    """Trim text to end at the last complete sentence."""
    # Find last sentence-ending punctuation
    last_period = text.rfind('.')
    last_question = text.rfind('?')
    last_exclaim = text.rfind('!')
    last_end = max(last_period, last_question, last_exclaim)
    if last_end > 0:
        return text[:last_end + 1]
    return text


def generate_chapter(topic, header, chapter_num, total_chapters):
    """Generate a single chapter"""
    is_last = (chapter_num == total_chapters)
    chapter_title = get_chapter_title(chapter_num, total_chapters, chapter_num / total_chapters)
    roman = number_to_roman(chapter_num)
    
    prompt = f"{header}\n{topic}\n\n{roman}. {chapter_title}\n\n"
    
    # Tokenize
    inputs = tokenizer(prompt, return_tensors='pt')
    
    # Shorter chapters = faster generation. 300-500 tokens is still 1+ pages
    max_tokens = random.randint(300, 500)
    
    # Generate
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_tokens,
            temperature=0.8,
            top_p=0.9,
            repetition_penalty=1.2,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id
        )
    
    # Decode
    generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
    
    # Extract just the generated part
    chapter_text = generated_text[len(prompt):].strip()
    
    # Always trim to last complete sentence
    chapter_text = trim_to_last_sentence(chapter_text)
    
    # If this is the last chapter, add a proper ending
    if is_last:
        endings = [
            "\n\nAnd that was that. The day continued as days do, without ceremony or fanfare.",
            "\n\nI sat down, exhaled slowly, and let the ordinariness of the moment wash over me like a warm, unremarkable tide.",
            "\n\nThe house was quiet when I returned. I took off my shoes by the door and stood there for a moment, just standing. Then I made coffee.",
            "\n\nThat night, lying in bed, I would think about none of this. Sleep would come easily, as it always does after a day of small, forgettable tasks.",
            "\n\nAnd so the errand was complete. Nothing had changed, really. But the hours had passed, and that is its own kind of accomplishment.",
            "\n\nI closed my eyes. Tomorrow there would be other tasks, equally mundane, equally necessary. But for now, there was just this: the quiet hum of an ordinary evening, winding down.",
        ]
        chapter_text += random.choice(endings)
    
    # Return with chapter header
    return f"{roman}. {chapter_title}\n\n{chapter_text}"


@app.route('/')
def index():
    """Serve the main page"""
    return render_template_string(HTML_TEMPLATE)


@app.route('/generate', methods=['POST'])
def generate():
    """Generate a boring story chapter by chapter with progress updates"""
    # Extract request data BEFORE entering the generator
    data = request.get_json()
    req_topic = data.get('topic', '').strip()
    req_length = data.get('length', 'medium')
    
    def generate_stream():
        try:
            topic = req_topic
            length = req_length
            
            if not topic:
                yield 'data: {"type": "error", "error": "Topic is required"}\n\n'
                return
            
            # Determine number of chapters based on length
            if length == 'short':
                num_chapters = 5
            elif length == 'long':
                num_chapters = 12
            else:  # medium
                num_chapters = 8
            
            # Random variation (±2 chapters for medium/long)
            if length != 'short':
                num_chapters += random.randint(-2, 2)
                num_chapters = max(5, min(15, num_chapters))
            
            # Generate header
            day = random.choice(DAYS)
            month = random.choice(MONTHS)
            date = random.randint(1, 28)
            header = f"DIARY ENTRY: {day}, {month} {date}"
            
            print(f"\nGenerating {num_chapters}-chapter story for: {topic}")
            
            # Generate chapters
            chapters = []
            for i in range(1, num_chapters + 1):
                # Send progress update
                yield f'data: {{"type": "progress", "current": {i}, "total": {num_chapters}}}\n\n'
                
                # Generate chapter
                chapter = generate_chapter(topic, header, i, num_chapters)
                chapters.append(chapter)
                
                print(f"  Chapter {i}/{num_chapters} complete ({len(chapter)} chars)")
            
            # Combine all chapters
            full_story = "\n\n".join(chapters)
            
            # Store for downloads
            last_story['header'] = header
            last_story['story'] = full_story
            last_story['topic'] = topic
            
            # Send completion
            import json
            yield f'data: {json.dumps({"type": "complete", "header": header, "story": full_story, "topic": topic})}\n\n'
            
        except Exception as e:
            import json
            print(f"Error generating story: {e}")
            yield f'data: {json.dumps({"type": "error", "error": str(e)})}\n\n'
    
    return Response(generate_stream(), mimetype='text/event-stream')


@app.route('/download/txt')
def download_txt():
    """Download story as plain text"""
    topic = request.args.get('topic', 'story')
    
    if not last_story['story']:
        return "No story available", 404
    
    # Create text file
    text = f"{last_story['header']}\n{last_story['topic']}\n\n"
    text += "="*60 + "\n\n"
    text += last_story['story']
    
    # Create filename
    safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).strip()
    safe_topic = safe_topic[:50]  # Limit length
    filename = f"boring-story-{safe_topic}.txt"
    
    # Send file
    return Response(
        text,
        mimetype="text/plain",
        headers={"Content-Disposition": f"attachment;filename={filename}"}
    )


@app.route('/download/epub')
def download_epub():
    """Download story as EPUB"""
    topic = request.args.get('topic', 'story')
    
    if not last_story['story']:
        return "No story available", 404
    
    # Create EPUB structure
    safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).strip()
    safe_topic = safe_topic[:50]
    
    # Build EPUB in memory
    epub_buffer = io.BytesIO()
    
    with zipfile.ZipFile(epub_buffer, 'w', zipfile.ZIP_DEFLATED) as epub:
        # mimetype (must be first, uncompressed)
        epub.writestr('mimetype', 'application/epub+zip', compress_type=zipfile.ZIP_STORED)
        
        # META-INF/container.xml
        container_xml = '''<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>'''
        epub.writestr('META-INF/container.xml', container_xml)
        
        # Split story into chapters
        chapter_parts = last_story['story'].split('\n\n')
        chapters = []
        current_chapter = []
        
        for part in chapter_parts:
            if part.strip().startswith(tuple(['I.', 'II.', 'III.', 'IV.', 'V.', 'VI.', 'VII.', 'VIII.', 
                                               'IX.', 'X.', 'XI.', 'XII.', 'XIII.', 'XIV.', 'XV.'])):
                if current_chapter:
                    chapters.append('\n\n'.join(current_chapter))
                current_chapter = [part]
            else:
                current_chapter.append(part)
        
        if current_chapter:
            chapters.append('\n\n'.join(current_chapter))
        
        # Create chapter HTML files
        for i, chapter in enumerate(chapters, 1):
            lines = chapter.split('\n')
            title = lines[0].strip() if lines else f"Chapter {i}"
            
            chapter_html = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
  <title>{title}</title>
  <style>
    body {{ font-family: Georgia, serif; line-height: 1.6; margin: 2em; }}
    h1 {{ color: #333; margin-bottom: 1em; }}
    p {{ margin-bottom: 1em; text-indent: 2em; }}
  </style>
</head>
<body>
  <h1>{title}</h1>
'''
            
            for line in lines[1:]:
                if line.strip():
                    chapter_html += f'  <p>{line.strip()}</p>\n'
            
            chapter_html += '</body>\n</html>'
            epub.writestr(f'OEBPS/chapter{i}.xhtml', chapter_html)
        
        # content.opf
        manifest_items = '\n'.join([
            f'    <item id="chapter{i}" href="chapter{i}.xhtml" media-type="application/xhtml+xml"/>'
            for i in range(1, len(chapters) + 1)
        ])
        
        spine_items = '\n'.join([
            f'    <itemref idref="chapter{i}"/>'
            for i in range(1, len(chapters) + 1)
        ])
        
        content_opf = f'''<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:title>{safe_topic}</dc:title>
    <dc:language>en</dc:language>
    <dc:identifier id="uid">boring-story-{datetime.now().strftime("%Y%m%d%H%M%S")}</dc:identifier>
    <dc:creator>Boring Stories Generator</dc:creator>
    <dc:date>{datetime.now().strftime("%Y-%m-%d")}</dc:date>
  </metadata>
  <manifest>
{manifest_items}
    <item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>
  </manifest>
  <spine toc="ncx">
{spine_items}
  </spine>
</package>'''
        epub.writestr('OEBPS/content.opf', content_opf)
        
        # toc.ncx
        nav_points = '\n'.join([
            f'''    <navPoint id="chapter{i}" playOrder="{i}">
      <navLabel><text>Chapter {i}</text></navLabel>
      <content src="chapter{i}.xhtml"/>
    </navPoint>'''
            for i in range(1, len(chapters) + 1)
        ])
        
        toc_ncx = f'''<?xml version="1.0" encoding="UTF-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
  <head>
    <meta name="dtb:uid" content="boring-story"/>
  </head>
  <docTitle>
    <text>{safe_topic}</text>
  </docTitle>
  <navMap>
{nav_points}
  </navMap>
</ncx>'''
        epub.writestr('OEBPS/toc.ncx', toc_ncx)
    
    epub_buffer.seek(0)
    
    return send_file(
        epub_buffer,
        mimetype='application/epub+zip',
        as_attachment=True,
        download_name=f'boring-story-{safe_topic}.epub'
    )


def open_browser():
    """Open the browser after a short delay"""
    webbrowser.open('http://localhost:5555')


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🌙 Boring Stories - Diary Generator")
    print("="*60 + "\n")
    
    # Load the model
    load_model()
    
    print("\n" + "="*60)
    print("✨ Server starting on http://localhost:5555")
    print("="*60 + "\n")
    
    # Open browser after 1.5 seconds
    Timer(1.5, open_browser).start()
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5555, debug=False)
