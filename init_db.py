import sqlite3

def init_db():
    conn = sqlite3.connect('clinical_trials.db')
    cursor = conn.cursor()

    # Create main table with all requested fields
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trials (
            registration_id TEXT PRIMARY KEY,
            project_update_time TEXT,
            trial_status TEXT,
            applicant_contact_name TEXT,
            first_public_date TEXT,
            applicant_name TEXT,
            drug_name TEXT,
            drug_type TEXT,
            record_id TEXT,
            indication TEXT,
            indication_category TEXT, -- Tumor or Chronic
            professional_title TEXT,
            common_title TEXT,
            protocol_id TEXT,
            protocol_version TEXT,
            protocol_date TEXT,
            is_combination_drug TEXT,
            contact_landline TEXT,
            contact_mobile TEXT,
            contact_email TEXT,
            contact_address TEXT,
            contact_zipcode TEXT,
            trial_objective TEXT,
            trial_category TEXT,
            trial_phase TEXT,
            design_type TEXT,
            randomization TEXT,
            blinding TEXT,
            trial_scope TEXT,
            inclusion_criteria TEXT,
            exclusion_criteria TEXT,
            experimental_drugs TEXT,
            control_drugs TEXT,
            endpoints TEXT,
            pi_name TEXT,
            pi_degree TEXT,
            pi_title TEXT,
            pi_phone TEXT,
            pi_email TEXT,
            pi_address TEXT,
            pi_zipcode TEXT,
            pi_institution TEXT,
            institutions_info TEXT,
            target_enrollment TEXT,
            enrolled_count TEXT,
            actual_total_enrolled TEXT,
            first_consent_date TEXT,
            first_enrollment_date TEXT,
            completion_date TEXT,
            last_scraped_at TEXT,
            is_new INTEGER DEFAULT 0
        )
    ''')

    conn.commit()
    conn.close()
    print("Database initialized with full schema.")

if __name__ == "__main__":
    init_db()
