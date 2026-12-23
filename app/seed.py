from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    AcademicGoal,
    AreaOfInterest,
    CertificationItem,
    EducationItem,
    FeaturedProject,
    InternshipItem,
    PortfolioProfile,
    SkillCategory,
)


def seed_initial_portfolio(db: Session) -> None:
    """Populate PostgreSQL/SQLite with Sibin Zion C's portfolio if empty."""
    existing_profile = db.scalar(select(PortfolioProfile).limit(1))
    if existing_profile is not None:
        return

    db.add(
        PortfolioProfile(
            id=1,
            cover_name="Sibin Zion C",
            cover_tagline="Data Science Undergraduate • Amrita Vishwa Vidyapeetham",
            cover_location="Coimbatore, India",
            greeting="I'm Sibin Zion C",
            role="Integrated M.Sc. Data Science • Amrita Vishwa Vidyapeetham",
            about_p1=(
                "I am a Data Science undergraduate with hands-on experience in machine learning, "
                "NLP and statistical modelling across end-to-end ML pipelines."
            ),
            about_p2=(
                "I work with Python, Scikit-learn, Power BI, Tableau and SQL, and have completed "
                "industry job simulations with Deloitte and Tata iQ. I enjoy building ML-powered "
                "solutions that solve real problems at scale."
            ),
            image_url="assets/sibin_image.jpeg",
            cgpa="9.26",
            goals_intro="Where I am headed with my studies.",
            interests_intro="The fields I spend most of my time on.",
            skills_intro="Languages, libraries and tools I work with.",
            internships_intro="Internship, traineeship and virtual job simulations.",
            contact_note="Open to conversations about data science and ML opportunities.",
            email="sibinzionc0727@gmail.com",
            linkedin_url="https://www.linkedin.com/in/sibin-zion-c-ds/",
            github_url="https://github.com/SibinZion07",
            location="Coimbatore, India",
            visitor_count=0,
        )
    )

    db.add_all(
        [
            AcademicGoal(
                num_label="01",
                title="Master the foundations",
                description=(
                    "Build depth in statistical inference, multivariate statistics, probability, "
                    "regression and optimisation through my Integrated M.Sc."
                ),
                sort_order=1,
            ),
            AcademicGoal(
                num_label="02",
                title="Build end-to-end ML",
                description=(
                    "Take machine learning work from data cleaning and feature extraction through "
                    "to evaluation and clear reporting."
                ),
                sort_order=2,
            ),
            AcademicGoal(
                num_label="03",
                title="Solve real problems",
                description="Create ML-powered solutions that solve real problems at scale.",
                sort_order=3,
            ),
        ]
    )

    db.add(
        EducationItem(
            degree="Integrated M.Sc. in Data Science",
            institution="Amrita Vishwa Vidyapeetham, Coimbatore",
            period="2023 – Expected 2028",
            cgpa="9.26",
            coursework=[
                "Statistical Inference Theory",
                "Multivariate Statistics",
                "Data Structures",
                "Design and Analysis of Algorithms",
                "Database Management Systems",
                "Machine Learning",
                "Probability Theory",
                "Regression Analysis",
                "Optimization Techniques",
                "Data Visualization",
                "Computer Networks",
                "Operating Systems",
            ],
            sort_order=1,
        )
    )

    db.add_all(
        [
            AreaOfInterest(
                num_label="01",
                title="Machine Learning",
                description="Classification, regression and model benchmarking.",
                sort_order=1,
            ),
            AreaOfInterest(
                num_label="02",
                title="Natural Language Processing",
                description="Sentiment analysis, topic modelling and text pipelines.",
                sort_order=2,
            ),
            AreaOfInterest(
                num_label="03",
                title="Statistical Modelling",
                description="Inference, regression and exploratory data analysis.",
                sort_order=3,
            ),
            AreaOfInterest(
                num_label="04",
                title="Data Visualisation & BI",
                description="Dashboards and visual stories with Power BI and Tableau.",
                sort_order=4,
            ),
        ]
    )

    db.add_all(
        [
            FeaturedProject(
                num_label="01",
                title="ML Model Benchmarking",
                subtitle="Classification & Regression Case Study",
                overview=(
                    "A comparison of five machine learning algorithms on the Obesity Classification "
                    "and LungCap datasets."
                ),
                tech_stack=[
                    "Python",
                    "Scikit-learn",
                    "KNN",
                    "SVM",
                    "Decision Tree",
                    "Random Forest",
                    "Gradient Boosting",
                ],
                methodology=(
                    "Benchmarked KNN, SVM, Decision Tree, Random Forest and Gradient Boosting, "
                    "evaluating with Accuracy, F1 Score and ROC-AUC for classification, and RMSE "
                    "and R² for regression."
                ),
                result="SVM achieved the best classification accuracy, at 95%.",
                github_url="https://github.com/SibinZion07",
                demo_url="",
                views_count=0,
                sort_order=1,
            ),
            FeaturedProject(
                num_label="02",
                title="Dairy Procurement Management System",
                subtitle="Relational Database Design",
                overview="A database for managing a dairy procurement workflow.",
                tech_stack=["MySQL", "SQL", "Database Design", "Normalisation"],
                methodology=(
                    "Modelled suppliers, inventory and transactions as entities in a normalised "
                    "relational schema, with structured queries for data retrieval and management."
                ),
                result="A normalised database that supports retrieval and management of procurement data.",
                github_url="https://github.com/SibinZion07",
                demo_url="",
                views_count=0,
                sort_order=2,
            ),
            FeaturedProject(
                num_label="03",
                title="Disability in Academia",
                subtitle="NLP & MCDM · Ongoing",
                overview="A study of disability-related academic challenges using Reddit comments.",
                tech_stack=["Python", "NLP", "Sentiment Analysis", "Topic Modelling", "TOPSIS"],
                methodology=(
                    "Preprocessing with tokenisation, cleaning and feature extraction, followed by "
                    "sentiment analysis and topic modelling. A TOPSIS-based multi-criteria framework "
                    "is being integrated to rank the challenges."
                ),
                result="Work in progress: ranking and evaluation of the challenges is currently being built.",
                github_url="",
                demo_url="",
                views_count=0,
                sort_order=3,
            ),
        ]
    )

    db.add_all(
        [
            SkillCategory(
                category="Programming",
                skills=["Python", "SQL", "R", "JavaScript", "HTML", "CSS", "C++ (Basics)"],
                sort_order=1,
            ),
            SkillCategory(
                category="ML & Data Science",
                skills=[
                    "Pandas",
                    "NumPy",
                    "Scikit-learn",
                    "Machine Learning",
                    "NLP",
                    "Statistical Modelling",
                    "EDA",
                ],
                sort_order=2,
            ),
            SkillCategory(
                category="Visualisation & BI",
                skills=["Power BI", "Tableau", "Matplotlib", "Seaborn"],
                sort_order=3,
            ),
            SkillCategory(
                category="Tools & Platforms",
                skills=["Figma", "React", "Node.js", "VS Code", "Kaggle", "Excel", "MongoDB", "MySQL"],
                sort_order=4,
            ),
            SkillCategory(
                category="Soft Skills",
                skills=["Problem Solving", "Creative Thinking", "Leadership", "Time Management"],
                sort_order=5,
            ),
        ]
    )

    db.add_all(
        [
            InternshipItem(
                year="2024",
                role="Data Analytics Summer Intern",
                organization="Coimbatore Institute of Technology · Aug 2024",
                bullets=[],
                sort_order=1,
            ),
            InternshipItem(
                year="2025",
                role="Trainee: UI/UX, Full Stack & Data Analytics",
                organization="Maiyyam Foundation · Jan – Jun 2025",
                bullets=[
                    "Designed and replicated industry-standard UI interfaces in Figma",
                    "Developed interactive dashboards in Power BI",
                    "Built full-stack web applications with React, Node.js and MongoDB",
                ],
                sort_order=2,
            ),
            InternshipItem(
                year="2025",
                role="Virtual Job Simulation",
                organization="Deloitte (Forage) · Jun – Jul 2025",
                bullets=[
                    "Analysed JSON telemetry datasets from manufacturing units to identify "
                    "high-risk machines and locations contributing to operational failures"
                ],
                sort_order=3,
            ),
            InternshipItem(
                year="2025",
                role="Virtual Job Simulation",
                organization="Tata iQ (Forage) · Jun – Jul 2025",
                bullets=[
                    "Performed EDA on financial delinquency datasets, delivering data-driven "
                    "insights and ethical recommendations for risk assessment"
                ],
                sort_order=4,
            ),
        ]
    )

    db.add_all(
        [
            CertificationItem(
                title="Data Analytics Summer Intern",
                issuer="Coimbatore Institute of Technology",
                issued_date="Aug 2024",
                sort_order=1,
            ),
            CertificationItem(
                title="Basic Excel Skills",
                issuer="AVVP (CIR)",
                issued_date="Dec 2024",
                sort_order=2,
            ),
            CertificationItem(
                title="Traineeship: UI/UX, Full Stack, Data Analytics",
                issuer="Maiyyam Foundation",
                issued_date="Jun 2025",
                sort_order=3,
            ),
            CertificationItem(
                title="GenAI-Powered Data Analytics Simulation",
                issuer="Tata iQ via Forage",
                issued_date="Jul 2025",
                sort_order=4,
            ),
        ]
    )

    db.commit()
