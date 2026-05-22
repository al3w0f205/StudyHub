import os
import re

SKILLS_DIR = r"C:\Users\power\.gemini\antigravity-cli\skills"

CATEGORY_KEYWORDS = {
    'web-development': [
        'react', 'vue', 'angular', 'svelte', 'nextjs', 'gatsby', 'remix',
        'html', 'css', 'javascript', 'typescript', 'frontend', 'web', 'tailwind',
        'bootstrap', 'sass', 'less', 'webpack', 'vite', 'rollup', 'parcel',
        'rest api', 'graphql', 'http', 'fetch', 'axios', 'cors',
        'responsive', 'seo', 'accessibility', 'a11y', 'pwa', 'progressive',
        'dom', 'jsx', 'tsx', 'component', 'router', 'routing'
    ],
    'backend': [
        'nodejs', 'node.js', 'express', 'fastapi', 'django', 'flask',
        'spring', 'java', 'python', 'golang', 'rust', 'c#', 'csharp',
        'dotnet', '.net', 'laravel', 'php', 'ruby', 'rails',
        'server', 'backend', 'api', 'rest', 'graphql', 'database',
        'sql', 'mongodb', 'postgres', 'mysql', 'redis', 'cache',
        'authentication', 'auth', 'jwt', 'oauth', 'session',
        'middleware', 'routing', 'controller', 'model'
    ],
    'database': [
        'database', 'sql', 'postgres', 'postgresql', 'mysql', 'mariadb',
        'mongodb', 'nosql', 'firestore', 'dynamodb', 'cassandra',
        'elasticsearch', 'redis', 'memcached', 'graphql', 'prisma',
        'orm', 'query', 'migration', 'schema', 'index'
    ],
    'ai-ml': [
        'ai', 'artificial intelligence', 'machine learning', 'ml',
        'deep learning', 'neural', 'tensorflow', 'pytorch', 'scikit',
        'nlp', 'computer vision', 'cv', 'llm', 'gpt', 'bert',
        'classification', 'regression', 'clustering', 'transformer',
        'embedding', 'vector', 'training', 'model', 'claude', 'gemini'
    ],
    'devops': [
        'devops', 'docker', 'kubernetes', 'k8s', 'ci/cd', 'git',
        'github', 'gitlab', 'jenkins', 'gitlab-ci', 'github actions',
        'aws', 'azure', 'gcp', 'terraform', 'ansible', 'vagrant',
        'deploy', 'deployment', 'container', 'orchestration',
        'monitoring', 'logging', 'prometheus', 'grafana'
    ],
    'cloud': [
        'aws', 'amazon', 'azure', 'gcp', 'google cloud', 'cloud',
        'ec2', 's3', 'lambda', 'cloudformation', 'terraform',
        'serverless', 'functions', 'storage', 'cdn', 'distributed'
    ],
    'security': [
        'security', 'encryption', 'cryptography', 'ssl', 'tls',
        'hashing', 'bcrypt', 'jwt', 'oauth', 'authentication',
        'authorization', 'firewall', 'penetration', 'audit',
        'vulnerability', 'privacy', 'gdpr', 'compliance', 'sast'
    ],
    'testing': [
        'test', 'testing', 'jest', 'mocha', 'jasmine', 'pytest',
        'unittest', 'cypress', 'selenium', 'puppeteer', 'e2e',
        'unit test', 'integration', 'coverage', 'ci/cd'
    ],
    'mobile': [
        'mobile', 'android', 'ios', 'react native', 'flutter',
        'swift', 'kotlin', 'objective-c', 'app', 'native', 'expo'
    ],
    'content': [
        'seo', 'writing', 'copywriting', 'blog', 'article', 'publish', 'content', 'psychologist', 'writer'
    ],
    'automation': [
        'automation', 'scraper', 'bot', 'workflow', 'automate', 'make', 'zapier', 'n8n', 'apify'
    ],
    'game-dev': [
        'game', 'unity', 'godot', 'unreal', 'webgl', '3d'
    ],
    'data-science': [
        'data science', 'pandas', 'numpy', 'matplotlib', 'seaborn', 'plotly', 'analytics', 'statistics'
    ]
}

def determine_category(text):
    text = text.lower()
    scores = {cat: 0 for cat in CATEGORY_KEYWORDS}
    for cat, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if re.search(r'\b' + re.escape(kw) + r'\b', text):
                scores[cat] += 2 if ' ' in kw else 1
    
    best_cat = max(scores, key=scores.get)
    return best_cat if scores[best_cat] > 0 else 'uncategorized'

def process_skill(path):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()

        match = re.match(r'^---\n(.*?)\n---\n(.*)', content, re.DOTALL)
        if not match:
            return False
            
        frontmatter = match.group(1)
        body = match.group(2)
        
        if re.search(r'^category:\s*.+$', frontmatter, re.MULTILINE):
            return False
            
        name_match = re.search(r'^name:\s*(.+)$', frontmatter, re.MULTILINE)
        desc_match = re.search(r'^description:\s*(.+)$', frontmatter, re.MULTILINE)
        
        name = name_match.group(1).strip() if name_match else ''
        desc = desc_match.group(1).strip() if desc_match else ''
        
        search_text = f"{name} {desc}"
        category = determine_category(search_text)
        
        if category != 'uncategorized':
            new_frontmatter = frontmatter + f"\ncategory: {category}"
            new_content = f"---\n{new_frontmatter}\n---\n{body}"
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True
        return False
    except Exception as e:
        print(f"Error processing {path}: {e}")
        return False

def main():
    if not os.path.exists(SKILLS_DIR):
        print(f"Directory {SKILLS_DIR} does not exist.")
        return

    updated = 0
    for root, dirs, files in os.walk(SKILLS_DIR):
        if 'SKILL.md' in files:
            path = os.path.join(root, 'SKILL.md')
            if process_skill(path):
                updated += 1
                
    print(f"Categorized {updated} skills successfully.")

if __name__ == "__main__":
    main()
