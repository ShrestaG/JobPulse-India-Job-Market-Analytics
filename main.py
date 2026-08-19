import pandas as pd
import re

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

df = pd.read_csv("2026_job.csv")

print("Original shape:", df.shape)


# --------------------------------------------------
# 2. STANDARDIZE COLUMN NAMES
# --------------------------------------------------

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(" ", "_")
)


# --------------------------------------------------
# 3. EXTRACT EDUCATION FROM JOB DESCRIPTION
# --------------------------------------------------

def extract_education(text):

    if pd.isna(text):
        return "Not Specified"

    text = str(text).lower()

    # Check for common education requirements
    if re.search(r'\b(ph\.?d|doctorate)\b', text):
        return "PhD"

    elif re.search(r'\b(master|masters|m\.?tech|m\.?e|mca|mba|m\.sc|msc)\b', text):
        return "Postgraduate"

    elif re.search(r'\b(b\.?tech|b\.?e|bca|bba|b\.?sc|bsc|bachelor|bachelors)\b', text):
        return "Undergraduate"

    elif re.search(r'\b(diploma)\b', text):
        return "Diploma"

    elif re.search(r'\b(12th|intermediate|higher secondary)\b', text):
        return "12th"

    else:
        return "Not Specified"


df["education_required"] = df["job_description"].apply(extract_education)


# --------------------------------------------------
# 4. CREATE EXPERIENCE LEVEL
# --------------------------------------------------

def experience_level(row):

    min_exp = row["experience_min_yrs"]

    if pd.isna(min_exp):
        return "Not Specified"

    if min_exp == 0:
        return "Fresher"

    elif min_exp <= 2:
        return "Entry Level"

    elif min_exp <= 5:
        return "Mid Level"

    elif min_exp <= 10:
        return "Senior Level"

    else:
        return "Experienced"


df["experience_level"] = df.apply(experience_level, axis=1)


# --------------------------------------------------
# 5. SELECT ONLY RELEVANT COLUMNS
# --------------------------------------------------

selected_columns = [
    "company_name",
    "job_title",
    "role_category",
    "skills_required",
    "education_required",
    "primary_city",
    "salary_min_lpa",
    "salary_max_lpa",
    "salary_midpoint_lpa",
    "experience_min_yrs",
    "experience_max_yrs",
    "experience_level",
    "is_fresher_friendly",
    "work_mode"
]

df = df[selected_columns].copy()


# --------------------------------------------------
# 6. STANDARDIZE FINAL COLUMN NAMES
# --------------------------------------------------

df.rename(columns={
    "company_name": "company",
    "job_title": "job_title",
    "role_category": "role_category",
    "skills_required": "skills_required",
    "education_required": "education_required",
    "primary_city": "city",
    "salary_min_lpa": "salary_min_lpa",
    "salary_max_lpa": "salary_max_lpa",
    "salary_midpoint_lpa": "salary_midpoint_lpa",
    "experience_min_yrs": "experience_min_yrs",
    "experience_max_yrs": "experience_max_yrs",
    "experience_level": "experience_level",
    "is_fresher_friendly": "is_fresher_friendly",
    "work_mode": "work_mode"
}, inplace=True)


# --------------------------------------------------
# 7. CLEAN TEXT COLUMNS
# --------------------------------------------------

text_columns = [
    "company",
    "job_title",
    "role_category",
    "skills_required",
    "education_required",
    "city",
    "experience_level",
    "work_mode"
]

for col in text_columns:
    df[col] = (
        df[col]
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )


# --------------------------------------------------
# 8. CLEAN NUMERIC COLUMNS
# --------------------------------------------------

numeric_columns = [
    "salary_min_lpa",
    "salary_max_lpa",
    "salary_midpoint_lpa",
    "experience_min_yrs",
    "experience_max_yrs"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")


# --------------------------------------------------
# 9. STANDARDIZE FRESHER COLUMN
# --------------------------------------------------

df["is_fresher_friendly"] = (
    df["is_fresher_friendly"]
    .astype("string")
    .str.strip()
    .str.lower()
)

df["is_fresher_friendly"] = df["is_fresher_friendly"].replace({
    "true": "Yes",
    "false": "No",
    "1": "Yes",
    "0": "No",
    "yes": "Yes",
    "no": "No"
})


# --------------------------------------------------
# 10. REMOVE DUPLICATE JOB RECORDS
# --------------------------------------------------

df = df.drop_duplicates()


# --------------------------------------------------
# 11. CHECK MISSING VALUES
# --------------------------------------------------

print("\nMissing values:")
print(df.isnull().sum())


# --------------------------------------------------
# 12. FINAL DATASET INFORMATION
# --------------------------------------------------

print("\nFinal shape:", df.shape)

print("\nFinal columns:")
print(df.columns.tolist())

print("\nFirst 5 rows:")
print(df.head())


# --------------------------------------------------
# 13. SAVE CLEAN DATASET
# --------------------------------------------------

df.to_csv("cleaned_job_market.csv", index=False)

print("\nCleaned dataset saved as: cleaned_job_market.csv")



# ================================
# 1. BASIC DATASET OVERVIEW
# ================================

print("Dataset Shape:")
print(df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nData Types:")
print(df.dtypes)

print("\nMissing Values:")
print(df.isnull().sum())

print("\nDuplicate Rows:")
print(df.duplicated().sum())

print("\nFirst 5 Rows:")
print(df.head())


# ================================
# 2. NUMERICAL SUMMARY
# ================================

print(df.describe())



# ================================
# 3. CATEGORICAL SUMMARY
# ================================

categorical_columns = [
    "company",
    "job_title",
    "role_category",
    "education_required",
    "city",
    "experience_level",
    "is_fresher_friendly",
    "work_mode"
]

for col in categorical_columns:
    print(f"\n{'='*50}")
    print(f"{col.upper()}")
    print(df[col].value_counts().head(15))



# ============================================
# JOB MARKET EDA
# ============================================

# 1. TOP COMPANIES BY NUMBER OF JOBS
print("\n" + "=" * 60)
print("TOP 15 COMPANIES")
print("=" * 60)

top_companies = df["company"].value_counts().head(15)
print(top_companies)


# 2. TOP JOB TITLES
print("\n" + "=" * 60)
print("TOP 15 JOB TITLES")
print("=" * 60)

top_job_titles = df["job_title"].value_counts().head(15)
print(top_job_titles)


# 3. JOBS BY ROLE CATEGORY
print("\n" + "=" * 60)
print("JOBS BY ROLE CATEGORY")
print("=" * 60)

role_demand = df["role_category"].value_counts()
print(role_demand)


# 4. JOBS BY CITY
print("\n" + "=" * 60)
print("TOP 15 CITIES")
print("=" * 60)

city_demand = df["city"].value_counts().head(15)
print(city_demand)


# 5. EXPERIENCE LEVEL DISTRIBUTION
print("\n" + "=" * 60)
print("EXPERIENCE LEVEL")
print("=" * 60)

experience_distribution = df["experience_level"].value_counts()
print(experience_distribution)


# 6. FRESHER-FRIENDLY JOBS
print("\n" + "=" * 60)
print("FRESHER-FRIENDLY JOBS")
print("=" * 60)

fresher_jobs = df["is_fresher_friendly"].value_counts()
print(fresher_jobs)


# 7. WORK MODE
print("\n" + "=" * 60)
print("WORK MODE")
print("=" * 60)

work_mode_distribution = df["work_mode"].value_counts()
print(work_mode_distribution)


# 8. EDUCATION REQUIREMENT
print("\n" + "=" * 60)
print("EDUCATION REQUIREMENT")
print("=" * 60)

education_distribution = df["education_required"].value_counts()
print(education_distribution)


# 9. SALARY SUMMARY
print("\n" + "=" * 60)
print("SALARY SUMMARY")
print("=" * 60)

print(df[
    [
        "salary_min_lpa",
        "salary_max_lpa",
        "salary_midpoint_lpa"
    ]
].describe())


# 10. EXPERIENCE SUMMARY
print("\n" + "=" * 60)
print("EXPERIENCE SUMMARY")
print("=" * 60)

print(df[
    [
        "experience_min_yrs",
        "experience_max_yrs"
    ]
].describe())

