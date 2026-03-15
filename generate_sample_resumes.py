"""Generate 5 sample resume PDFs for demo purposes."""

from fpdf import FPDF
import os

OUTPUT_DIR = "sample_resumes"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def make_resume_pdf(filename, name, title, sections):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=20)

    # Name
    pdf.set_font("Helvetica", "B", 22)
    pdf.cell(0, 12, name, new_x="LMARGIN", new_y="NEXT")

    # Title
    pdf.set_font("Helvetica", "", 13)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)

    # Divider
    pdf.set_draw_color(180, 180, 180)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(6)

    for heading, content in sections:
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, heading, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)

        pdf.set_font("Helvetica", "", 11)
        if isinstance(content, list):
            for item in content:
                pdf.cell(5)
                pdf.multi_cell(0, 6, f"- {item}", new_x="LMARGIN", new_y="NEXT")
        else:
            pdf.multi_cell(0, 6, content)
        pdf.ln(4)

    path = os.path.join(OUTPUT_DIR, filename)
    pdf.output(path)
    print(f"Created: {path}")


# ---- Resume 1: Python Backend Developer ----
make_resume_pdf(
    "resume_python_backend.pdf",
    "Arjun Mehta",
    "Python Backend Developer",
    [
        ("Summary", (
            "Experienced Python Backend Developer with 3 years of experience "
            "building web applications using Python, Flask, Django, and REST APIs. "
            "Proficient in PostgreSQL, Redis, Docker, and AWS. Strong understanding "
            "of microservices architecture, test-driven development, and CI/CD pipelines. "
            "Skilled in data structures, algorithms, and software design patterns."
        )),
        ("Skills", [
            "Languages: Python, SQL, Bash",
            "Frameworks: Flask, Django, Django REST Framework",
            "Databases: PostgreSQL, Redis, SQLite",
            "DevOps: Docker, AWS (EC2, S3, RDS), CI/CD, GitHub Actions",
            "Tools: Git, Linux, Postman, pytest",
            "Concepts: REST APIs, Microservices, Agile, TDD",
        ]),
        ("Experience", [
            "Backend Developer at TechStartup (2023-2026): Built REST APIs with Flask "
            "serving 10K+ daily users. Designed PostgreSQL schemas and optimized queries. "
            "Deployed services on AWS using Docker containers.",
            "Junior Developer at WebAgency (2022-2023): Developed Django web applications. "
            "Implemented authentication, caching with Redis, and automated testing with pytest.",
        ]),
        ("Education", [
            "B.Tech in Computer Science, VIT University, 2022",
        ]),
    ]
)

# ---- Resume 2: Data Scientist ----
make_resume_pdf(
    "resume_data_scientist.pdf",
    "Priya Sharma",
    "Data Scientist",
    [
        ("Summary", (
            "Data Scientist with 2 years of experience in machine learning, deep learning, "
            "and statistical analysis. Proficient in Python, pandas, scikit-learn, TensorFlow, "
            "and SQL. Built predictive models for customer churn and recommendation systems. "
            "Experience with data visualization using matplotlib and Tableau."
        )),
        ("Skills", [
            "Languages: Python, R, SQL",
            "ML/AI: scikit-learn, TensorFlow, PyTorch, NLP, Deep Learning",
            "Data: pandas, NumPy, matplotlib, seaborn, Tableau",
            "Databases: PostgreSQL, MongoDB",
            "Tools: Jupyter Notebook, Git, Docker",
            "Concepts: Statistics, A/B Testing, Feature Engineering, Model Deployment",
        ]),
        ("Experience", [
            "Data Scientist at AnalyticsCo (2024-2026): Built customer churn prediction model "
            "achieving 92% accuracy using scikit-learn. Created NLP pipeline for sentiment analysis. "
            "Designed dashboards in Tableau for executive reporting.",
            "Data Science Intern at InsightLab (2023-2024): Cleaned and analyzed datasets with "
            "pandas. Built classification models. Performed A/B testing for product features.",
        ]),
        ("Education", [
            "M.Sc in Data Science, IIT Madras, 2023",
            "B.Sc in Statistics, Delhi University, 2021",
        ]),
    ]
)

# ---- Resume 3: React Frontend Developer ----
make_resume_pdf(
    "resume_react_frontend.pdf",
    "Rahul Verma",
    "Frontend React Developer",
    [
        ("Summary", (
            "Frontend Developer specializing in React, JavaScript, and TypeScript. "
            "2 years of experience building responsive web applications with React, Redux, "
            "Tailwind CSS, and Next.js. Familiar with RESTful APIs, Git, and agile development. "
            "Created UI components and design systems using Figma."
        )),
        ("Skills", [
            "Languages: JavaScript, TypeScript, HTML, CSS",
            "Frameworks: React, Next.js, Redux, Tailwind CSS",
            "Tools: Figma, Git, Vite, Webpack, npm",
            "Testing: Jest, React Testing Library, Cypress",
            "Concepts: Responsive Design, REST APIs, Agile, UI/UX Design",
        ]),
        ("Experience", [
            "Frontend Developer at UILabs (2024-2026): Built React single-page applications "
            "with TypeScript. Implemented state management with Redux. Created responsive layouts "
            "with Tailwind CSS. Integrated REST APIs using Axios.",
            "Junior Developer at WebCraft (2023-2024): Developed reusable React components. "
            "Collaborated with designers using Figma mockups. Wrote unit tests with Jest.",
        ]),
        ("Education", [
            "B.Tech in Information Technology, Anna University, 2023",
        ]),
    ]
)

# ---- Resume 4: Digital Marketing Specialist ----
make_resume_pdf(
    "resume_marketing.pdf",
    "Sneha Iyer",
    "Digital Marketing Specialist",
    [
        ("Summary", (
            "Digital Marketing Specialist with 4 years of experience in SEO, social media "
            "marketing, content writing, and email campaigns. Proficient in Google Analytics, "
            "Google Ads, and marketing automation tools. Strong content strategy, copywriting, "
            "and brand management skills. Managed campaigns with budgets up to 5 lakhs per month."
        )),
        ("Skills", [
            "SEO: On-page SEO, Technical SEO, Keyword Research, Link Building",
            "Platforms: Google Analytics, Google Ads, Facebook Ads, LinkedIn Ads",
            "Content: Content Writing, Copywriting, Blog Management, Social Media",
            "Tools: WordPress, Mailchimp, HubSpot, Canva, Ahrefs, SEMrush",
            "Concepts: Content Strategy, Brand Management, Email Marketing, A/B Testing",
        ]),
        ("Experience", [
            "Digital Marketing Manager at BrandBoost (2024-2026): Led SEO strategy increasing "
            "organic traffic by 150%. Managed social media accounts with 50K+ followers. "
            "Ran Google Ads campaigns with 3x return on ad spend.",
            "Content Marketing Executive at MediaHub (2022-2024): Wrote blog posts and "
            "newsletters. Managed email campaigns in Mailchimp. Tracked analytics and "
            "created monthly performance reports.",
        ]),
        ("Education", [
            "MBA in Marketing, Symbiosis International University, 2022",
            "BBA, Christ University, 2020",
        ]),
    ]
)

# ---- Resume 5: UI/UX Designer ----
make_resume_pdf(
    "resume_uiux_designer.pdf",
    "Kavya Nair",
    "UI/UX Designer",
    [
        ("Summary", (
            "UI/UX Designer with 3 years of experience creating user interfaces and user "
            "experiences for web and mobile applications. Expert in Figma, Adobe XD, and "
            "design systems. Conduct user research, create wireframes and prototypes. "
            "Strong understanding of HTML, CSS, and front-end collaboration."
        )),
        ("Skills", [
            "Design: Figma, Adobe XD, Photoshop, Illustrator, Sketch",
            "UX: User Research, Wireframing, Prototyping, Usability Testing",
            "UI: Design Systems, Typography, Color Theory, Responsive Design",
            "Collaboration: HTML, CSS basics, Zeplin, Handoff to developers",
            "Concepts: Accessibility, Mobile-first Design, Interaction Design",
        ]),
        ("Experience", [
            "UI/UX Designer at DesignStudio (2024-2026): Designed interfaces for 3 SaaS "
            "products used by 20K+ users. Built and maintained a design system in Figma. "
            "Conducted user research interviews and usability testing sessions.",
            "Junior Designer at CreativeAgency (2023-2024): Created wireframes and "
            "high-fidelity mockups in Figma. Designed social media graphics in Photoshop. "
            "Collaborated with developers for pixel-perfect implementation.",
        ]),
        ("Education", [
            "B.Des in Communication Design, NID Ahmedabad, 2023",
        ]),
    ]
)

print("\nAll 5 sample resumes generated in sample_resumes/ folder.")
