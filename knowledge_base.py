import os
import re
import yaml
import uuid
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

class KnowledgeBase:
    def __init__(self, notes_folder: str = "notes"):
        self.notes_folder = Path(notes_folder)
        self.notes_folder.mkdir(exist_ok=True)
        self._cache = {}
        self._load_cache()
    
    def _load_cache(self):
        self._cache = {}
        for md_file in self.notes_folder.glob("*.md"):
            try:
                note = self._parse_note(md_file)
                self._cache[note['id']] = note
            except Exception as e:
                print(f"Error loading {md_file}: {e}")
    
    def _parse_note(self, filepath: Path) -> Dict[str, Any]:
        content = filepath.read_text(encoding='utf-8')
        match = re.match(r"^---\n(.*?)\n---\n(.*)$", content, re.S)
        if not match:
            raise ValueError(f"Invalid OKF format in {filepath}")
        
        frontmatter = yaml.safe_load(match.group(1))
        body = match.group(2).strip()
        
        return {
            'id': frontmatter.get('id', filepath.stem),
            'title': frontmatter.get('title', 'Untitled'),
            'type': frontmatter.get('type', 'note'),
            'tags': frontmatter.get('tags', []),
            'body': body,
            'path': str(filepath),
            'created': datetime.fromtimestamp(filepath.stat().st_ctime).isoformat(),
            'modified': datetime.fromtimestamp(filepath.stat().st_mtime).isoformat()
        }
    
    def get_notes(self, tags: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        notes = list(self._cache.values())
        if tags:
            notes = [n for n in notes if any(tag in n['tags'] for tag in tags)]
        return sorted(notes, key=lambda x: x['title'])
    
    def get_note(self, note_id: str) -> Optional[Dict[str, Any]]:
        return self._cache.get(note_id)
    
    def create_note(self, title: str, body: str, tags: List[str] = None, note_type: str = 'note') -> Dict[str, Any]:
        note_id = f"{note_type}-{uuid.uuid4().hex[:8]}"
        
        frontmatter = {
            'id': note_id,
            'title': title,
            'type': note_type,
            'tags': tags or []
        }
        
        content = f"---\n{yaml.dump(frontmatter, allow_unicode=True)}---\n\n{body}"
        filepath = self.notes_folder / f"{note_id}.md"
        filepath.write_text(content, encoding='utf-8')
        
        self._load_cache()
        return self._cache[note_id]
    
    def update_note(self, note_id: str, **kwargs) -> Optional[Dict[str, Any]]:
        if note_id not in self._cache:
            return None
        
        note = self._cache[note_id]
        
        if 'title' in kwargs:
            note['title'] = kwargs['title']
        if 'body' in kwargs:
            note['body'] = kwargs['body']
        if 'tags' in kwargs:
            note['tags'] = kwargs['tags']
        if 'type' in kwargs:
            note['type'] = kwargs['type']
        
        frontmatter = {
            'id': note['id'],
            'title': note['title'],
            'type': note['type'],
            'tags': note['tags']
        }
        
        content = f"---\n{yaml.dump(frontmatter, allow_unicode=True)}---\n\n{note['body']}"
        filepath = Path(note['path'])
        filepath.write_text(content, encoding='utf-8')
        
        self._load_cache()
        return self._cache[note_id]
    
    def delete_note(self, note_id: str) -> bool:
        if note_id not in self._cache:
            return False
        
        filepath = Path(self._cache[note_id]['path'])
        filepath.unlink()
        
        self._load_cache()
        return True
    
    def search(self, question: str, top_k: int = 3) -> List[Dict[str, Any]]:
        q_words = set(re.findall(r"\w+", question.lower()))
        
        scored = []
        for note in self._cache.values():
            text = f"{note['title']} {note['body']}".lower()
            words = set(re.findall(r"\w+", text))
            score = len(q_words & words)
            if score > 0:
                scored.append((score, note))
        
        scored.sort(key=lambda x: x[0], reverse=True)
        return [note for score, note in scored[:top_k]]