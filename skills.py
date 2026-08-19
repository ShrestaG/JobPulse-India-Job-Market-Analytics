import pandas as pd
import re
from rapidfuzz import process, fuzz

# ============================================================
# STEP 1: LOAD DATA
# ============================================================

df = pd.read_csv("cleaned_job_market.csv")

# Keep only skills_required
skills_df = df[['skills_required']].copy()


# ============================================================
# STEP 2: BASIC CLEANING
# ============================================================

skills_df['skills_required'] = (
    skills_df['skills_required']
    .fillna('')
    .astype(str)
    .str.upper()
    .str.strip()
)


# ============================================================
# STEP 3: SPLIT COMMA-SEPARATED SKILLS
# ============================================================

skills_exploded = (
    skills_df['skills_required']
    .str.split(',')
    .explode()
    .str.strip()
    .reset_index(drop=True)
    .to_frame(name='skill')
)


# ============================================================
# STEP 4: CLEAN INDIVIDUAL SKILL NAMES
# ============================================================

def clean_skill(skill):

    skill = str(skill).upper().strip()

    # Remove extra spaces
    skill = re.sub(r'\s+', ' ', skill)

    # Remove spaces around special characters
    skill = skill.replace('AI / ML', 'AI/ML')
    skill = skill.replace('AI /ML', 'AI/ML')
    skill = skill.replace('AI/ ML', 'AI/ML')

    return skill.strip()


skills_exploded['skill'] = skills_exploded['skill'].apply(clean_skill)


# ============================================================
# STEP 5: CANONICAL SKILL DICTIONARY
# ============================================================

canonical_skills = {

    # ---------------- GENERIC ANALYTICS TERMS ----------------

"ANALYTICS": [
    "ANALYTICS",
    "ANALYTICAL",
    "ANALYSIS",
    "DATA ANALYTICS",
    "DATA ANALYSIS",
    "BUSINESS ANALYTICS",
    "BUSINESS ANALYSIS",
    "ANALYTICAL SKILLS",
    "DATA ANALYST",
    "DATA ANALYSIS SKILLS"
],
    # ---------------- AI / ML ----------------

    "AI/ML": [
        "AI/ML",
        "AI ML",
        "AIML",
        "AI-ML",
        "AI & ML",
        "AI AND ML",
        "AI & MACHINE LEARNING",
        "AI AND MACHINE LEARNING",
        "ARTIFICIAL INTELLIGENCE",
        "ARTIFICIAL INTELLIGENCE AND MACHINE LEARNING",
        "ARTIFICIAL INTELLIGENCE & MACHINE LEARNING",
        "MACHINE LEARNING",
        "ML"
    ],


    # ---------------- POWER BI ----------------

    "POWER BI": [
        "POWER BI",
        "POWERBI",
        "POWER-BI",
        "MS POWER BI",
        "MICROSOFT POWER BI"
    ],


    # ---------------- PYTHON ----------------

    "PYTHON": [
        "PYTHON",
        "PYTHON3",
        "PYTHON 3",
        "PYTHON PROGRAMMING",
        "PYTHON SCRIPTING"
    ],


    # ---------------- SQL ----------------

    "SQL": [
        "SQL",
        "MYSQL",
        "MY SQL",
        "MS SQL",
        "SQL SERVER",
        "MICROSOFT SQL SERVER",
        "T-SQL",
        "T SQL"
    ],


    # ---------------- EXCEL ----------------

    "EXCEL": [
        "EXCEL",
        "MS EXCEL",
        "MICROSOFT EXCEL",
        "ADVANCED EXCEL",
        "MS OFFICE EXCEL"
    ],


    # ---------------- TABLEAU ----------------

    "TABLEAU": [
        "TABLEAU",
        "TABLEAU BI",
        "TABLEAU DESKTOP"
    ],


    # ---------------- PANDAS ----------------

    "PANDAS": [
        "PANDAS",
        "PYTHON PANDAS"
    ],


    # ---------------- NUMPY ----------------

    "NUMPY": [
        "NUMPY",
        "NUM PY"
    ],


    # ---------------- JAVA ----------------

    "JAVA": [
        "JAVA",
        "JAVA PROGRAMMING",
        "CORE JAVA",
        "JAVA 8",
        "JAVA 11",
        "JAVA 17"
    ],


    # ---------------- C# ----------------

    "C#": [
        "C#",
        "C SHARP",
        "CSHARP",
        "C-SHARP"
    ],


    # ---------------- C++ ----------------

    "C++": [
        "C++",
        "CPP",
        "C PLUS PLUS",
        "C-PLUS-PLUS"
    ],


    # ---------------- JAVASCRIPT ----------------

    "JAVASCRIPT": [
        "JAVASCRIPT",
        "JAVA SCRIPT",
        "JS",
        "ECMASCRIPT"
    ],


    # ---------------- HTML ----------------

    "HTML": [
        "HTML",
        "HTML5",
        "HTML 5"
    ],


    # ---------------- CSS ----------------

    "CSS": [
        "CSS",
        "CSS3",
        "CSS 3"
    ],


    # ---------------- REACT ----------------

    "REACT": [
        "REACT",
        "REACTJS",
        "REACT JS",
        "REACT.JS"
    ],


    # ---------------- NODE.JS ----------------

    "NODE.JS": [
        "NODE",
        "NODEJS",
        "NODE JS",
        "NODE.JS"
    ],


    # ---------------- GIT ----------------

    "GIT": [
        "GIT",
        "GITHUB",
        "GIT HUB",
        "GITLAB"
    ],


    # ---------------- AWS ----------------

    "AWS": [
        "AWS",
        "AMAZON WEB SERVICES",
        "AMAZON AWS"
    ],


    # ---------------- AZURE ----------------

    "AZURE": [
        "AZURE",
        "MICROSOFT AZURE",
        "MS AZURE"
    ],


    # ---------------- MACHINE LEARNING ----------------

    "MACHINE LEARNING": [
        "MACHINE LEARNING",
        "MACHINE-LEARNING",
        "ML"
    ],


    # ---------------- DEEP LEARNING ----------------

    "DEEP LEARNING": [
        "DEEP LEARNING",
        "DEEP-LEARNING",
        "DL"
    ],


    # ---------------- NLP ----------------

    "NLP": [
        "NLP",
        "NATURAL LANGUAGE PROCESSING",
        "NATURAL-LANGUAGE PROCESSING"
    ],


    # ---------------- DAX ----------------

    "DAX": [
        "DAX",
        "DATA ANALYSIS EXPRESSIONS"
    ]
}


# ============================================================
# STEP 6: BUILD LOOKUP DICTIONARY
# ============================================================

lookup = {}

for canonical, variants in canonical_skills.items():

    for variant in variants:

        cleaned_variant = clean_skill(variant)

        lookup[cleaned_variant] = canonical


# ============================================================
# STEP 7: EXACT STANDARDIZATION
# ============================================================

skills_exploded['standard_skill'] = (
    skills_exploded['skill']
    .map(lookup)
    .fillna(skills_exploded['skill'])
)


# ============================================================
# STEP 8: FUZZY MATCHING FOR TYPOS
# ============================================================

canonical_choices = list(canonical_skills.keys())


def fuzzy_match(skill):

    # Don't fuzzy-match empty values
    if not skill or skill == 'NAN':
        return None

    # Already standardized
    if skill in canonical_choices:
        return skill

    # Find closest canonical skill
    result = process.extractOne(
        skill,
        canonical_choices,
        scorer=fuzz.token_sort_ratio
    )

    if result:

        match = result[0]
        score = result[1]

        # Only accept strong matches
        if score >= 90:
            return match

    # Keep original if no strong match
    return skill


skills_exploded['standard_skill'] = (
    skills_exploded['standard_skill']
    .apply(fuzzy_match)
)


# ============================================================
# STEP 9: REMOVE EMPTY SKILLS
# ============================================================

skills_exploded = skills_exploded[
    skills_exploded['standard_skill'].notna()
]

skills_exploded = skills_exploded[
    skills_exploded['standard_skill'].str.strip() != ''
]


# ============================================================
# STEP 10: COUNT SKILL DEMAND
# ============================================================

skill_summary = (
    skills_exploded['standard_skill']
    .value_counts()
    .reset_index()
)

skill_summary.columns = ['skill', 'count']

# Remove generic terms that are not specific technical skills
generic_terms = [
    "ANALYTICS",
    "ANALYTICAL",
    "ANALYSIS",
    "DATA",
    "COMPUTER SCIENCE"
]

skill_summary = skill_summary[
    ~skill_summary['skill'].isin(generic_terms)
]

# ============================================================
# STEP 11: SORT BY HIGHEST DEMAND
# ============================================================

skill_summary = skill_summary.sort_values(
    by='count',
    ascending=False
)


# ============================================================
# STEP 12: SAVE CLEANED SKILLS
# ============================================================

skills_exploded.to_csv(
    "standardized_skills.csv",
    index=False
)


# ============================================================
# STEP 13: SAVE SKILL SUMMARY
# ============================================================

skill_summary.to_csv(
    "skills_summary.csv",
    index=False
)


# ============================================================
# STEP 14: DISPLAY TOP 30 SKILLS
# ============================================================

print("\n==========================================")
print("TOP 30 MOST IN-DEMAND SKILLS")
print("==========================================\n")

print(skill_summary.head(30).to_string(index=False))


print("\n==========================================")
print("FILES CREATED")
print("==========================================")

print("✅ standardized_skills.csv")
print("✅ skills_summary.csv")