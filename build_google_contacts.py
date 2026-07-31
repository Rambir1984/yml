import csv
import re

DOMAIN_MAP = {
    'natobotics.com': 'Natobotics',
    'gspann.com': 'GSPANN Technologies',
    'kasmoglobal.com': 'Kasmo Global',
    'netspend.com': 'Netspend',
    'creenosolutions.com': 'Creeno Solutions',
    'questhiring.com': 'Quest Hiring',
    'optum.com': 'Optum',
    'easternenterprise.com': 'Eastern Enterprise',
    'ust.com': 'UST Global',
    'newvision-software.com': 'New Vision Software',
    'sureminds.co.in': 'Sureminds',
    'ampletech.io': 'Ampletech',
    'dxc.com': 'DXC Technology',
    'hcltech.com': 'HCLTech',
    'globtier.in': 'Globtier',
    'flocareer.com': 'FloCareer',
    'mindtelglobal.com': 'Mindtel Global',
    'embitel.com': 'Embitel',
    'capgemini.com': 'Capgemini',
    'rvsiglobal.co.uk': 'RVSI Global',
    'straive.com': 'Straive',
    'ey.com': 'EY (Ernst & Young)',
    'in.ey.com': 'EY (Ernst & Young)',
    'tcs.com': 'TCS (Tata Consultancy Services)',
    'humancloud.co.in': 'HumanCloud',
    'infinite.com': 'Infinite Computer Solutions',
    'truminds.com': 'Truminds Software',
    'jobpoint.co.in': 'Jobpoint',
    'kpmg.com': 'KPMG',
    'itcinfotech.com': 'ITC Infotech',
    'valuelabs.com': 'ValueLabs',
    'taskstaffing.com': 'Task Staffing',
    'soliteck.com': 'Soliteck',
    'solvitek.com': 'Soliteck',
    'successbooster.com': 'Success Booster',
    'careernet.in': 'CareerNet',
    'vdartdigital.com': 'VDart Digital',
    'ltm.com': 'LTI Mindtree',
    'clingmultisolutions.org': 'Cling Multi Solutions',
    'neepanlok.com': 'Neepanlok',
    'matrixhrservices.com': 'Matrix HR Services',
    'artingdigital.com': 'Arting Digital',
    'systemskills.com': 'System Skills',
    'deqode.com': 'Deqode',
    'calance.com': 'Calance',
    'silverlinktechnologies.com': 'Silverlink Technologies',
    'cielhr.com': 'CIEL HR',
    'aloissolutions.com': 'Alois Solutions',
    'viyanconsulting.in': 'Viyan Consulting',
    'innoserv.co.in': 'Innoserv'
}

def clean_phone(phone_str):
    if not phone_str or phone_str.strip().upper() in ['NA', 'N/A', 'NONE', '..']:
        return []
    phones = []
    parts = re.split(r'[,&\n;]+', phone_str)
    for p in parts:
        p = p.strip()
        if not p or p.upper() in ['NA', 'N/A', 'NONE', '..']:
            continue
        if 'E+' in p.upper():
            continue
        raw_digits = re.sub(r'[^\d]', '', p)
        if len(raw_digits) >= 10:
            if len(raw_digits) == 11 and raw_digits.startswith('0'):
                raw_digits = raw_digits[1:]
            if len(raw_digits) == 10:
                formatted = "+91 " + raw_digits
            elif len(raw_digits) == 12 and raw_digits.startswith('91'):
                formatted = "+91 " + raw_digits[2:]
            else:
                formatted = p
            phones.append(formatted)
    return phones

def clean_email(email_str):
    if not email_str or email_str.strip().upper() in ['NA', 'N/A', '..']:
        return []
    if email_str.startswith('http'):
        return []
    emails = []
    parts = re.split(r'[,;\s]+', email_str)
    for p in parts:
        p = p.strip('<> ').rstrip('.')
        if '@' in p:
            emails.append(p)
    return emails

def get_company(name, emails):
    for em in emails:
        domain = em.split('@')[-1].lower()
        if domain in DOMAIN_MAP:
            return DOMAIN_MAP[domain]
        elif domain not in ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com']:
            base = domain.split('.')[0]
            return base.replace('-', ' ').title()
            
    if 'TVK technologies' in name:
        return 'TVK Technologies'
    elif 'carrernet' in name.lower():
        return 'CareerNet'
    return ""

def parse_name(raw_name):
    clean = re.sub(r'^(DevOps\s+HR\s+(hr\s+)?|HR\s+)', '', raw_name, flags=re.IGNORECASE).strip()
    if not clean:
        clean = raw_name
    parts = clean.split()
    given = parts[0] if parts else clean
    family = " ".join(parts[1:]) if len(parts) > 1 else ""
    full_name = f"DevOps HR - {clean}"
    return given, family, full_name

with open('HR_Recruiters Details  - Sheet1.csv', mode='r', encoding='utf-8') as f:
    reader = csv.reader(f)
    rows = list(reader)

contacts = []

for idx, r in enumerate(rows[1:], 1):
    raw_name = r[0].strip() if len(r) > 0 else ""
    if not raw_name:
        continue
        
    raw_phone1 = r[1].strip() if len(r) > 1 else ""
    raw_email = r[2].strip() if len(r) > 2 else ""
    
    phones = clean_phone(raw_phone1)
    
    for extra in r[3:]:
        extra_p = extra.strip()
        if extra_p and extra_p.upper() not in ['NA', 'N/A', 'CONTACT 2']:
            extra_phones = clean_phone(extra_p)
            for ep in extra_phones:
                if ep not in phones:
                    phones.append(ep)
                    
    emails = clean_email(raw_email)
    company = get_company(raw_name, emails)
    given_name, family_name, full_name = parse_name(raw_name)
    
    contacts.append({
        'raw_name': raw_name,
        'name': full_name,
        'given_name': given_name,
        'family_name': family_name,
        'company': company,
        'title': 'DevOps HR Recruiter',
        'phones': phones,
        'emails': emails
    })

# Write Google Contacts CSV
csv_headers = [
    'Name', 'Given Name', 'Family Name', 'Group Membership', 'Notes',
    'E-mail 1 - Type', 'E-mail 1 - Value',
    'E-mail 2 - Type', 'E-mail 2 - Value',
    'Phone 1 - Type', 'Phone 1 - Value',
    'Phone 2 - Type', 'Phone 2 - Value',
    'Organization 1 - Type', 'Organization 1 - Name', 'Organization 1 - Title'
]

csv_filepath = 'google_contacts_import.csv'
with open(csv_filepath, mode='w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(csv_headers)
    
    for c in contacts:
        email1 = c['emails'][0] if len(c['emails']) > 0 else ""
        email2 = c['emails'][1] if len(c['emails']) > 1 else ""
        phone1 = c['phones'][0] if len(c['phones']) > 0 else ""
        phone2 = c['phones'][1] if len(c['phones']) > 1 else ""
        
        writer.writerow([
            c['name'], c['given_name'], c['family_name'], '* myContacts', 'Imported for anil980675a@gmail.com',
            'Work' if email1 else '', email1,
            'Work' if email2 else '', email2,
            'Mobile' if phone1 else '', phone1,
            'Mobile' if phone2 else '', phone2,
            'Work' if c['company'] else '', c['company'], c['title']
        ])

# Write vCard (.vcf) file
vcf_filepath = 'google_contacts_import.vcf'
with open(vcf_filepath, mode='w', encoding='utf-8') as f:
    for c in contacts:
        f.write("BEGIN:VCARD\n")
        f.write("VERSION:3.0\n")
        f.write(f"FN:{c['name']}\n")
        f.write(f"N:{c['family_name']};{c['given_name']};;;\n")
        if c['company']:
            f.write(f"ORG:{c['company']}\n")
        f.write(f"TITLE:{c['title']}\n")
        f.write("NOTE:Imported for anil980675a@gmail.com\n")
        for em in c['emails']:
            f.write(f"EMAIL;TYPE=INTERNET,WORK:{em}\n")
        for ph in c['phones']:
            f.write(f"TEL;TYPE=CELL:{ph}\n")
        f.write("END:VCARD\n\n")

print(f"Successfully processed {len(contacts)} contacts into {csv_filepath} and {vcf_filepath}.")
