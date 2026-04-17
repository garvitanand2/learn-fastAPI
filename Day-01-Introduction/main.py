from fastapi import FastAPI
from pydantic import BaseModel


app = FastAPI(
    title="Day 01 - FastAPI Introduction",
    description="A minimal FastAPI app that acts like the first layer of a GenAI backend.",
    version="1.0.0",
)


class CourseStatus(BaseModel):
    course: str
    focus_area: str
    day: int
    ready: bool


@app.get("/")
async def root() -> dict[str, str]:
    return {
        "message": "Welcome to FastAPI GenAI Mastery.",
        "next_step": "Open /docs to inspect the generated API documentation.",
    }


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/status", response_model=CourseStatus)
async def status() -> CourseStatus:
    # Returning a model here shows why typed responses are useful for clients.
    return CourseStatus(
        course="FastAPI GenAI Mastery",
        focus_area="Backend foundations for AI applications",
        day=1,
        ready=True,
    )


# Assignment solution: Create a new endpoint that returns a profile of the learner, including their name, role goal, and learning deadline. Use a Pydantic model to define the response schema for this endpoint.
class LearnerProfile(BaseModel):
    name: str
    role_goal: str
    learning_deadline: str  

@app.get("/profile", response_model=LearnerProfile)
async def get_profile() -> LearnerProfile:
    return LearnerProfile(
        name="Garvit Anand",
        role_goal="Lead GenAI Engineer",
        learning_deadline="2024-12-31"
    )
@app.get("/skills")
async def get_skills() -> dict[str, list[str]]:
    return {
        "skills": [
            "GenAI Fundamentals",
            "FastAPI Development",
            "Python Programming",
            "API Design",
            "Machine Learning Basics",
            "Data Handling and Preprocessing",
            "Model Deployment",
            "Cloud Services for AI",
            "Version Control with Git",
            "Testing and Debugging",
            "LLM Integration",
        ]
    }

@app.get("/motivation")
async def get_motivation() -> dict[str, str]:
    return {
        "motivation": "FastAPI is a modern, fast (high-performance) web framework for building APIs with Python 3.7+ based on standard Python type hints. It allows for quick development and easy maintenance of APIs, making it ideal for GenAI products that require rapid iteration and scalability."
    }
