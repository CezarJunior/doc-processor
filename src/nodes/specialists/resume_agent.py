from __future__ import annotations

from src.graph.state import DocumentState


class ResumeAgent:
    """Specialist agent for resume/CV documents."""

    def run(self, state: DocumentState) -> dict:
        entities: dict = state.get("entities", {})

        name = entities.get("name") or "Unknown Candidate"
        email = entities.get("email") or "Not provided"
        phone = entities.get("phone") or "Not provided"
        location = entities.get("location") or "Not specified"
        skills = entities.get("skills") or []
        experience_years = entities.get("experience_years") or 0
        education = entities.get("education") or "Not specified"
        languages = entities.get("languages") or []

        # Format skills
        if isinstance(skills, list):
            skills_str = ", ".join(skills[:12]) if skills else "Not specified"
            skill_count = len(skills)
        else:
            skills_str = str(skills)
            skill_count = 1

        # Format languages
        if isinstance(languages, list):
            languages_str = ", ".join(languages) if languages else "Not specified"
        else:
            languages_str = str(languages) if languages else "Not specified"

        # Fit score calculation (simple heuristic)
        score = 0
        if experience_years:
            try:
                yrs = float(experience_years)
                score += min(4, int(yrs / 2))  # up to 4 pts for experience
            except (ValueError, TypeError):
                pass
        if skill_count >= 5:
            score += 2
        elif skill_count >= 2:
            score += 1
        if education and education != "Not specified":
            score += 2
        if languages and languages_str != "Not specified":
            score += 1
        if email != "Not provided":
            score += 1
        score = min(score, 10)

        # Strengths and gaps
        strengths: list[str] = []
        gaps: list[str] = []

        try:
            yrs = float(experience_years) if experience_years else 0
        except (ValueError, TypeError):
            yrs = 0

        if yrs >= 5:
            strengths.append(f"Strong experience ({yrs} years)")
        elif yrs >= 2:
            strengths.append(f"Solid experience ({yrs} years)")
        else:
            gaps.append("Limited professional experience")

        if skill_count >= 5:
            strengths.append(f"Broad skill set ({skill_count} skills)")
        else:
            gaps.append("Skill set could be broader")

        if education and education != "Not specified":
            strengths.append(f"Formal education: {education}")
        else:
            gaps.append("Education background not clear")

        is_multilingual = (
            isinstance(languages, list)
            and len(languages) > 1
            and languages_str != "Not specified"
        )
        if is_multilingual:
            strengths.append(f"Multilingual: {languages_str}")

        if not strengths:
            strengths.append("Profile present in document")
        if not gaps:
            gaps.append("No major gaps identified")

        strengths_md = "\n".join(f"- {s}" for s in strengths)
        gaps_md = "\n".join(f"- {g}" for g in gaps)

        output = f"""## Resume Analysis

**Candidate:** {name}
**Contact:** {email} | {phone}
**Location:** {location}
**Experience:** {experience_years} years
**Languages:** {languages_str}

**Top Skills:** {skills_str}

**Education:** {education}

**Fit Score:** {score}/10

**Strengths:**
{strengths_md}

**Gaps:**
{gaps_md}"""

        return {
            "specialist_output": output,
            "trace": [
                f"[ResumeAgent] Candidate: {name} | Experience: {experience_years}y | "
                f"Skills: {skill_count} | Fit score: {score}/10"
            ],
        }
