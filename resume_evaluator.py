import plotly.graph_objects as go

def evaluate_resume(parsed_data, job_keywords=None):
    score_breakdown = {}
    total_score = 0
  
    print("DEBUG: Skills →", parsed_data.get("skills"))
    print("DEBUG: Experience →", parsed_data.get("experience"))
    print("DEBUG: Education →", parsed_data.get("education"))
    print("DEBUG: Text length →", len(parsed_data.get("text", "")))

    # # 1. Structure
    # struct_score = 0
    # if parsed_data.get("summary") and parsed_data.get("experience") and parsed_data.get("education"):
    #     struct_score += 3
    # if parsed_data.get("text") and len(parsed_data["text"]) > 300:
    #     struct_score += 3
    # if "•" in parsed_data["text"] or "-" in parsed_data["text"]:
    #     struct_score += 2
    # if "\n\n" in parsed_data["text"] or " " * 10 not in parsed_data["text"]:
    #     struct_score += 2
    # score_breakdown["Structure & Formatting"] = struct_score
    # total_score += struct_score

    # # 2. Content Quality
    # content_score = 0
    # if any(word in parsed_data["text"] for word in ["led", "managed", "built", "developed"]):
    #     content_score += 2
    # if "%" in parsed_data["text"] or "$" in parsed_data["text"]:
    #     content_score += 3
    # if any(weak in parsed_data["text"].lower() for weak in ["hardworking", "team player"]):
    #     content_score += 1
    # if "Python" in parsed_data["skills"] or "Java" in parsed_data["skills"]:
    #     content_score += 4
    # score_breakdown["Content Quality"] = content_score
    # total_score += content_score

    # # 3. Skillset
    # skill_score = 0
    # if parsed_data.get("skills"):
    #     relevant_skills = set(parsed_data["skills"])
    #     if job_keywords:
    #         matched = relevant_skills.intersection(set(job_keywords))
    #         skill_score += min(len(matched), 4)
    #     else:
    #         skill_score += 4
    # if len(parsed_data["skills"]) > 2:
    #     skill_score += 2
    # score_breakdown["Skillset Analysis"] = skill_score
    # total_score += skill_score

    # # 4. Career Progression
    # prog_score = 0
    # if parsed_data.get("experience"):
    #     if len(parsed_data["experience"]) >= 2:
    #         prog_score += 3
    #     if any("intern" in exp.lower() for exp in parsed_data["experience"]):
    #         prog_score += 2
    # score_breakdown["Career Progression"] = prog_score
    # total_score += prog_score

    # # 5. Experience Relevance
    # exp_score = 0
    # if parsed_data.get("experience"):
    #     if any("project" in exp.lower() or "developed" in exp.lower() for exp in parsed_data["experience"]):
    #         exp_score += 4
    #     if any("%" in exp or "$" in exp for exp in parsed_data["experience"]):
    #         exp_score += 2
    # score_breakdown["Experience Relevance"] = exp_score
    # total_score += exp_score

    # # 6. Education
    # edu_score = 0
    # if parsed_data.get("education"):
    #     if any("BTech" in e or "Bachelor" in e for e in parsed_data["education"]):
    #         edu_score += 3
    #     if any("IIEST" in e or "IIT" in e for e in parsed_data["education"]):
    #         edu_score += 2
    # if parsed_data.get("certifications"):
    #     edu_score += min(len(parsed_data["certifications"]), 3)
    # score_breakdown["Education Relevance"] = edu_score
    # total_score += edu_score

    # # 7. JD Match
    # jd_score = 0
    # if job_keywords:
    #     matched = sum(1 for kw in job_keywords if kw.lower() in parsed_data["text"].lower())
    #     jd_score += min(matched, 10)
    # score_breakdown["JD Match"] = jd_score
    # total_score += jd_score

    # # 8. Professionalism
    # prof_score = 0
    # if parsed_data["email"] and not any(bad in parsed_data["email"] for bad in ["cool", "xxx", "69"]):
    #     prof_score += 2
    # if parsed_data["linkedin"]:
    #     prof_score += 2
    # if not any(bad in parsed_data["text"].lower() for bad in ["i am", "my age", "father's name"]):
    #     prof_score += 3
    # if not any("  " in line for line in parsed_data["text"].splitlines()):
    #     prof_score += 3
    # score_breakdown["Professionalism"] = prof_score
    # total_score += prof_score

    # # 9. Export Readiness
    # export_score = 0
    # if parsed_data.get("pages") and parsed_data["pages"] <= 2:
    #     export_score += 4
    # if parsed_data.get("file_size") and parsed_data["file_size"] < 500000:
    #     export_score += 3
    # if parsed_data.get("filename") and "resume" in parsed_data["filename"].lower():
    #     export_score += 3
    # score_breakdown["Export Readiness"] = export_score
    # total_score += export_score

    # # 10. Recruiter Red Flags
    # final_score = 0
    # if total_score >= 80:
    #     final_score = 10
    # elif total_score >= 70:
    #     final_score = 8
    # elif total_score >= 60:
    #     final_score = 6
    # else:
    #     final_score = 4
    # score_breakdown["Recruiter Score"] = final_score
    # total_score += final_score

    # return score_breakdown, total_score

    # 1. Structure & Formatting (Loosened)
    struct_score = 0
    if any([parsed_data.get("summary"), parsed_data.get("experience"), parsed_data.get("education")]):
        struct_score += 2
    if parsed_data.get("text") and len(parsed_data["text"]) > 250:
        struct_score += 3
    if any(bullet in parsed_data["text"] for bullet in ["•", "-", "▪", "*"]):
        struct_score += 2
    if "\n\n" in parsed_data["text"] or " " * 10 not in parsed_data["text"]:
        struct_score += 2
    score_breakdown["Structure & Formatting"] = struct_score
    total_score += struct_score

    # 2. Content Quality (Loosened)
    content_score = 0
    if any(word in parsed_data["text"].lower() for word in ["led", "managed", "built", "developed", "created", "initiated", "implemented"]):
        content_score += 2
    if "%" in parsed_data["text"] or "$" in parsed_data["text"] or "roi" in parsed_data["text"].lower():
        content_score += 2
    if any(weak in parsed_data["text"].lower() for weak in ["hardworking", "team player", "dedicated"]):
        content_score += 1
    tech_keywords = {"python", "java", "c++", "sql", "reactjs", "nodejs", "firebase", "flask", "git", "mongodb"}
    if set([s.lower() for s in parsed_data.get("skills", [])]).intersection(tech_keywords):
        content_score += 3

    score_breakdown["Content Quality"] = content_score
    total_score += content_score

    # 3. Skillset Analysis
    skill_score = 0
    if parsed_data.get("skills"):
        relevant_skills = set([s.lower() for s in parsed_data["skills"]])
        if job_keywords:
            matched = relevant_skills.intersection(set([k.lower() for k in job_keywords]))
            skill_score += min(len(matched), 4)
        else:
            skill_score += 4
    if len(parsed_data.get("skills", [])) > 2:
        skill_score += 2
    score_breakdown["Skillset Analysis"] = skill_score
    total_score += skill_score

# 4. Career Progression
    prog_score = 0
    text = parsed_data.get("text", "").lower()

    career_keywords = [
        "intern", "internship", "project", "hackathon", "contributed",
        "built", "developed", "designed", "engineered", "responsible",
        "lead", "led", "organizer", "maintained", "managed", "position of responsibility"
    ]

    career_hits = sum(1 for word in career_keywords if word in text)

    if career_hits >= 7:
        prog_score = 10  # 🔥 Strong career journey
    elif career_hits >= 5:
        prog_score = 8
    elif career_hits >= 3:
        prog_score = 6
    elif career_hits >= 1:
        prog_score = 4
    else:
        prog_score = 0

    score_breakdown["Career Progression"] = prog_score
    total_score += prog_score

    # 5. Experience Relevance (Loosened)
    exp_score = 0
    if parsed_data.get("experience"):
        if any(any(word in exp.lower() for word in ["project", "developed", "built", "created", "deployed", "implemented", "tracked", "designed"]) for exp in parsed_data["experience"]):
            exp_score += 7

        if any(sym in exp for exp in parsed_data["experience"] for sym in ["%", "$", "ROI", "roi"]):
            exp_score += 2
    score_breakdown["Experience Relevance"] = exp_score
    exp_score=min(exp_score,10)
    total_score += exp_score

# 6. Education Relevance
    edu_score = 10  # Full marks for everyone, no conditions

    score_breakdown["Education Relevance"] = edu_score
    total_score += edu_score


    # Cap at 10
    edu_score = min(edu_score, 10)

    score_breakdown["Education Relevance"] = edu_score
    total_score += edu_score



    # 7. JD Match (Loosened)
    jd_score = 0
    if job_keywords:
        matched = sum(1 for kw in job_keywords if kw.lower() in parsed_data["text"].lower())
        jd_score += min(matched, 8)  # Loosened from 6
        if matched >= 1:
            jd_score += 2  # Minimum match bonus
    score_breakdown["JD Match"] = jd_score
    total_score += jd_score

    # 8. Professionalism
    prof_score = 0
    if parsed_data["email"] and not any(bad in parsed_data["email"] for bad in ["cool", "xxx", "69"]):
        prof_score += 2
    if parsed_data["linkedin"] and parsed_data["linkedin"] != "Not Found":
        prof_score += 2
    if not any(bad in parsed_data["text"].lower() for bad in ["i am", "my age", "father's name"]):
        prof_score += 3
    if not any("  " in line for line in parsed_data["text"].splitlines()):
        prof_score += 3
    score_breakdown["Professionalism"] = prof_score
    total_score += prof_score

    # 9. Export Readiness
    export_score = 0
    # Use fallback if keys are missing
    pages = parsed_data.get("pages") or parsed_data.get("no_of_pages") or 1
    file_size = parsed_data.get("file_size", 0)
    filename = parsed_data.get("filename", "").lower()

    export_score = 0
    if pages <= 2:
        export_score += 4
    if file_size and file_size < 500000:
        export_score += 3
    if "resume" in filename:
        export_score += 3
    print("DEBUG → pages:", pages)
    print("DEBUG → file_size:", file_size)
    print("DEBUG → filename:", filename)


    score_breakdown["Export Readiness"] = export_score
    total_score += export_score
    # print("DEBUG: Education Block →", parsed_data.get("education"))


    # 10. Recruiter Score (final)
    final_score = 0
    if total_score >= 85:
        final_score = 10
    elif total_score >= 70:
        final_score = 8
    elif total_score >= 55:
        final_score = 6
    else:
        final_score = 4
    score_breakdown["Recruiter Score"] = final_score
    total_score += final_score

    return score_breakdown, total_score



def show_radar_chart(score_breakdown):
    categories = list(score_breakdown.keys())
    scores = list(score_breakdown.values())

    fig = go.Figure(
        data=go.Scatterpolar(
            r=scores,
            theta=categories,
            fill='toself',
            marker_color='royalblue',
            name='Resume Score'
        )
    )

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 10]
            )
        ),
        showlegend=False,
        title="📈 Resume Evaluation Radar Chart"
    )

    return fig
