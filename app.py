from flask import Flask, request, jsonify
from flask_cors import CORS
import PyPDF2
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from nltk.corpus import stopwords
import joblib
import nltk
import os

app = Flask(__name__)
CORS(app)
nltk_data_path = "/tmp/nltk_data"
os.makedirs(nltk_data_path, exist_ok=True)
nltk.data.path.append(nltk_data_path)
nltk.download("stopwords", download_dir=nltk_data_path)

RAW_SKILLS = [
  "C","C#","C++","Java","Python","PHP","Kotlin","R","Swift","Objective-C",
  "HTML","CSS","JavaScript","TypeScript",
  "React","Redux","Angular","Vue.js","Next.js",
  "Node.js","Express","Fastify","NestJS","REST API","REST APIs","GraphQL","Web Development",
  "APIs","WordPress",

  ".NET",".NET Core","ASP.NET",
  "Spring Boot","Hibernate",
  "Django","Flask","Laravel","Symfony",
  "Core Data",

  "MySQL","PostgreSQL","SQL","SQL Server","MongoDB",

  "Data Analysis","Data Science","Data Visualization",
  "Machine Learning","Deep Learning","NLP",
  "NumPy","Pandas","Keras","TensorFlow","PyTorch",
  "Statistics","Tableau","Power BI",

  "AWS","Azure","GCP",
  "Docker","Kubernetes","Helm",
  "Terraform","Jenkins","CI/CD",
  "Microservices","Linux","Ansible",

  "Android","Android Development","Android SDK",
  "iOS","iOS Development","Xcode",

  "UI/UX","UI/UX Design",
  "Figma","Adobe","Adobe Illustrator","Adobe XD",
  "Photoshop","Sketch","Wireframing","Prototyping",

  "Unity","Unreal","Unreal Engine",
  "Game Design","Game Physics",

  "Blockchain","Ethereum","Solidity",
  "Smart Contracts","Web3","Web3.js",

  "Network Security",
  "Ethical Hacking","Penetration Testing",
  "Firewalls","SIEM",

  "SEO","Google Analytics",
  "Digital Marketing","Marketing Strategy",
  "Content Creation","PPC",

  "Agile","Scrum","git","github",
  "Project Management","Stakeholder Management",
  "Communication","Leadership","Teamwork",
  "Jira","Recruitment","Talent Management",

  # ===== ADDITIONAL PROGRAMMING & SCRIPTING =====
  "Go","Golang","Rust","Scala","Perl","Ruby","MATLAB",
  "Bash","Shell Scripting","PowerShell",

  # ===== FRONTEND & UI =====
  "Bootstrap","Tailwind CSS","Material UI","Chakra UI",
  "SASS","LESS","Webpack","Vite","Parcel",
  "Responsive Design","Cross Browser Testing",

  # ===== BACKEND & SYSTEMS =====
  "Spring","Quarkus","Micronaut",
  "FastAPI","Bottle",
  "GraphQL Subscriptions","WebSockets","gRPC",
  "SOAP","Message Queues",

  # ===== DATABASE & DATA STORES =====
  "SQLite","Oracle","MariaDB",
  "Redis","Cassandra","CouchDB","DynamoDB",
  "Firebase","Firestore","Neo4j","Elasticsearch",

  # ===== DATA ENGINEERING & BIG DATA =====
  "Data Engineering","Big Data","ETL",
  "Apache Hadoop","Apache Spark","Kafka","Flink",
  "Airflow","Snowflake","Redshift","BigQuery",

  # ===== AI / ML ADVANCED =====
  "Computer Vision","Recommendation Systems",
  "Time Series Analysis","Feature Engineering",
  "Model Deployment","MLOps",
  "OpenCV","spaCy","NLTK","Hugging Face",
  "LLM","Prompt Engineering",

  # ===== CLOUD & INFRASTRUCTURE =====
  "Cloud Computing","Cloud Security",
  "EC2","S3","Lambda","CloudFront",
  "API Gateway","Serverless Architecture",
  "Virtual Machines","Load Balancing",

  # ===== DEVOPS & SRE =====
  "GitHub Actions","GitLab CI","Bitbucket Pipelines",
  "ArgoCD","Flux","Istio","Consul",
  "Monitoring","Logging","Prometheus","Grafana",
  "ELK Stack","SRE","High Availability",

  # ===== MOBILE & CROSS PLATFORM =====
  "Flutter","React Native","Ionic",
  "SwiftUI","Jetpack Compose",
  "Mobile Testing","App Store Deployment",

  # ===== TESTING & QA =====
  "Software Testing","Manual Testing","Automation Testing",
  "Unit Testing","Integration Testing","System Testing",
  "Selenium","Cypress","Playwright","Jest",
  "Mocha","Chai","JUnit","PyTest",
  "Load Testing","Performance Testing",

  # ===== CYBERSECURITY ADVANCED =====
  "Cyber Security","SOC","IAM",
  "OWASP","Zero Trust",
  "Vulnerability Assessment","Threat Modeling",
  "Encryption","PKI","Identity Management",
  "Cloud Security","Application Security",

  # ===== ENTERPRISE & BUSINESS TECH =====
  "ERP","CRM","SAP","Salesforce",
  "ServiceNow",
  "Business Intelligence","ITSM",

  # ===== PRODUCT & MANAGEMENT =====
  "Product Management","Program Management",
  "Risk Management","Release Management",
  "Requirement Analysis","Business Analysis",
  "Documentation","Technical Writing",

  # ===== SOFT + PROFESSIONAL =====
  "Problem Solving","Critical Thinking",
  "Time Management","Decision Making",
  "Collaboration","Mentoring",
  "Client Communication","Presentation Skills"
]

skillss= [  "C","C#","C++","Java","Python","PHP","Kotlin","R","Swift","Objective-C",
  "HTML","CSS","JavaScript","TypeScript",
  "React","Redux","Angular","Vue.js","Next.js",
  "Node.js","Express","Fastify","NestJS","REST API","REST APIs","GraphQL","Web Development",
  "APIs","WordPress",

  ".NET",".NET Core","ASP.NET",
  "Spring Boot","Hibernate",
  "Django","Flask","Laravel","Symfony",
  "Core Data",

  "MySQL","PostgreSQL","SQL","SQL Server","MongoDB",

  "Data Analysis","Data Science","Data Visualization",
  "Machine Learning","Deep Learning","NLP",
  "NumPy","Pandas","Keras","TensorFlow","PyTorch",
  "Statistics","Tableau","Power BI",

  "AWS","Azure","GCP",
  "Docker","Kubernetes","Helm",
  "Terraform","Jenkins","CI/CD",
  "Microservices","Linux","Ansible",

  "Android","Android Development","Android SDK",
  "iOS","iOS Development","Xcode",

  "UI/UX","UI/UX Design",
  "Figma","Adobe","Adobe Illustrator","Adobe XD",
  "Photoshop","Sketch","Wireframing","Prototyping",

  "Unity","Unreal","Unreal Engine",
  "Game Design","Game Physics",

  "Blockchain","Ethereum","Solidity",
  "Smart Contracts","Web3","Web3.js",

  "Security","Network Security",
  "Ethical Hacking","Penetration Testing",
  "Firewalls","SIEM",

  "SEO","Google Analytics",
  "Digital Marketing","Marketing Strategy",
  "Content Creation","PPC",

  "Agile","Scrum",
  "Project Management","Stakeholder Management",
  "Communication","Leadership","Teamwork",
  "Jira","Recruitment","Talent Management",]
a_skills=[ '.net', 'adobe', 'agile', 'analysis', 'analytics', 'android', 'angular', 'ansible', 'apis', 'asp.net', 'aws', 'azure', 'bi', 'blockchain', 'boot', 'c', 'c#', 'c++', 'campaigns', 'cd', 'ci', 'communication', 'content', 'contracts', 'core', 'creation', 'creativity', 'css', 'd', 'data', 'deep', 'design', 'development', 'digital', 'django', 'docker', 'employee', 'engine', 'ethereum', 'ethical', 'excel', 'express', 'fastify', 'figma', 'financial', 'firewalls', 'flask', 'game', 'gcp', 'google', 'graphql', 'hacking', 'helm', 'hibernate', 'hr', 'html', 'illustrator', 'ios', 'java', 'javascript', 'jenkins', 'jira', 'keras', 'kotlin', 'kubernetes', 'laravel', 'leadership', 'learning', 'linux', 'machine', 'management', 'marketing', 'media', 'microservices', 'modeling', 'mongodb', 'mysql', 'nestjs', 'network', 'next.js', 'nlp', 'node.js', 'numpy', 'objective', 'pandas', 'penetration', 'photoshop', 'php', 'physics', 'policies', 'postgresql', 'power', 'ppc', 'problem', 'project', 'prototyping', 'python', 'r', 'react', 'recruitment', 'redux', 'relations', 'rest', 'risk', 'science', 'scrum', 'sdk', 'security', 'seo', 'server', 'siem', 'sketch', 'smart', 'social', 'solidity', 'solving', 'spring', 'sql', 'stakeholder', 'statistics', 'strategy', 'swift', 'symfony', 'tableau', 'talent', 'teamwork', 'tensorflow', 'terraform', 'testing', 'training', 'typescript', 'ui', 'unity', 'unreal', 'ux', 'visualization', 'vr', 'vue.js', 'web3', 'web3.js', 'web3js', 'wireframing', 'wordpress', 'xcode', 'xd'
]
skilll= [s.lower() for s in skillss]
minus_skill= [s for s in a_skills if s not in skilll]
SKILLS = sorted({s.lower() for s in RAW_SKILLS}, key=len, reverse=True)
STOP_WORDS = set(stopwords.words("english"))
model = joblib.load("job_role_model.pkl")
vector = joblib.load("tfidf_vectorizer.pkl")


def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\.\+\#/ ]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def remove_stopwords(text: str) -> str:
    tokens = text.split()
    tokens = [t for t in tokens if t not in STOP_WORDS]
    return " ".join(tokens)

def extract_skills(text: str):
    found = set()
    for skill in SKILLS:
        pattern = r'(?<![a-z0-9])' + re.escape(skill) + r'(?![a-z0-9])'
        if re.search(pattern, text):
            found.add(skill)
    return sorted(found)

        
@app.route("/predict", methods=["POST"])
def predict():
    if "resume" not in request.files:
        return jsonify({"error": "Resume file is required"}), 400

    if "jobDescrip" not in request.form:
        return jsonify({"error": "Job description is required"}), 400

    file = request.files["resume"]
    job_desc = request.form["jobDescrip"]

    if file.filename == "":
        return jsonify({"error": "Empty resume file"}), 400

    try:
        reader = PyPDF2.PdfReader(file)
        resume_text = ""
        for page in reader.pages:
            if page.extract_text():
                resume_text += page.extract_text()
    except Exception as e:
        return jsonify({"error": f"PDF read failed: {e}"}), 500

    resume_text = clean_text(resume_text)
    job_desc = clean_text(job_desc)

    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(job_desc)

    if not resume_skills or not jd_skills:
        return jsonify({
            "score": 0,
            "resume_skills": resume_skills,
            "job_required_skills": jd_skills,
            "missing_skills": jd_skills
        })

    resume_set = set(resume_skills)
    jd_set = set(jd_skills)

    matched = resume_set.intersection(jd_set)
    coverage_score = (len(matched) / len(jd_set)) * 100
    vectorizer = TfidfVectorizer()

    tfidf = vectorizer.fit_transform([
        remove_stopwords(" ".join(resume_skills)),
        remove_stopwords(" ".join(jd_skills))
    ])
    tfidf_score = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0] * 100

    final_score = (0.7 * coverage_score) + (0.3 * tfidf_score)


    r_skill= [s for s in resume_skills if s not in minus_skill]
    j_skill= [s for s in jd_skills if s not in minus_skill]
    print(resume_skills)
    print(r_skill)
    print(len(RAW_SKILLS)) 

    print(jd_skills)




    test =[
        "c",
        "c++",
        "ci/cd",
        "collaboration",
        "css",
        "fastapi",
        "git",
        "github",
        "html",
        "javascript",
        "leadership",
        "less",
        "mongodb",
        "mysql",
        "next.js",
        "postgresql",
        "python",
        "seo",
        "tailwind css",
        "typescript",
        "web development",
        "websockets"
        ]


  

    vec= vector.transform(test)
    predic=model.predict_proba(vec)[0]
    classes = model.classes_
    top_idx = predic.argsort()[-3:][::-1]

    job_recom=[{
        "role":classes[i],
        "predict":float(predic[i])
    }
    for i in top_idx
    ]
    print(job_recom)




    def has_linkedin(text):
        return "linkedin.com" in text.lower()

    def has_github(text):
        return "github.com" in text.lower()

    def has_portfolio(text):
        return bool(re.search(r"(portfolio|website|https?://)", text.lower()))
    def has_section(text, keywords):
        text = text.lower()
        return any(k in text for k in keywords)
    def has_metrics(text):
        return bool(re.search(
            r"\b\d+(\.\d+)?\s*(%|\+|years?|months?|projects?|users?)\b",
            text.lower()
        ))
    def resume_too_short(text, min_words=250):
        return len(text.split()) < min_words


    def generate_suggestions(
        resume_text,
        matched_skills,
        missing_skills,
        jd_skills
    ):
        suggestions = []
        if missing_skills:
            suggestions.append(
                f"Add or learn missing job-required skills: {', '.join(missing_skills[:5])}"
            )
        if matched_skills:
            suggestions.append(
                f"Highlight these matching skills clearly in experience or projects: {', '.join(matched_skills[:5])}"
            )
        if not has_section(resume_text, ["project", "projects"]):
            suggestions.append(
                "Add a Projects section showcasing relevant technical or real-world work"
            )
        if not has_section(resume_text, ["internship", "experience", "work experience"]):
            suggestions.append(
                "Include internships, freelance work, or hands-on experience"
            )        
        if not has_metrics(resume_text):
            suggestions.append(
                "Quantify your achievements using numbers (e.g., improved performance by 30%)"
            )
        if resume_too_short(resume_text):
            suggestions.append(
                "Resume appears short; consider adding more detail about projects and responsibilities"
            )
        if not has_linkedin(resume_text):
            suggestions.append(
                "Add your LinkedIn profile link to improve recruiter visibility"
            )
        if not has_github(resume_text):
            suggestions.append(
                "Include your GitHub repository link to showcase your code and projects"
            )
        if not has_portfolio(resume_text):
            suggestions.append(
                "Add a portfolio or personal website to demonstrate your work visually"
            )
        if not has_section(resume_text, ["hobby", "hobbies", "interest", "interests"]):
            suggestions.append(
                "Add a Hobbies or Interests section to show personality and soft skills"
            )
        if len(jd_skills) > len(matched_skills) * 2:
            suggestions.append(
                "Tailor your resume more closely to the job description keywords"
            )

        return suggestions



    suggestions = generate_suggestions(
        resume_text=resume_text,
        matched_skills=sorted(matched),
        missing_skills=sorted(jd_set - resume_set),
        jd_skills=jd_skills
    )

    return jsonify({
        "score": round(final_score, 2),
        "coverage_score": round(coverage_score, 2),
        "tfidf_score": round(tfidf_score, 2),
        "matched_skills": sorted(matched),
        "missing_skills": sorted(jd_set - resume_set),
        "resume_skills": r_skill,
        "job_required_skills": j_skill,
        "job_recom":job_recom,
        "suggestions":suggestions
    })


    


    
   



if __name__ == "__main__":
    app.run()
