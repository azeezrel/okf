import os
import uuid
import json
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from dotenv import load_dotenv
from knowledge_base import KnowledgeBase
from llm_service import LLMService

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key-change-this')
CORS(app)

# Initialize services
kb = KnowledgeBase('notes')
llm = LLMService()
conversations = {}

# ============================================
# PUBLIC ROUTES
# ============================================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin')
def admin():
    return render_template('admin.html')

@app.route('/api/notes', methods=['GET'])
def get_notes():
    tags = request.args.get('tags', '').split(',') if request.args.get('tags') else None
    notes = kb.get_notes(tags=tags)
    return jsonify({
        'notes': notes,
        'total': len(notes)
    })

@app.route('/api/notes/<note_id>', methods=['GET'])
def get_note(note_id):
    note = kb.get_note(note_id)
    if note:
        return jsonify(note)
    return jsonify({'error': 'Note not found'}), 404

@app.route('/api/notes', methods=['POST'])
def create_note():
    data = request.json
    try:
        note = kb.create_note(
            title=data['title'],
            body=data['body'],
            tags=data.get('tags', []),
            note_type=data.get('type', 'note')
        )
        return jsonify(note), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/notes/<note_id>', methods=['PUT'])
def update_note(note_id):
    data = request.json
    try:
        note = kb.update_note(
            note_id,
            title=data.get('title'),
            body=data.get('body'),
            tags=data.get('tags'),
            note_type=data.get('type')
        )
        if note:
            return jsonify(note)
        return jsonify({'error': 'Note not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/notes/<note_id>', methods=['DELETE'])
def delete_note(note_id):
    if kb.delete_note(note_id):
        return jsonify({'success': True})
    return jsonify({'error': 'Note not found'}), 404

@app.route('/api/ask', methods=['POST'])
def ask_question():
    data = request.json
    question = data.get('question', '').strip()
    conversation_id = data.get('conversation_id', str(uuid.uuid4()))
    model = data.get('model', os.getenv('DEFAULT_MODEL', 'mock'))
    temperature = data.get('temperature', 0.0)
    
    if not question:
        return jsonify({'error': 'Question cannot be empty'}), 400
    
    history = conversations.get(conversation_id, [])
    matched_notes = kb.search(question, top_k=3)
    
    if not matched_notes:
        answer = "I don't know. No matching notes found."
        used_notes = []
    else:
        result = llm.ask(
            question=question,
            notes=matched_notes,
            model=model,
            temperature=temperature,
            history=history
        )
        answer = result['answer']
        used_notes = result['used_notes']
    
    conversations[conversation_id] = history + [
        {'role': 'user', 'content': question},
        {'role': 'assistant', 'content': answer}
    ]
    
    return jsonify({
        'answer': answer,
        'matched': used_notes,
        'conversation_id': conversation_id,
        'model_used': model,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/suggestions', methods=['GET'])
def get_suggestions():
    notes = kb.get_notes()
    suggestions = []
    
    for note in notes[:5]:
        title = note['title'].lower()
        
        if 'onboarding' in title or 'onboard' in title:
            suggestions.append({
                'label': 'Onboarding Process',
                'question': 'What is the onboarding process for new customers?'
            })
        elif 'pricing' in title or 'price' in title:
            suggestions.append({
                'label': 'Pricing Plans',
                'question': 'What are the pricing plans and discounts available?'
            })
        elif 'escalate' in title or 'support' in title:
            suggestions.append({
                'label': 'Escalation process',
                'question': 'When should I escalate an issue to support?'
            })
        elif 'roadmap' in title or 'road' in title:
            suggestions.append({
                'label': 'Product Roadmap',
                'question': 'What is coming in the product roadmap?'
            })
        elif 'legal' in title or 'compliance' in title:
            suggestions.append({
                'label': 'Legal & Compliance',
                'question': 'What are the legal and compliance requirements?'
            })
        elif 'sales' in title or 'playbook' in title:
            suggestions.append({
                'label': 'Sales Playbook',
                'question': 'What is the sales playbook strategy?'
            })
        else:
            suggestions.append({
                'label': title.capitalize(),
                'question': f'Tell me about {title}'
            })
    
    if not suggestions:
        suggestions = [
            {'label': 'Getting Started', 'question': 'How do I get started?'},
            {'label': 'Features', 'question': 'What features are available?'},
            {'label': 'Support', 'question': 'How do I get support?'}
        ]
    
    return jsonify(suggestions[:5])

@app.route('/api/export', methods=['POST'])
def export_conversation():
    data = request.json
    conversation_id = data.get('conversation_id')
    format_type = data.get('format', 'markdown')
    
    if conversation_id not in conversations:
        return jsonify({'error': 'Conversation not found'}), 404
    
    history = conversations[conversation_id]
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"conversation_{timestamp}"
    
    if format_type == 'markdown':
        content = generate_markdown_export(history)
        ext = '.md'
    else:
        content = json.dumps({
            'metadata': {
                'exported_at': datetime.now().isoformat(),
                'total_messages': len(history)
            },
            'conversation': history
        }, indent=2)
        ext = '.json'
    
    filepath = Path('exports') / f"{filename}{ext}"
    filepath.write_text(content, encoding='utf-8')
    
    return jsonify({
        'success': True,
        'filename': f"{filename}{ext}",
        'download_url': f"/api/download/{filename}{ext}"
    })

@app.route('/api/download/<path:filename>')  # <-- FIX: Added 'path:' to handle filenames with extensions
def download_file(filename):  # <-- FIX: Added 'filename' parameter
    """Download exported file"""
    file_path = Path('exports') / filename
    
    # Security check: ensure the file exists and is inside the exports folder
    if not file_path.exists():
        return jsonify({'error': 'File not found'}), 404
    
    # Prevent directory traversal attacks
    if '..' in str(file_path):
        return jsonify({'error': 'Invalid file path'}), 400
    
    return send_file(
        file_path,
        as_attachment=True,
        download_name=filename  # For Flask 2.0+
    )

@app.route('/api/conversations', methods=['GET'])
def get_conversations():
    return jsonify({
        'conversations': [
            {
                'id': cid,
                'message_count': len(history)
            }
            for cid, history in conversations.items()
        ]
    })

def generate_markdown_export(history):
    lines = []
    lines.append("# OKF Knowledge Agent Conversation\n")
    lines.append(f"*Exported on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")
    
    for entry in history:
        role = entry['role']
        content = entry['content']
        if role == 'user':
            lines.append(f"## 👤 You\n{content}\n")
        else:
            lines.append(f"## 🤖 Assistant\n{content}\n")
            lines.append("---\n")
    
    return '\n'.join(lines)

if __name__ == '__main__':
    # Create necessary directories
    Path('notes').mkdir(exist_ok=True)
    Path('exports').mkdir(exist_ok=True)
    Path('static').mkdir(exist_ok=True)
    
    app.run(
        debug=os.getenv('DEBUG', 'True').lower() == 'true',
        host=os.getenv('HOST', '0.0.0.0'),
        port=int(os.getenv('PORT', 5000))
    )