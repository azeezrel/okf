import os
import re
from typing import List, Dict, Any, Optional

class LLMService:
    def __init__(self):
        self.local_model = os.getenv('LOCAL_MODEL', 'tinyllama')
        self.local_available = False
        
        try:
            import ollama
            self.ollama = ollama
            self.local_available = True
            print(f"✅ Ollama found - Local LLM available (model: {self.local_model})")
        except ImportError:
            print("⚠️ Ollama not installed")
        except Exception as e:
            print(f"⚠️ Ollama error: {e}")
    
    def ask(self, question: str, notes: List[Dict], model: str = 'mock', 
            temperature: float = 0.0, history: Optional[List] = None) -> Dict[str, Any]:
        
        print(f"\n{'='*60}")
        print(f"📝 MODEL REQUESTED: {model}")
        print(f"📝 QUESTION: {question[:60]}...")
        print(f"{'='*60}")
        
        best_note = self._get_best_note(question, notes)
        
        if model == 'local' and self.local_available:
            print("🖥️ USING LOCAL LLM")
            answer = self._ask_local(question, best_note)
        else:
            print("📝 USING MOCK")
            answer = self._mock_response(question, best_note)
        
        # Clean the answer of any ANSI escape codes
        answer = self._clean_ansi(answer)
        
        print(f"✅ ANSWER LENGTH: {len(answer)} chars")
        print(f"{'='*60}\n")
        
        used_notes = [
            {
                'id': n['id'],
                'title': n['title'],
                'tags': n['tags'],
                'path': n['path']
            }
            for n in notes
        ]
        
        return {
            'answer': answer,
            'used_notes': used_notes,
            'prompt': '',
            'model_used': model,
            'is_mock': model != 'local'
        }
    
    def _clean_ansi(self, text: str) -> str:
        """Remove ANSI escape codes from text"""
        # Remove all ANSI escape sequences
        ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        text = ansi_escape.sub('', text)
        
        # Remove common cursor movement sequences
        text = re.sub(r'\x1b\[[0-9;]*[A-Za-z]', '', text)
        
        # Remove any remaining escape characters
        text = re.sub(r'\x1b', '', text)
        
        # Clean up extra whitespace and formatting
        text = re.sub(r'\n{3,}', '\n\n', text)
        text = re.sub(r' +', ' ', text)
        text = text.strip()
        
        return text
    
    def _get_best_note(self, question: str, notes: List[Dict]) -> Optional[Dict]:
        if not notes:
            return None
        
        question_lower = question.lower()
        scored_notes = []
        
        for note in notes:
            score = 0
            search_text = f"{note['title']} {note['body']} {' '.join(note['tags'])}".lower()
            
            keywords = question_lower.split()
            for keyword in keywords:
                if len(keyword) > 2:
                    if keyword in search_text:
                        score += 2
                    if keyword in note['title'].lower():
                        score += 3
                    if keyword in ' '.join(note['tags']).lower():
                        score += 2
            
            scored_notes.append((score, note))
        
        scored_notes.sort(key=lambda x: x[0], reverse=True)
        
        if scored_notes and scored_notes[0][0] > 0:
            return scored_notes[0][1]
        return notes[0] if notes else None
    
    def _ask_local(self, question: str, note: Dict) -> str:
        if not note:
            return "I don't have information about that topic."
        
        try:
            import ollama
            
            note_content = note['body']
            
            prompt = f"""Answer the question in a clear, direct way using ONLY the information below.

INFORMATION:
{note_content}

QUESTION: {question}

INSTRUCTIONS:
- Give a direct answer
- Use complete sentences
- Be clear and concise
- Keep it to 3-5 sentences
- Do NOT use bullet points or markdown

ANSWER:"""
            
            print("📤 Sending to Ollama...")
            
            response = ollama.chat(
                model=self.local_model,
                messages=[{'role': 'user', 'content': prompt}],
                options={
                    'temperature': 0.5,
                    'num_predict': 250
                }
            )
            
            answer = response['message']['content'].strip()
            print(f"✅ Ollama responded")
            
            if len(answer) < 10 or 'scholarship' in answer.lower():
                print("⚠️ Response invalid, using note summary")
                return self._format_note_summary(note)
            
            return answer
            
        except Exception as e:
            print(f"❌ Local LLM error: {e}")
            return self._format_note_summary(note)
    
    def _format_note_summary(self, note: Dict) -> str:
        lines = note['body'].split('\n')
        clean_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                clean = re.sub(r'^-\s*', '', line)
                if clean and len(clean) > 5:
                    clean_lines.append(clean)
        
        if clean_lines:
            return "Onboarding process:\n\n" + '\n'.join(clean_lines[:6])
        return note['body']
    
    def _mock_response(self, question: str, note: Dict) -> str:
        if not note:
            return "I don't have information about that topic."
        return note['body']