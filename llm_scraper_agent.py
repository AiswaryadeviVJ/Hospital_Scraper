"""
Production LLM-Powered Web Scraper
- Local Ollama LLM (free)
- ChromaDB vector store (free)
- Playwright browser automation
- No API costs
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
    print("⚠️ Ollama not installed: pip install ollama")

try:
    import chromadb
    from chromadb.config import Settings
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    print("⚠️ ChromaDB not installed: pip install chromadb")

# Web scraping
try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("⚠️ Playwright not installed: pip install playwright")


class LLMScraperAgent:
    """
    Production-ready web scraper using local LLM and vector database
    
    Features:
    - Local Ollama LLM (no API costs)
    - ChromaDB for storage and semantic search
    - Intelligent extraction with context understanding
    - Fallback to traditional scraping if LLM fails
    """
    
    def __init__(
        self,
        model_name: str = "llama3.2",
        output_dir: str = "./output",
        chroma_dir: str = "./chroma_db"
    ):
        """
        Initialize LLM-powered scraper
        
        Args:
            model_name: Ollama model name (llama3.2, llama3.1:8b, etc.)
            output_dir: Directory for JSON outputs
            chroma_dir: Directory for ChromaDB storage
        """
        self.model_name = model_name
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Initialize ChromaDB
        if CHROMADB_AVAILABLE:
            self.chroma_client = chromadb.PersistentClient(
                path=str(Path(chroma_dir))
            )
            # Create collection for doctors
            self.doctors_collection = self.chroma_client.get_or_create_collection(
                name="doctors",
                metadata={"description": "Hospital doctors database"}
            )
            print("✅ ChromaDB initialized")
        else:
            self.chroma_client = None
            print("⚠️ ChromaDB not available")
        
        # Test Ollama connection
        if OLLAMA_AVAILABLE:
            try:
                ollama.list()
                print(f"✅ Ollama connected (model: {model_name})")
            except Exception as e:
                print(f"⚠️ Ollama not running: {e}")
                print("   Start with: ollama serve")
        
        self.base_url = "https://www.kghospital.com"
        
        print("✅ LLM Scraper Agent initialized")
    
    def ask_llm(self, prompt: str, system_prompt: str = None) -> str:
        """
        Query local LLM via Ollama
        
        Args:
            prompt: The question/instruction
            system_prompt: Optional system context
            
        Returns:
            LLM response as string
        """
        if not OLLAMA_AVAILABLE:
            return None
        
        try:
            messages = []
            
            if system_prompt:
                messages.append({
                    "role": "system",
                    "content": system_prompt
                })
            
            messages.append({
                "role": "user",
                "content": prompt
            })
            
            response = ollama.chat(
                model=self.model_name,
                messages=messages
            )
            
            return response['message']['content']
            
        except Exception as e:
            print(f"⚠️ LLM error: {e}")
            return None
    
    def extract_doctors_with_llm(self, html_content: str, dept_name: str) -> List[Dict[str, Any]]:
        """
        Use LLM to intelligently extract doctor information
        
        Args:
            html_content: Raw HTML or text from page
            dept_name: Department name for context
            
        Returns:
            List of doctor dictionaries
        """
        print(f"🤖 Using LLM to extract doctors from {dept_name}...")
        
        # Truncate content if too long (LLMs have context limits)
        if len(html_content) > 10000:
            html_content = html_content[:10000] + "\n... [truncated]"
        
        system_prompt = """You are a medical data extraction expert.
Your task is to extract doctor information from hospital web pages.
Always return valid JSON only, with no additional text."""
        
        user_prompt = f"""Extract all doctor information from this hospital department page.

Department: {dept_name}

Page content:
{html_content}

Return ONLY a JSON array of doctors with this structure:
[
  {{
    "name": "DR. FULL NAME",
    "credentials": "MD, DM, etc.",
    "specialization": "Chief Cardiologist, etc.",
    "department": "{dept_name}"
  }}
]

Rules:
1. Only extract actual doctors (names starting with DR. or Dr.)
2. Include all credentials you find
3. If information is missing, use empty string ""
4. Return ONLY the JSON array, nothing else"""

        response = self.ask_llm(user_prompt, system_prompt)
        
        if not response:
            print("   ⚠️ No LLM response")
            return []
        
        # Parse JSON from response
        try:
            # Try to find JSON in response
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                doctors = json.loads(json_str)
                print(f"   ✅ LLM extracted {len(doctors)} doctors")
                return doctors
            else:
                print("   ⚠️ No JSON found in LLM response")
                return []
                
        except json.JSONDecodeError as e:
            print(f"   ⚠️ Failed to parse LLM response: {e}")
            print(f"   Response was: {response[:200]}...")
            return []
    
    def extract_doctors_traditional(self, page, dept_name: str) -> List[Dict[str, Any]]:
        """
        Fallback: Traditional extraction if LLM fails
        
        Args:
            page: Playwright page object
            dept_name: Department name
            
        Returns:
            List of doctor dictionaries
        """
        print("   📋 Using traditional extraction (fallback)...")
        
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
            
            print(f"   ✅ Traditional method found {len(doctors)} doctors")
            
        except Exception as e:
            print(f"   ⚠️ Traditional extraction error: {e}")
        
        return doctors
    
    def store_in_vector_db(self, doctors: List[Dict[str, Any]]):
        """
        Store doctors in ChromaDB for semantic search
        
        Args:
            doctors: List of doctor dictionaries
        """
        if not CHROMADB_AVAILABLE or not self.chroma_client:
            return
        
        print(f"💾 Storing {len(doctors)} doctors in vector DB...")
        
        try:
            for i, doctor in enumerate(doctors):
                # Create searchable text
                doc_text = f"""
                Name: {doctor['name']}
                Credentials: {doctor.get('credentials', '')}
                Specialization: {doctor.get('specialization', '')}
                Department: {doctor['department']}
                """
                
                # Store in ChromaDB
                self.doctors_collection.add(
                    documents=[doc_text],
                    metadatas=[doctor],
                    ids=[f"{doctor['department']}_{i}_{int(time.time())}"]
                )
            
            print(f"   ✅ Stored in vector DB")
            
        except Exception as e:
            print(f"   ⚠️ Vector DB error: {e}")
    
    def search_doctors(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Semantic search in vector database
        
        Args:
            query: Natural language query
            n_results: Number of results to return
            
        Returns:
            List of matching doctors
        """
        if not CHROMADB_AVAILABLE or not self.chroma_client:
            print("⚠️ Vector DB not available")
            return []
        
        try:
            results = self.doctors_collection.query(
                query_texts=[query],
                n_results=n_results
            )
            
            doctors = results['metadatas'][0] if results['metadatas'] else []
            
            print(f"🔍 Found {len(doctors)} matches for: '{query}'")
            return doctors
            
        except Exception as e:
            print(f"⚠️ Search error: {e}")
            return []
    
    def scrape_department_with_llm(self, dept_url: str, dept_name: str) -> Dict[str, Any]:
        """
        Scrape department using LLM for extraction
        
        Args:
            dept_url: Department page URL
            dept_name: Department name
            
        Returns:
            Dictionary with scraped data
        """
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
                
                # Scroll to load all content
                print("📜 Scrolling...")
                for _ in range(3):
                    page.evaluate("window.scrollBy(0, window.innerHeight)")
                    time.sleep(1)
                
                # Get page content
                page_text = page.inner_text('body')
                
                # Try LLM extraction first
                doctors = self.extract_doctors_with_llm(page_text, dept_name)
                
                # Fallback to traditional if LLM fails
                if not doctors or len(doctors) == 0:
                    print("   🔄 Falling back to traditional extraction...")
                    doctors = self.extract_doctors_traditional(page, dept_name)
                
                browser.close()
                
                # Store in vector DB
                if doctors:
                    self.store_in_vector_db(doctors)
                
                # Create result
                result = {
                    "metadata": {
                        "scraped_at": datetime.now().isoformat(),
                        "department": dept_name,
                        "department_url": dept_url,
                        "total_doctors": len(doctors),
                        "extraction_method": "LLM" if doctors else "traditional"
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
            import traceback
            traceback.print_exc()
            return None
    
    def save_to_json(self, data: Dict[str, Any], dept_name: str) -> str:
        """Save results to JSON file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        clean_name = re.sub(r'[^a-z0-9]+', '_', dept_name.lower())
        filename = f"{clean_name}_doctors_{timestamp}.json"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Saved: {filepath}")
        return str(filepath)
    
    def display_results(self, data: Dict[str, Any]):
        """Display results in formatted way"""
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
    
    def demo_semantic_search(self):
        """Demo the semantic search capabilities"""
        print(f"\n{'='*70}")
        print("🔍 SEMANTIC SEARCH DEMO")
        print(f"{'='*70}\n")
        
        queries = [
            "Find cardiologists",
            "Show me heart specialists",
            "Doctors with MD DM credentials",
            "Chief doctors",
        ]
        
        for query in queries:
            print(f"\nQuery: '{query}'")
            print("-" * 40)
            results = self.search_doctors(query, n_results=3)
            
            for i, doc in enumerate(results, 1):
                print(f"{i}. {doc.get('name', 'Unknown')}")
                print(f"   Department: {doc.get('department', 'Unknown')}")
            print()


# =============================================================================
# MAIN EXECUTION
# =============================================================================

def main():
    """Main execution function"""
    
    print("\n" + "🤖"*35)
    print("LOCAL LLM WEB SCRAPER")
    print("Powered by Ollama + ChromaDB (100% Free)")
    print("🤖"*35 + "\n")
    
    # Check prerequisites
    if not OLLAMA_AVAILABLE:
        print("❌ Ollama not installed")
        print("   Install: pip install ollama")
        return
    
    if not PLAYWRIGHT_AVAILABLE:
        print("❌ Playwright not installed")
        print("   Install: pip install playwright")
        return
    
    # Initialize agent
    try:
        agent = LLMScraperAgent(
            model_name="llama3.2",  # Change to llama3.2:1b for faster
            output_dir="./output",
            chroma_dir="./chroma_db"
        )
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        return
    
    # Example: Scrape one department
    print("\n" + "="*70)
    print("SCRAPING EXAMPLE")
    print("="*70)
    
    # Dermatology (simpler page for testing)
    result = agent.scrape_department_with_llm(
        dept_url="https://www.kghospital.com/dermatology.html",
        dept_name="Dermatology"
    )
    
    if result:
        agent.display_results(result)
        agent.save_to_json(result, "Dermatology")
        
        # Demo semantic search
        agent.demo_semantic_search()
    
    print("\n" + "🎉"*35)
    print("Done!")
    print("🎉"*35 + "\n")

def interactive_mode():
    """Interactive scraping"""
    agent = LLMScraperAgent()
    
    while True:
        print("\nOptions:")
        print("1. Scrape a department")
        print("2. Search doctors")
        print("3. Exit")
        
        choice = input("\nChoice: ").strip()
        
        if choice == "1":
            url = input("Department URL: ").strip()
            name = input("Department name: ").strip()
            
            result = agent.scrape_department_with_llm(url, name)
            if result:
                agent.display_results(result)
                agent.save_to_json(result, name)
        
        elif choice == "2":
            query = input("Search query: ").strip()
            results = agent.search_doctors(query)
            
            for i, doc in enumerate(results, 1):
                print(f"\n{i}. {doc['name']}")
                print(f"   Dept: {doc['department']}")
        
        elif choice == "3":
            break

if __name__ == "__main__":
    interactive_mode()
