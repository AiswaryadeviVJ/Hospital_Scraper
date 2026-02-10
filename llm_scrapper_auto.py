"""
Fully Automated LLM-Powered Web Scraper
- Auto-discovers department URLs from main page
- User selects by number only
- Local LLM with Ollama
- ChromaDB vector storage
"""

import json
import time
import re
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

# LLM & Vector DB
try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False
    print("⚠️ Install: pip install ollama")

try:
    import chromadb
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    print("⚠️ Install: pip install chromadb")

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("⚠️ Install: pip install playwright")


class AutomatedLLMScraper:
    """
    Fully automated scraper with department auto-discovery
    """
    
    def __init__(
        self,
        model_name: str = "llama3.2",
        base_url: str = "https://www.kghospital.com",
        output_dir: str = "./output",
        chroma_dir: str = "./chroma_db"
    ):
        """Initialize automated scraper"""
        self.model_name = model_name
        self.base_url = base_url
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Discovered departments cache
        self.departments = []
        
        # Check LLM availability
        self.llm_ready = False
        if OLLAMA_AVAILABLE:
            self.llm_ready = self._check_llm()
        
        # Initialize ChromaDB
        if CHROMADB_AVAILABLE:
            try:
                self.chroma_client = chromadb.PersistentClient(
                    path=str(Path(chroma_dir))
                )
                self.doctors_collection = self.chroma_client.get_or_create_collection(
                    name="doctors",
                    metadata={"description": "Hospital doctors database"}
                )
                print("✅ ChromaDB initialized")
            except Exception as e:
                self.chroma_client = None
                print(f"⚠️ ChromaDB error: {e}")
        else:
            self.chroma_client = None
        
        print("✅ Automated LLM Scraper initialized")
    
    def _check_llm(self) -> bool:
        """Check if LLM model is available"""
        try:
            models = ollama.list()
            for model in models.get('models', []):
                if self.model_name in model['name']:
                    print(f"✅ LLM model '{self.model_name}' ready")
                    return True
            
            print(f"⚠️ Model '{self.model_name}' not found")
            print(f"💡 Install with: ollama pull {self.model_name}")
            return False
            
        except Exception as e:
            print(f"⚠️ Ollama error: {e}")
            print("💡 Make sure Ollama is running")
            return False
    
    def discover_departments(self) -> List[Dict[str, str]]:
        """
        Automatically discover all department URLs from main page
        
        Returns:
            List of department dictionaries with name and URL
        """
        print("\n" + "="*70)
        print("🔍 AUTO-DISCOVERING DEPARTMENTS")
        print("="*70)
        
        if not PLAYWRIGHT_AVAILABLE:
            print("❌ Playwright not available")
            return []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                # Visit departments page
                dept_page_url = f"{self.base_url}/departments"
                print(f"\n🌐 Scanning: {dept_page_url}")
                
                page.goto(dept_page_url, timeout=60000)
                time.sleep(2)
                
                # Get all links
                all_links = page.query_selector_all('a')
                print(f"📊 Found {len(all_links)} total links")
                
                # Filter for department links
                departments = []
                seen_urls = set()
                
                print("\n🎯 Filtering for medical departments...")
                
                for link in all_links:
                    try:
                        href = link.get_attribute('href')
                        text = link.inner_text().strip()
                        
                        if not href or not text:
                            continue
                        
                        # Make absolute URL
                        if href.startswith('/'):
                            full_url = f"{self.base_url}{href}"
                        elif href.startswith('http'):
                            if 'kghospital.com' not in href:
                                continue
                            full_url = href
                        else:
                            full_url = f"{self.base_url}/{href}"
                        
                        # Skip duplicates
                        if full_url in seen_urls:
                            continue
                        
                        # Filter for departments
                        if self._is_department(full_url, text, href):
                            departments.append({
                                'name': text,
                                'url': full_url
                            })
                            seen_urls.add(full_url)
                    
                    except:
                        continue
                
                browser.close()
                
                print(f"\n✅ Discovered {len(departments)} departments")
                
                # Save for reuse
                self.departments = departments
                self._save_departments_cache(departments)
                
                return departments
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return []
    
    def _is_department(self, url: str, text: str, path: str) -> bool:
        """Check if link is a medical department"""
        url_lower = url.lower()
        text_lower = text.lower()
        path_lower = path.lower()
        
        # Exclude patterns
        exclude = [
            '/index', '/#', '/home', '/about', '/contact',
            '/blog', '/news', '/login', '/career', '/job',
            '/appointment', '/emergency', '/patient',
            '/visitor', '/download', '/gallery',
            'departments/departments', 'facebook', 'twitter'
        ]
        
        for pattern in exclude:
            if pattern in url_lower or pattern in path_lower:
                return False
        
        # Must have reasonable length
        if len(text) < 3 or len(text) > 80:
            return False
        
        # Medical keywords
        medical_keywords = [
            'cardio', 'neuro', 'ortho', 'pediatric', 'derma', 'dental',
            'gastro', 'nephro', 'pulmo', 'onco', 'radio', 'anesthe',
            'psychia', 'ophthal', 'ent', 'urology', 'gynec', 'obstet',
            'heart', 'brain', 'kidney', 'liver', 'bone', 'skin',
            'surgery', 'medicine', 'care', 'center', 'clinic',
            'diabetes', 'cancer', 'eye', 'ear', 'nose', 'throat'
        ]
        
        # Check if contains medical keywords
        for keyword in medical_keywords:
            if keyword in url_lower or keyword in text_lower:
                return True
        
        return False
    
    def _save_departments_cache(self, departments: List[Dict[str, str]]):
        """Save discovered departments for future use"""
        cache_file = self.output_dir / "departments_cache.json"
        
        data = {
            "cached_at": datetime.now().isoformat(),
            "total": len(departments),
            "departments": departments
        }
        
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Cached to: {cache_file}")
    
    def ask_llm(self, prompt: str, system_prompt: str = None) -> str:
        """Query local LLM"""
        if not self.llm_ready:
            return None
        
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = ollama.chat(model=self.model_name, messages=messages)
            return response['message']['content']
            
        except Exception as e:
            print(f"⚠️ LLM error: {e}")
            return None
    
    def extract_doctors_with_llm(self, page_text: str, dept_name: str) -> List[Dict[str, Any]]:
        """Extract doctors using LLM"""
        if not self.llm_ready:
            return []
        
        print(f"   🤖 Using LLM to extract doctors...")
        
        # Truncate if too long
        if len(page_text) > 8000:
            page_text = page_text[:8000] + "\n[truncated]"
        
        system_prompt = """You are a medical data extraction expert.
Extract doctor information from hospital pages.
Return ONLY valid JSON, no other text."""
        
        user_prompt = f"""Extract all doctors from this hospital department page.

Department: {dept_name}

Content:
{page_text}

Return ONLY a JSON array:
[
  {{
    "name": "DR. FULL NAME",
    "credentials": "MD, DM, etc.",
    "specialization": "role/specialty",
    "department": "{dept_name}"
  }}
]

Rules:
- Only extract names starting with DR. or Dr.
- Use "" for missing information
- Return ONLY the JSON array"""

        response = self.ask_llm(user_prompt, system_prompt)
        
        if not response:
            return []
        
        # Parse JSON
        try:
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                doctors = json.loads(json_match.group(0))
                print(f"   ✅ LLM found {len(doctors)} doctors")
                return doctors
        except:
            pass
        
        return []
    
    def extract_doctors_traditional(self, page, dept_name: str) -> List[Dict[str, Any]]:
        """Fallback traditional extraction"""
        print(f"   📋 Traditional extraction...")
        
        doctors = []
        
        try:
            body_text = page.inner_text('body')
            lines = body_text.split('\n')
            
            for line in lines:
                line = line.strip()
                if 5 < len(line) < 100 and ('DR.' in line.upper() or 'DR ' in line.upper()):
                    doctor = {
                        'name': line,
                        'credentials': '',
                        'specialization': '',
                        'department': dept_name
                    }
                    if not any(d['name'] == doctor['name'] for d in doctors):
                        doctors.append(doctor)
            
            print(f"   ✅ Found {len(doctors)} doctors")
            
        except Exception as e:
            print(f"   ⚠️ Error: {e}")
        
        return doctors
    
    def scrape_department(self, dept_url: str, dept_name: str) -> Dict[str, Any]:
        """Scrape a single department"""
        print(f"\n{'='*70}")
        print(f"🏥 Scraping: {dept_name}")
        print(f"🌐 URL: {dept_url}")
        print(f"{'='*70}")
        
        if not PLAYWRIGHT_AVAILABLE:
            print("❌ Playwright not available")
            return None
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.set_default_timeout(60000)
                
                # Navigate
                print("📄 Loading page...")
                page.goto(dept_url, timeout=60000)
                time.sleep(3)
                
                # Scroll to load content
                print("📜 Scrolling...")
                for _ in range(3):
                    page.evaluate("window.scrollBy(0, window.innerHeight)")
                    time.sleep(1)
                
                # Get content
                page_text = page.inner_text('body')
                
                # Try LLM first
                doctors = []
                if self.llm_ready:
                    doctors = self.extract_doctors_with_llm(page_text, dept_name)
                
                # Fallback to traditional
                if not doctors:
                    doctors = self.extract_doctors_traditional(page, dept_name)
                
                browser.close()
                
                # Store in vector DB
                if doctors and self.chroma_client:
                    self._store_in_vector_db(doctors)
                
                # Create result
                result = {
                    "metadata": {
                        "scraped_at": datetime.now().isoformat(),
                        "department": dept_name,
                        "url": dept_url,
                        "total_doctors": len(doctors),
                        "method": "LLM" if self.llm_ready else "traditional"
                    },
                    "department": {
                        "name": dept_name,
                        "url": dept_url,
                        "doctors": doctors
                    }
                }
                
                print(f"✅ Scraped {len(doctors)} doctors")
                return result
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
    
    def _store_in_vector_db(self, doctors: List[Dict[str, Any]]):
        """Store doctors in ChromaDB"""
        if not self.chroma_client:
            return
        
        try:
            for i, doctor in enumerate(doctors):
                doc_text = f"""
                Name: {doctor['name']}
                Credentials: {doctor.get('credentials', '')}
                Specialization: {doctor.get('specialization', '')}
                Department: {doctor['department']}
                """
                
                self.doctors_collection.add(
                    documents=[doc_text],
                    metadatas=[doctor],
                    ids=[f"{doctor['department']}_{i}_{int(time.time())}"]
                )
        except Exception as e:
            print(f"   ⚠️ Vector DB error: {e}")
    
    def save_results(self, data: Dict[str, Any], dept_name: str) -> str:
        """Save results to JSON"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        clean_name = re.sub(r'[^a-z0-9]+', '_', dept_name.lower())
        filename = f"{clean_name}_{timestamp}.json"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved: {filepath}")
        return str(filepath)
    
    def display_results(self, data: Dict[str, Any]):
        """Display results"""
        print(f"\n{'='*70}")
        print("📊 RESULTS")
        print(f"{'='*70}")
        
        dept = data['department']
        doctors = dept['doctors']
        
        print(f"\n🏥 {dept['name']}")
        print(f"👨‍⚕️ {len(doctors)} doctors\n")
        
        for i, doc in enumerate(doctors, 1):
            print(f"{i}. {doc['name']}")
            if doc.get('credentials'):
                print(f"   📜 {doc['credentials']}")
            if doc.get('specialization'):
                print(f"   🔬 {doc['specialization']}")
            print()
    
    def search_doctors(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search doctors in vector database"""
        if not self.chroma_client:
            print("⚠️ Vector DB not available")
            return []
        
        try:
            results = self.doctors_collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            return results['metadatas'][0] if results['metadatas'] else []
            
        except Exception as e:
            print(f"⚠️ Search error: {e}")
            return []
    
    def interactive_mode(self):
        """Main interactive mode"""
        print("\n" + "🤖"*35)
        print("AUTOMATED LLM WEB SCRAPER")
        print("Auto-Discovery + Local LLM + Vector DB")
        print("🤖"*35)
        
        while True:
            print("\n" + "="*70)
            print("MAIN MENU")
            print("="*70)
            print("\n1. Auto-discover and scrape departments")
            print("2. Search scraped doctors")
            print("3. View cached departments")
            print("4. Exit")
            
            choice = input("\n👉 Choice: ").strip()
            
            if choice == "1":
                self._scrape_workflow()
            
            elif choice == "2":
                self._search_workflow()
            
            elif choice == "3":
                self._view_cache()
            
            elif choice == "4":
                print("\n👋 Goodbye!")
                break
            
            else:
                print("❌ Invalid choice")
    
    def _scrape_workflow(self):
        """Department scraping workflow"""
        # Discover departments
        departments = self.discover_departments()
        
        if not departments:
            print("\n❌ No departments found")
            return
        
        # Display departments
        print("\n" + "="*70)
        print("SELECT DEPARTMENT TO SCRAPE")
        print("="*70 + "\n")
        
        for i, dept in enumerate(departments, 1):
            print(f"{i:2d}. {dept['name']}")
        
        print("\n" + "="*70)
        
        # Get user selection
        try:
            choice = input("\n👉 Enter number (or 'all' for all departments): ").strip()
            
            if choice.lower() == 'all':
                # Scrape all departments
                print(f"\n🔄 Scraping all {len(departments)} departments...")
                
                for i, dept in enumerate(departments, 1):
                    print(f"\n[{i}/{len(departments)}]")
                    
                    result = self.scrape_department(dept['url'], dept['name'])
                    
                    if result:
                        self.display_results(result)
                        self.save_results(result, dept['name'])
                    
                    time.sleep(2)  # Polite delay
                
                print(f"\n✅ Completed scraping all departments!")
            
            else:
                # Scrape single department
                dept_num = int(choice)
                
                if 1 <= dept_num <= len(departments):
                    selected = departments[dept_num - 1]
                    
                    result = self.scrape_department(selected['url'], selected['name'])
                    
                    if result:
                        self.display_results(result)
                        self.save_results(result, selected['name'])
                else:
                    print("❌ Invalid number")
        
        except ValueError:
            print("❌ Please enter a valid number")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def _search_workflow(self):
        """Doctor search workflow"""
        print("\n" + "="*70)
        print("SEARCH DOCTORS")
        print("="*70)
        
        query = input("\n🔍 Search query: ").strip()
        
        if not query:
            return
        
        results = self.search_doctors(query, n_results=10)
        
        if results:
            print(f"\n📊 Found {len(results)} results:\n")
            
            for i, doc in enumerate(results, 1):
                print(f"{i}. {doc.get('name', 'Unknown')}")
                print(f"   Department: {doc.get('department', 'Unknown')}")
                if doc.get('credentials'):
                    print(f"   Credentials: {doc['credentials']}")
                print()
        else:
            print("\n⚠️ No results found")
    
    def _view_cache(self):
        """View cached departments"""
        cache_file = self.output_dir / "departments_cache.json"
        
        if not cache_file.exists():
            print("\n⚠️ No cached departments found")
            print("💡 Run option 1 to discover departments")
            return
        
        with open(cache_file, 'r', encoding='utf-8') as f:
            cache = json.load(f)
        
        print(f"\n{'='*70}")
        print("CACHED DEPARTMENTS")
        print(f"{'='*70}")
        print(f"\nCached at: {cache['cached_at']}")
        print(f"Total: {cache['total']} departments\n")
        
        for i, dept in enumerate(cache['departments'], 1):
            print(f"{i:2d}. {dept['name']}")
            print(f"    {dept['url']}")
        
        print(f"\n{'='*70}")


def main():
    """Main entry point"""
    scraper = AutomatedLLMScraper(
        model_name="llama3.2",  # Change to "llama3.2" if you have it
        base_url="https://www.kghospital.com",
        output_dir="./output",
        chroma_dir="./chroma_db"
    )
    
    scraper.interactive_mode()


if __name__ == "__main__":
    main()