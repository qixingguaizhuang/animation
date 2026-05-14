from bs4 import BeautifulSoup, NavigableString
import re
import datetime

def clean_text(text):
    if not text: return ""
    # Remove excessive whitespace and tabs
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def parse_detail(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')

    def get_next_td_text(label):
        element = soup.find(lambda tag: tag.name in ['th', 'td'] and label == tag.get_text(strip=True))
        if element:
            next_td = element.find_next('td')
            if next_td:
                input_el = next_td.find(['input', 'textarea'])
                if input_el:
                    return clean_text(input_el.get('value') or input_el.get_text(strip=True))
                return clean_text(next_td.get_text(strip=True))
        return ""

    def get_section_content(header_text):
        # Look for headers in sDPTit2 class or similar
        header = soup.find(class_="sDPTit2", string=re.compile(header_text))
        if not header:
            header = soup.find(lambda tag: header_text in tag.get_text() and tag.name != 'body' and tag.get('class') and 'sDPTit' in tag.get('class'))
        if not header:
            header = soup.find(lambda tag: header_text in tag.get_text() and tag.name != 'body')

        if not header: return ""

        parts = []
        curr = header.next_sibling
        while curr:
            if curr.name:
                # Stop if we hit another section header
                classes = curr.get('class', [])
                if any(c in ['sDPTit2', 'searchDetailPartTit'] for c in (classes if isinstance(classes, list) else [classes])):
                    break
                parts.append(curr.get_text(strip=True, separator=' '))
            elif isinstance(curr, NavigableString):
                text = curr.strip()
                if text: parts.append(text)
            curr = curr.next_sibling
        return clean_text("\n".join(parts))

    data = {}
    data['registration_id'] = get_next_td_text("登记号")
    data['first_public_date'] = get_next_td_text("首次公示信息日期")
    data['project_update_time'] = data['first_public_date'] # Default

    data['trial_status'] = get_next_td_text("试验状态")
    data['applicant_contact_name'] = get_next_td_text("联系人姓名")

    # Try multiple ways to get applicant name as it's in an input usually
    app_name_input = soup.find('input', placeholder="", value=True)
    if not app_name_input:
        app_name_input = soup.find('input', value=re.compile(".+公司"))
    data['applicant_name'] = clean_text(app_name_input.get('value')) if app_name_input else ""

    data['drug_name'] = get_next_td_text("药物名称")
    data['drug_type'] = get_next_td_text("药物类型")
    data['record_id'] = get_next_td_text("备案号")
    data['indication'] = get_next_td_text("适应症")

    # Classification logic (Tumor vs Chronic)
    tumor_keywords = ['肿瘤', '癌', '瘤', '白血病', '淋巴瘤', '黑色素', '肉瘤', '淋巴结']
    data['indication_category'] = '肿瘤' if any(k in data['indication'] for k in tumor_keywords) else '慢病'

    data['professional_title'] = get_next_td_text("试验专业题目")
    data['common_title'] = get_next_td_text("试验通俗题目")
    data['protocol_id'] = get_next_td_text("试验方案编号")
    data['protocol_version'] = get_next_td_text("方案最新版本号")
    data['protocol_date'] = get_next_td_text("版本日期")
    data['is_combination_drug'] = get_next_td_text("方案是否为联合用药")

    data['contact_landline'] = get_next_td_text("联系人座机")
    data['contact_mobile'] = get_next_td_text("联系人手机号")
    data['contact_email'] = get_next_td_text("联系人Email")
    data['contact_address'] = get_next_td_text("联系人邮政地址")
    data['contact_zipcode'] = get_next_td_text("联系人邮编")

    data['trial_objective'] = get_section_content("1、试验目的")
    data['trial_category'] = get_next_td_text("试验分类")
    data['trial_phase'] = get_next_td_text("试验分期")
    data['design_type'] = get_next_td_text("设计类型")
    data['randomization'] = get_next_td_text("随机化")
    data['blinding'] = get_next_td_text("盲法")
    data['trial_scope'] = get_next_td_text("试验范围")

    data['inclusion_criteria'] = get_next_td_text("入选标准")
    data['exclusion_criteria'] = get_next_td_text("排除标准")

    # Experimental and Control drugs
    group_content = get_section_content("4、试验分组")
    data['experimental_drugs'] = ""
    data['control_drugs'] = ""
    if "对照药" in group_content:
        parts = group_content.split("对照药")
        data['experimental_drugs'] = clean_text(parts[0].replace("试验药", ""))
        data['control_drugs'] = clean_text(parts[1])
    else:
        data['experimental_drugs'] = clean_text(group_content)

    data['endpoints'] = get_section_content("终点指标")

    # Investigators
    # Finding the specific table for investigators
    inv_div = soup.find(string=re.compile("1、主要研究者信息"))
    if inv_div:
        inv_table = inv_div.find_next('table')
        if inv_table:
            data['pi_name'] = clean_text(inv_table.find(string=re.compile("姓名")).find_next('td').get_text()) if inv_table.find(string=re.compile("姓名")) else ""
            data['pi_degree'] = clean_text(inv_table.find(string=re.compile("学位")).find_next('td').get_text()) if inv_table.find(string=re.compile("学位")) else ""
            data['pi_title'] = clean_text(inv_table.find(string=re.compile("职称")).find_next('td').get_text()) if inv_table.find(string=re.compile("职称")) else ""
            data['pi_phone'] = clean_text(inv_table.find(string=re.compile("电话")).find_next('td').get_text()) if inv_table.find(string=re.compile("电话")) else ""
            data['pi_email'] = clean_text(inv_table.find(string=re.compile("Email")).find_next('td').get_text()) if inv_table.find(string=re.compile("Email")) else ""
            data['pi_address'] = clean_text(inv_table.find(string=re.compile("邮政地址")).find_next('td').get_text()) if inv_table.find(string=re.compile("邮政地址")) else ""
            data['pi_zipcode'] = clean_text(inv_table.find(string=re.compile("邮编")).find_next('td').get_text()) if inv_table.find(string=re.compile("邮编")) else ""
            data['pi_institution'] = clean_text(inv_table.find(string=re.compile("单位名称")).find_next('td').get_text()) if inv_table.find(string=re.compile("单位名称")) else ""

    if 'pi_name' not in data:
        data['pi_name'] = data['pi_degree'] = data['pi_title'] = data['pi_phone'] = ""
        data['pi_email'] = data['pi_address'] = data['pi_zipcode'] = data['pi_institution'] = ""

    data['institutions_info'] = get_section_content("2、各参加机构信息")
    data['target_enrollment'] = get_next_td_text("目标入组人数")
    data['enrolled_count'] = get_next_td_text("已入组人数")
    data['actual_total_enrolled'] = get_next_td_text("实际入组总人数")

    data['first_consent_date'] = get_next_td_text("第一例受试者签署知情同意书日期")
    data['first_enrollment_date'] = get_next_td_text("第一例受试者入组日期")
    data['completion_date'] = get_next_td_text("试验完成日期")

    data['last_scraped_at'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return data
