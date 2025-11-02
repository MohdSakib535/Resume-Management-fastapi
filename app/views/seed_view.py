from typing import Dict, List
import random

from sqlalchemy.orm import Session
from faker import Faker

from app.database.models import User, Resume, Education, WorkExperience, Skill
from app.core.utils import Hash


fake = Faker()


SKILL_POOL = [
    "Python", "FastAPI", "Django", "Flask", "PostgreSQL", "MySQL", "Docker",
    "Kubernetes", "AWS", "GCP", "Azure", "Redis", "Kafka", "React", "Vue",
    "TypeScript", "Node.js", "CI/CD", "Microservices", "GraphQL", "RabbitMQ",
]


def _get_or_create_skill(db: Session, name: str) -> Skill:
    s = db.query(Skill).filter(Skill.name == name).first()
    if s:
        return s
    s = Skill(name=name)
    db.add(s)
    db.flush()
    return s


def seed_data_view(db: Session, count: int = 10) -> Dict[str, int]:
    created_users = 0
    created_resumes = 0

    for _ in range(count):
        # Create unique user
        username = fake.user_name() + str(fake.random_int(1000, 9999))
        email = fake.unique.email()
        password = Hash.bcrypt("password123")

        user = User(username=username, email=email, password=password)
        db.add(user)
        db.flush()
        created_users += 1

        # Create resume
        resume = Resume(
            full_name=fake.name(),
            email=email,
            phone=fake.msisdn()[0:10],
            linkedin_url=f"https://www.linkedin.com/in/{username}",
            user_id=user.id,
        )
        db.add(resume)
        db.flush()
        created_resumes += 1

        # Educations (1-2)
        for _ in range(random.randint(1, 2)):
            start = random.randint(2012, 2020)
            end = start + random.randint(1, 4)
            edu = Education(
                resume_id=resume.id,
                degree=random.choice(["B.Tech", "B.Sc", "M.Tech", "M.Sc", "MBA"]),
                institution=fake.company() + " University",
                year_start=start,
                year_end=end,
                description=fake.sentence(nb_words=8),
            )
            db.add(edu)

        # Experiences (1-3)
        for i in range(random.randint(1, 3)):
            start = random.randint(2018, 2023)
            end = None if i == 0 and random.random() < 0.4 else start + random.randint(0, 2)
            exp = WorkExperience(
                resume_id=resume.id,
                company=fake.company(),
                role=random.choice(["Software Engineer", "Backend Developer", "SRE", "DevOps Engineer", "Data Engineer"]),
                year_start=start,
                year_end=end,
                current=end is None,
                achievements=fake.sentence(nb_words=10),
            )
            db.add(exp)

        # Skills (3-6)
        skill_names = random.sample(SKILL_POOL, random.randint(3, 6))
        for name in skill_names:
            s = _get_or_create_skill(db, name)
            resume.skills.append(s)

    db.commit()

    return {"users": created_users, "resumes": created_resumes}

