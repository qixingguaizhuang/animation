import sqlite3
import datetime

def generate_daily_report():
    conn = sqlite3.connect('clinical_trials.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Get new trials marked as is_new=1
    cursor.execute("SELECT * FROM trials WHERE is_new = 1")
    new_trials = cursor.fetchall()

    # Get all trials for the database summary
    cursor.execute("SELECT COUNT(*) FROM trials")
    total_trials = cursor.fetchone()[0]

    report_date = datetime.date.today().strftime("%Y-%m-%d")
    report_content = f"# 药物临床试验登记日报 ({report_date})\n\n"
    report_content += f"**今日新增公示项目数**: {len(new_trials)}\n"
    report_content += f"**数据库总项目数**: {total_trials}\n\n"

    if new_trials:
        report_content += "## 新增项目详情\n\n"
        for trial in new_trials:
            report_content += f"### [{trial['registration_id']}] {trial['drug_name']} - {trial['indication']}\n"
            report_content += f"- **试验状态**: {trial['trial_status']}\n"
            report_content += f"- **首次公示日期**: {trial['first_public_date']}\n"
            report_content += f"- **申请人**: {trial['applicant_name']}\n"
            report_content += f"- **适应症分类**: {trial['indication_category']}\n"
            report_content += f"- **试验分期**: {trial['trial_phase']}\n"
            report_content += f"- **联系人**: {trial['applicant_contact_name']} ({trial['contact_email']})\n"
            report_content += f"- **主要研究者**: {trial['pi_name']} ({trial['pi_institution']})\n"
            report_content += f"- **目标入组人数**: {trial['target_enrollment']}\n"
            report_content += "\n---\n"

        # Reset is_new flag after reporting
        cursor.execute("UPDATE trials SET is_new = 0 WHERE is_new = 1")
        conn.commit()
    else:
        report_content += "今日无新增公示项目。\n"

    conn.close()

    filename = f"report_{report_date}.md"
    with open(filename, "w", encoding='utf-8') as f:
        f.write(report_content)

    print(f"Report generated: {filename}")
    return filename

if __name__ == "__main__":
    generate_daily_report()
