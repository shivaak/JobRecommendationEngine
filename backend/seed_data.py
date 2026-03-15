import random
from datetime import datetime, timedelta

from models import db, Job
from services.nlp_service import generate_embedding, embedding_to_bytes

MOCK_JOBS = [
    {
        "title": "Backend Python Developer",
        "company": "TechCorp Inc.",
        "description": (
            "We are looking for an experienced Python developer to build and maintain "
            "backend services. You will work with Flask, Django, REST APIs, PostgreSQL, "
            "and Redis. Strong understanding of software design patterns, microservices "
            "architecture, and test-driven development required. Experience with Docker "
            "and CI/CD pipelines is a plus."
        ),
        "category": "Software Development",
        "location": "Remote",
        "job_type": "Full-time",
        "skills": "python, flask, django, postgresql, redis, docker, rest api, microservices",
    },
    {
        "title": "Frontend React Developer",
        "company": "WebStudio Labs",
        "description": (
            "Join our team as a React developer building modern web applications. "
            "You will create responsive UIs using React, TypeScript, Tailwind CSS, "
            "and Redux. Experience with Next.js, unit testing with Jest, and RESTful "
            "API integration required. Familiarity with Figma and UI/UX design "
            "principles is a bonus."
        ),
        "category": "Software Development",
        "location": "New York, USA",
        "job_type": "Full-time",
        "skills": "react, javascript, typescript, tailwind css, redux, next.js, html, css, figma",
    },
    {
        "title": "Full Stack JavaScript Developer",
        "company": "InnovateTech",
        "description": (
            "Looking for a full stack developer proficient in Node.js and React. "
            "You will build end-to-end features, work with MongoDB, Express.js, and "
            "deploy on AWS. Knowledge of GraphQL, Docker, and agile methodologies "
            "preferred. Join a fast-paced startup environment."
        ),
        "category": "Software Development",
        "location": "San Francisco, USA",
        "job_type": "Full-time",
        "skills": "javascript, node.js, react, mongodb, express, aws, graphql, docker, agile",
    },
    {
        "title": "Junior Software Engineer",
        "company": "StartupXYZ",
        "description": (
            "Great opportunity for recent graduates. Work on web applications using "
            "Python and JavaScript. Learn from senior engineers while contributing to "
            "real projects. Training provided on our tech stack including React, Flask, "
            "and PostgreSQL. Strong fundamentals in data structures and algorithms expected."
        ),
        "category": "Software Development",
        "location": "Remote",
        "job_type": "Full-time",
        "skills": "python, javascript, react, flask, postgresql, git, data structures, algorithms",
    },
    {
        "title": "DevOps Engineer",
        "company": "CloudNine Systems",
        "description": (
            "Manage cloud infrastructure and CI/CD pipelines. Experience with AWS, "
            "Docker, Kubernetes, Terraform, and Jenkins required. You will automate "
            "deployment processes, monitor system health, and ensure 99.9 percent uptime. "
            "Strong Linux administration skills and scripting with Python or Bash expected."
        ),
        "category": "Software Development",
        "location": "Remote",
        "job_type": "Full-time",
        "skills": "aws, docker, kubernetes, terraform, jenkins, linux, python, ci/cd, devops",
    },
    {
        "title": "Mobile App Developer (React Native)",
        "company": "AppWorks Studio",
        "description": (
            "Build cross-platform mobile applications using React Native. Experience "
            "with iOS and Android development, Redux, Firebase, and REST APIs required. "
            "You will work closely with designers to implement pixel-perfect UIs and "
            "optimize app performance."
        ),
        "category": "Software Development",
        "location": "London, UK",
        "job_type": "Full-time",
        "skills": "react native, javascript, mobile development, ios, android, redux, firebase",
    },
    {
        "title": "Data Scientist",
        "company": "DataMinds Analytics",
        "description": (
            "Analyze large datasets and build predictive models. Strong skills in Python, "
            "pandas, scikit-learn, and machine learning required. Experience with deep "
            "learning frameworks like TensorFlow or PyTorch, SQL databases, and data "
            "visualization with matplotlib or seaborn. Statistical analysis and A/B "
            "testing experience preferred."
        ),
        "category": "Data",
        "location": "Remote",
        "job_type": "Full-time",
        "skills": "python, pandas, scikit-learn, machine learning, tensorflow, pytorch, sql, statistics, data analysis",
    },
    {
        "title": "Machine Learning Engineer",
        "company": "AI Solutions Corp",
        "description": (
            "Design and deploy machine learning models at scale. Proficiency in Python, "
            "TensorFlow, PyTorch, and MLOps required. You will build NLP models, "
            "recommendation systems, and computer vision applications. Experience with "
            "model serving, A/B testing, and cloud platforms (AWS/GCP) needed."
        ),
        "category": "Data",
        "location": "Bangalore, India",
        "job_type": "Full-time",
        "skills": "python, machine learning, deep learning, tensorflow, pytorch, nlp, aws, mlops",
    },
    {
        "title": "Data Analyst",
        "company": "InsightFlow",
        "description": (
            "Transform raw data into actionable insights. Proficiency in SQL, Excel, "
            "Python, and visualization tools like Tableau or Power BI required. You "
            "will create dashboards, perform statistical analysis, and present findings "
            "to stakeholders. Strong communication and business acumen needed."
        ),
        "category": "Data",
        "location": "Chicago, USA",
        "job_type": "Full-time",
        "skills": "sql, excel, python, tableau, power bi, data analysis, statistics, communication",
    },
    {
        "title": "NLP Research Engineer",
        "company": "LangTech AI",
        "description": (
            "Work on cutting-edge natural language processing projects. Experience with "
            "transformer models, BERT, GPT, sentence embeddings, and text classification "
            "required. Proficiency in Python, PyTorch, and huggingface transformers "
            "library. Publications in NLP conferences are a plus."
        ),
        "category": "Data",
        "location": "Remote",
        "job_type": "Full-time",
        "skills": "python, nlp, pytorch, transformers, deep learning, machine learning, bert",
    },
    {
        "title": "UI/UX Designer",
        "company": "DesignCraft Agency",
        "description": (
            "Create beautiful and intuitive user interfaces. Expert in Figma, Adobe XD, "
            "and design systems. You will conduct user research, create wireframes and "
            "prototypes, and collaborate with developers. Strong portfolio showing web "
            "and mobile design work required. Knowledge of HTML/CSS is a plus."
        ),
        "category": "Design",
        "location": "Remote",
        "job_type": "Full-time",
        "skills": "figma, ui/ux, ux design, ui design, adobe xd, prototyping, user research, html, css",
    },
    {
        "title": "Product Designer",
        "company": "ProductLab",
        "description": (
            "Own the design process from research to delivery. Create user flows, "
            "wireframes, and high-fidelity mockups using Figma. Collaborate with "
            "product managers and engineers. Experience with design systems, "
            "accessibility standards, and data-driven design."
        ),
        "category": "Design",
        "location": "Berlin, Germany",
        "job_type": "Full-time",
        "skills": "figma, product design, ui/ux, ux design, wireframing, prototyping, design systems",
    },
    {
        "title": "Graphic Designer",
        "company": "CreativeEdge",
        "description": (
            "Design marketing materials, social media graphics, and brand assets. "
            "Proficiency in Adobe Photoshop, Illustrator, and InDesign required. "
            "Experience with motion graphics and video editing is a plus. Strong "
            "typography and color theory knowledge expected."
        ),
        "category": "Design",
        "location": "Remote",
        "job_type": "Contract",
        "skills": "photoshop, illustrator, graphic design, typography, branding, social media",
    },
    {
        "title": "Digital Marketing Manager",
        "company": "GrowthHack Inc.",
        "description": (
            "Lead digital marketing campaigns across channels. Experience with SEO, "
            "SEM, social media marketing, email campaigns, and analytics. Proficiency "
            "in Google Analytics, Google Ads, and marketing automation tools. Strong "
            "content strategy and copywriting skills required."
        ),
        "category": "Marketing",
        "location": "Remote",
        "job_type": "Full-time",
        "skills": "marketing, seo, social media, google analytics, content writing, email marketing",
    },
    {
        "title": "Content Marketing Specialist",
        "company": "ContentFirst Media",
        "description": (
            "Create compelling content for blogs, newsletters, and social media. "
            "Strong writing skills and SEO knowledge required. Experience with "
            "WordPress, analytics tools, and content management systems. Ability to "
            "develop content strategies aligned with business goals."
        ),
        "category": "Marketing",
        "location": "Austin, USA",
        "job_type": "Full-time",
        "skills": "content writing, seo, marketing, social media, wordpress, analytics",
    },
    {
        "title": "Java Backend Developer",
        "company": "Enterprise Solutions Ltd",
        "description": (
            "Build enterprise-grade Java applications using Spring Boot. Experience "
            "with microservices, Kafka, PostgreSQL, and REST APIs required. Strong "
            "understanding of OOP principles, design patterns, and test-driven "
            "development. Familiarity with cloud platforms and containerization."
        ),
        "category": "Software Development",
        "location": "Toronto, Canada",
        "job_type": "Full-time",
        "skills": "java, spring, microservices, postgresql, rest api, docker, kubernetes",
    },
    {
        "title": "Cybersecurity Analyst",
        "company": "SecureNet Corp",
        "description": (
            "Monitor and protect organization systems from security threats. "
            "Experience with penetration testing, vulnerability assessment, SIEM "
            "tools, and incident response. Knowledge of network security, firewalls, "
            "and encryption protocols. Certifications like CISSP or CEH preferred."
        ),
        "category": "Software Development",
        "location": "Washington DC, USA",
        "job_type": "Full-time",
        "skills": "cybersecurity, penetration testing, network security, linux, python",
    },
    {
        "title": "QA Automation Engineer",
        "company": "QualityFirst Tech",
        "description": (
            "Design and implement automated test suites. Experience with Selenium, "
            "Cypress, Python or JavaScript, and CI/CD integration. You will create "
            "test plans, identify bugs, and ensure software quality across web and "
            "mobile platforms. Strong analytical and communication skills required."
        ),
        "category": "Software Development",
        "location": "Remote",
        "job_type": "Full-time",
        "skills": "selenium, cypress, python, javascript, automation, testing, ci/cd, agile",
    },
    {
        "title": "Data Engineer",
        "company": "PipelineIO",
        "description": (
            "Build and maintain data pipelines using Python, Apache Spark, and "
            "Airflow. Experience with cloud data warehouses (Snowflake, BigQuery), "
            "ETL processes, and SQL optimization. You will design scalable data "
            "architectures to support analytics and machine learning teams."
        ),
        "category": "Data",
        "location": "Remote",
        "job_type": "Full-time",
        "skills": "python, sql, apache spark, airflow, data engineering, aws, etl",
    },
    {
        "title": "Software Engineering Intern",
        "company": "TechGiant Corp",
        "description": (
            "Summer internship for CS students. Work on real projects using Python, "
            "JavaScript, and cloud technologies. Mentorship from senior engineers. "
            "Learn agile methodologies, version control with Git, and software "
            "development best practices. Stipend provided."
        ),
        "category": "Software Development",
        "location": "Remote",
        "job_type": "Internship",
        "skills": "python, javascript, git, agile, data structures, algorithms",
    },
    {
        "title": "Data Science Intern",
        "company": "AnalyticsPro",
        "description": (
            "Join our data team for a 6-month internship. Work on real-world machine "
            "learning projects using Python, pandas, and scikit-learn. Learn about "
            "model deployment, A/B testing, and data visualization. Strong statistics "
            "background required."
        ),
        "category": "Data",
        "location": "Hyderabad, India",
        "job_type": "Internship",
        "skills": "python, pandas, machine learning, scikit-learn, statistics, data analysis",
    },
    {
        "title": "Cloud Solutions Architect",
        "company": "CloudArch Systems",
        "description": (
            "Design and implement cloud infrastructure solutions on AWS and Azure. "
            "Experience with serverless architectures, microservices, and infrastructure "
            "as code (Terraform/CloudFormation). Lead technical discussions and create "
            "architecture documentation."
        ),
        "category": "Software Development",
        "location": "Remote",
        "job_type": "Full-time",
        "skills": "aws, azure, terraform, docker, kubernetes, microservices, cloud architecture",
    },
    {
        "title": "AI Product Manager",
        "company": "AIVentures",
        "description": (
            "Lead AI product development from concept to launch. Understand machine "
            "learning capabilities and limitations. Work with engineering and data "
            "science teams to define product requirements. Experience with agile, "
            "user research, and data-driven decision making."
        ),
        "category": "Marketing",
        "location": "San Francisco, USA",
        "job_type": "Full-time",
        "skills": "product management, machine learning, agile, leadership, communication, data analysis",
    },
    {
        "title": "Blockchain Developer",
        "company": "Web3 Innovations",
        "description": (
            "Build decentralized applications on Ethereum and Solana. Proficiency in "
            "Solidity, Web3.js, and smart contract development required. Experience "
            "with DeFi protocols, NFT marketplaces, and blockchain security. Strong "
            "JavaScript/TypeScript skills needed."
        ),
        "category": "Software Development",
        "location": "Remote",
        "job_type": "Full-time",
        "skills": "blockchain, solidity, web3, javascript, typescript, ethereum, smart contracts",
    },
    {
        "title": "Technical Writer",
        "company": "DocuTech",
        "description": (
            "Create technical documentation for software products. Write API docs, "
            "user guides, and tutorials. Experience with Markdown, Git, and developer "
            "tools. Strong writing skills and ability to explain complex concepts "
            "simply. Programming knowledge in Python or JavaScript is a plus."
        ),
        "category": "Marketing",
        "location": "Remote",
        "job_type": "Contract",
        "skills": "content writing, technical writing, documentation, git, python, javascript",
    },
    {
        "title": "Database Administrator",
        "company": "DataVault Systems",
        "description": (
            "Manage and optimize database systems including PostgreSQL, MySQL, and "
            "MongoDB. Handle backup strategies, performance tuning, and security. "
            "Experience with database replication, sharding, and cloud-hosted databases. "
            "Strong SQL skills and monitoring expertise required."
        ),
        "category": "Software Development",
        "location": "Remote",
        "job_type": "Full-time",
        "skills": "postgresql, mysql, mongodb, sql, database administration, linux, performance tuning",
    },
    {
        "title": "SEO Specialist",
        "company": "RankUp Digital",
        "description": (
            "Optimize websites for search engines to increase organic traffic. "
            "Experience with keyword research, on-page SEO, link building, and "
            "technical SEO. Proficiency in Google Analytics, Search Console, Ahrefs "
            "or SEMrush."
        ),
        "category": "Marketing",
        "location": "Remote",
        "job_type": "Full-time",
        "skills": "seo, marketing, google analytics, content writing, html, data analysis",
    },
    {
        "title": "iOS Developer (Swift)",
        "company": "AppCraft Mobile",
        "description": (
            "Build native iOS applications using Swift and SwiftUI. Experience with "
            "UIKit, Core Data, and RESTful API integration. Knowledge of Apple Human "
            "Interface Guidelines and App Store submission process."
        ),
        "category": "Software Development",
        "location": "London, UK",
        "job_type": "Full-time",
        "skills": "swift, ios, mobile development, swiftui, rest api, git",
    },
    {
        "title": "Embedded Systems Engineer",
        "company": "IoTech Solutions",
        "description": (
            "Develop firmware for IoT devices using C and C++. Experience with "
            "microcontrollers (ARM Cortex), RTOS, and communication protocols "
            "(MQTT, BLE, WiFi). Strong debugging skills with oscilloscopes and "
            "logic analyzers."
        ),
        "category": "Software Development",
        "location": "Munich, Germany",
        "job_type": "Full-time",
        "skills": "c++, c, embedded systems, iot, arm, firmware, linux",
    },
    {
        "title": "Python Django Developer",
        "company": "WebForge Solutions",
        "description": (
            "Build scalable web applications with Django and Django REST Framework. "
            "Experience with PostgreSQL, Celery, Redis, and deploying to AWS or Heroku. "
            "Write clean, testable code following best practices. Knowledge of "
            "authentication, authorization, and API design patterns."
        ),
        "category": "Software Development",
        "location": "Remote",
        "job_type": "Full-time",
        "skills": "python, django, postgresql, redis, aws, rest api, celery, git",
    },
]


def seed_jobs():
    """Seed the database with mock jobs if empty."""
    if Job.query.count() > 0:
        print("Jobs already seeded — skipping.")
        return 0

    count = 0
    for i, data in enumerate(MOCK_JOBS):
        days_ago = random.randint(0, 30)

        job = Job(
            title=data["title"],
            company=data["company"],
            description=data["description"],
            category=data["category"],
            location=data["location"],
            job_type=data["job_type"],
            url=f"https://example.com/jobs/{i + 1}",
            source="seed",
            skills=data["skills"],
            posted_at=datetime.utcnow() - timedelta(days=days_ago),
        )

        embed_text = f"{job.title} {job.description} {job.skills}"
        embedding = generate_embedding(embed_text)
        job.embedding = embedding_to_bytes(embedding)

        db.session.add(job)
        count += 1

    db.session.commit()
    print(f"Seeded {count} mock jobs.")
    return count
