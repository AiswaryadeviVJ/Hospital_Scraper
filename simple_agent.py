"""
KG Hospital Department & Doctor Scraper - Fixed Version
Properly handles relative URLs
"""

import json
import time
import re
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    print("⚠️ Playwright not installed")


class KGHospitalScraperFixed:
    """Fixed version that properly handles relative URLs"""
    
    def __init__(self, output_dir: str = "./output"):
        self.base_url = "https://www.kghospital.com"
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.departments = []
        
        print("✅ KG Hospital Scraper initialized")
    
    def step1_discover_departments(self) -> List[Dict[str, Any]]:
        """Discover all department pages"""
        print("\n" + "="*70)
        print("STEP 1: DISCOVERING DEPARTMENTS")
        print("="*70)
        
        if not PLAYWRIGHT_AVAILABLE:
            print("❌ Playwright not available")
            return []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                dept_page_url = f"{self.base_url}/departments"
                print(f"\n🌐 Visiting: {dept_page_url}")
                page.goto(dept_page_url, wait_until='networkidle')
                time.sleep(2)
                
                # Get ALL links
                all_links = page.query_selector_all('a')
                print(f"📊 Found {len(all_links)} total links on page\n")
                
                print("🔍 Extracting all links...")
                print("-" * 70)
                
                seen_urls = set()
                all_kg_links = []
                
                for link in all_links:
                    try:
                        href = link.get_attribute('href')
                        text = link.inner_text().strip()
                        
                        if not href:
                            continue
                        
                        # Make absolute URL
                        if href.startswith('/'):
                            full_url = f"{self.base_url}{href}"
                        elif href.startswith('http'):
                            # Skip external sites
                            if 'kghospital.com' not in href:
                                continue
                            full_url = href
                        else:
                            # Relative URL like "cardiology"
                            full_url = f"{self.base_url}/{href}"
                        
                        # Skip duplicates
                        if full_url in seen_urls:
                            continue
                        
                        seen_urls.add(full_url)
                        
                        # Skip obvious non-links
                        skip = [
                            'javascript:', 'mailto:', 'tel:', '#',
                            'facebook.com', 'twitter.com', 'instagram.com', 
                            'youtube.com', 'linkedin.com',
                            '.pdf', '.jpg', '.png', '.jpeg', '.gif'
                        ]
                        
                        if any(s in full_url.lower() for s in skip):
                            continue
                        
                        all_kg_links.append({
                            'text': text if text else '[No text]',
                            'url': full_url,
                            'path': href
                        })
                    
                    except Exception as e:
                        continue
                
                # Print all links
                print(f"Found {len(all_kg_links)} valid links:\n")
                for i, link in enumerate(all_kg_links, 1):
                    text_display = link['text'][:45].ljust(45)
                    print(f"{i:3d}. {text_display} → {link['path']}")
                
                print("-" * 70)
                
                # Filter for departments
                print("\n🎯 Filtering for departments...")
                print("-" * 70)
                
                departments = []
                
                for link in all_kg_links:
                    if self._is_likely_department(link['url'], link['text'], link['path']):
                        departments.append(link)
                        print(f"   ✅ {len(departments):2d}. {link['text']}")
                        print(f"       {link['url']}")
                
                print("-" * 70)
                
                browser.close()
                
                print(f"\n✅ Found {len(departments)} departments")
                
                # Save
                self._save_departments_list(departments, all_kg_links)
                
                self.departments = departments
                return departments
                
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def _is_likely_department(self, url: str, text: str, path: str) -> bool:
        """Check if link is likely a department"""
        
        url_lower = url.lower()
        text_lower = text.lower()
        path_lower = path.lower()
        
        # Exclude these patterns
        exclude_patterns = [
            # Navigation
            '/index', '/#', '/home',
            
            # Info pages
            '/about', '/contact', '/blog', '/news', '/media', '/events',
            '/gallery', '/photo', '/video',
            
            # Admin/User
            '/login', '/register', '/admin', '/account',
            
            # Patient services (not departments)
            '/appointment', '/book', '/emergency', '/ambulance',
            '/patient-', '/visitor', '/insurance',
            
            # Careers
            '/career', '/job', '/vacancy', '/recruitment',
            
            # Other
            '/download', '/form', '/feedback', '/testimonial',
            '/faq', '/privacy', '/terms',
            
            # The departments page itself
            'departments/departments', '/departments/',
        ]
        
        for pattern in exclude_patterns:
            if pattern in url_lower or pattern in path_lower:
                return False
        
        # Text filters
        if len(text) < 3 or len(text) > 80:
            return False
        
        exclude_text = [
            'home', 'back', 'click here', 'read more', 'learn more',
            'menu', 'search', 'login', 'logout', 'sign', 'view all'
        ]
        
        if text_lower in exclude_text:
            return False
        
        # INCLUDE if path contains /departments/ followed by something
        if '/departments/' in path_lower and len(path_lower.split('/departments/')[-1]) > 1:
            return True
        
        # INCLUDE if URL/text contains medical keywords
        medical_keywords = [
            # Specialties
            'cardio', 'neuro', 'ortho', 'pediatric', 'derma', 'dental',
            'gastro', 'nephro', 'pulmo', 'onco', 'radio', 'anesthe',
            'psychia', 'ophthal', 'ent', 'urology', 'gynec', 'obstet',
            
            # Body parts
            'heart', 'brain', 'kidney', 'liver', 'bone', 'skin',
            'eye', 'ear', 'nose', 'throat', 'spine', 'joint',
            
            # Medical terms
            'surgery', 'surgeon', 'medicine', 'physician', 'doctor',
            'therapy', 'treatment', 'care', 'center', 'clinic',
            'unit', 'ward', 'department',
            
            # Conditions
            'diabetes', 'cancer', 'fertility', 'maternity',
            'critical', 'intensive', 'icu', 'trauma'
        ]
        
        for keyword in medical_keywords:
            if keyword in url_lower or keyword in text_lower or keyword in path_lower:
                return True
        
        return False
    
    def _save_departments_list(self, departments: List[Dict[str, Any]], 
                               all_links: List[Dict[str, Any]]):
        """Save departments and all links"""
        
        # Filtered departments
        filepath_dept = self.output_dir / "departments_list.json"
        data_dept = {
            "discovered_at": datetime.now().isoformat(),
            "total_departments": len(departments),
            "departments": departments
        }
        
        with open(filepath_dept, 'w', encoding='utf-8') as f:
            json.dump(data_dept, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Departments saved: {filepath_dept}")
        
        # All links
        filepath_all = self.output_dir / "all_links_found.json"
        data_all = {
            "discovered_at": datetime.now().isoformat(),
            "total_links": len(all_links),
            "links": all_links
        }
        
        with open(filepath_all, 'w', encoding='utf-8') as f:
            json.dump(data_all, f, indent=2, ensure_ascii=False)
        
        print(f"💾 All links saved: {filepath_all}")
    
    def step2_scrape_department_doctors(self, dept_url: str, dept_name: str) -> Dict[str, Any]:
        """Scrape doctors from department"""
        print("\n" + "="*70)
        print("STEP 2: SCRAPING DOCTORS")
        print("="*70)
        print(f"🏥 {dept_name}")
        print(f"🌐 {dept_url}")
        
        if not PLAYWRIGHT_AVAILABLE:
            return None
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=False, slow_mo=500)
                page = browser.new_page()
                page.set_default_timeout(30000)
                
                print("\n📄 Loading...")
                page.goto(dept_url, wait_until='networkidle', timeout=60000)
                time.sleep(3)
                
                # Scroll
                print("📜 Scrolling...")
                for _ in range(5):
                    page.evaluate("window.scrollBy(0, window.innerHeight)")
                    time.sleep(1)
                
                # Extract
                print("\n👨‍⚕️ Extracting doctors...")
                doctors = self._extract_doctors(page, dept_name)
                
                print(f"\n✅ Found {len(doctors)} doctors")
                print("(Closing in 5 seconds...)")
                time.sleep(5)
                
                browser.close()
                
                return {
                    "metadata": {
                        "scraped_at": datetime.now().isoformat(),
                        "department": dept_name,
                        "department_url": dept_url,
                        "total_doctors": len(doctors)
                    },
                    "department": {
                        "name": dept_name,
                        "url": dept_url,
                        "doctors": doctors
                    }
                }
                
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _extract_doctors(self, page, dept_name: str) -> List[Dict[str, Any]]:
        """Extract doctors from page"""
        doctors = []
        
        print("   Searching page text...")
        try:
            body_text = page.inner_text('body')
            lines = body_text.split('\n')
            
            for line in lines:
                line = line.strip()
                if 5 < len(line) < 100 and ('DR.' in line.upper() or 'DR ' in line.upper()):
                    doctor = {'name': line, 'department': dept_name}
                    if not any(d['name'] == doctor['name'] for d in doctors):
                        doctors.append(doctor)
                        print(f"      ✅ {line}")
        except Exception as e:
            print(f"      ⚠️ Error: {e}")
        
        return doctors
    
    def save_doctors(self, data: Dict[str, Any], dept_name: str) -> str:
        """Save doctors to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        clean_name = re.sub(r'[^a-z0-9]+', '_', dept_name.lower())
        filename = f"{clean_name}_doctors_{timestamp}.json"
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Saved: {filepath}")
        return str(filepath)
    
    def display_results(self, data: Dict[str, Any]):
        """Display results"""
        print("\n" + "="*70)
        print("RESULTS")
        print("="*70)
        
        dept = data['department']
        doctors = dept['doctors']
        
        print(f"\n🏥 {dept['name']}")
        print(f"👨‍⚕️ {len(doctors)} doctors found\n")
        
        for i, doc in enumerate(doctors, 1):
            print(f"{i}. {doc['name']}")
    
    def run(self):
        """Main execution"""
        print("\n" + "🏥"*35)
        print("KG HOSPITAL SCRAPER")
        print("🏥"*35)
        
        # Step 1
        departments = self.step1_discover_departments()
        
        if not departments:
            print("\n❌ No departments found")
            print("\n💡 Check: output/all_links_found.json")
            return
        
        # Display
        print("\n" + "="*70)
        print("SELECT DEPARTMENT")
        print("="*70)
        
        for i, dept in enumerate(departments, 1):
            print(f"{i:2d}. {dept['text']}")
        
        print("\n" + "="*70)
        
        # Get choice
        choice = input("\n👉 Number (or 'q' to quit): ").strip()
        
        if choice.lower() == 'q':
            return
        
        if not choice.isdigit():
            print("❌ Invalid")
            return
        
        idx = int(choice) - 1
        if not (0 <= idx < len(departments)):
            print("❌ Out of range")
            return
        
        selected = departments[idx]
        # ADD THIS:
        print(f"\nDEBUG: selected = {selected}")
        print(f"DEBUG: Keys in selected = {selected.keys()}")
        
        # Step 2
        result = self.step2_scrape_department_doctors(selected['url'], selected['text'])
        
        if result:
            self.display_results(result)
            self.save_doctors(result, selected['text'])


if __name__ == "__main__":
    try:
        scraper = KGHospitalScraperFixed()
        scraper.run()
        
    except KeyboardInterrupt:
        print("\n⚠️ Cancelled")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "🎊"*35)
    print("Done!")
    print("🎊"*35 + "\n")