"""Sample text used by "manage.py setup_site" and "manage.py seed_demo".

Rules for this file: describe care in general terms only. No invented doctors,
credentials, statistics, results or patient quotes. Kannada text must be checked
by a fluent reviewer before launch.
"""

# (kind, slug, menu group, in menu, English, Kannada). Text: title, intro.
SECTIONS = [
    ("pages.StandardPage", "about", "about", True,
     ("About the Hospital", "VGSDC provides gynaecology, maternity and women's healthcare."),
     ("ಆಸ್ಪತ್ರೆಯ ಬಗ್ಗೆ", "VGSDC ಸ್ತ್ರೀರೋಗ, ಹೆರಿಗೆ ಮತ್ತು ಮಹಿಳೆಯರ ಆರೋಗ್ಯ ಸೇವೆಯನ್ನು ನೀಡುತ್ತದೆ.")),
    ("care.SpecialityIndexPage", "specialities", "care", True,
     ("Specialities", "The areas of women's health our doctors look after."),
     ("ವಿಶೇಷತೆಗಳು", "ನಮ್ಮ ವೈದ್ಯರು ನೋಡಿಕೊಳ್ಳುವ ಮಹಿಳಾ ಆರೋಗ್ಯದ ಕ್ಷೇತ್ರಗಳು.")),
    ("care.ServiceIndexPage", "services", "care", True,
     ("Medical Services", "Consultations, tests and support for you and your family."),
     ("ವೈದ್ಯಕೀಯ ಸೇವೆಗಳು", "ನಿಮಗಾಗಿ ಮತ್ತು ನಿಮ್ಮ ಕುಟುಂಬಕ್ಕಾಗಿ ಸಮಾಲೋಚನೆ, ಪರೀಕ್ಷೆ ಮತ್ತು ನೆರವು.")),
    ("care.ProcedureIndexPage", "procedures", "care", True,
     ("Procedures", "What common procedures involve, how to prepare and what recovery is like."),
     ("ಚಿಕಿತ್ಸಾ ವಿಧಾನಗಳು", "ಸಾಮಾನ್ಯ ಚಿಕಿತ್ಸಾ ವಿಧಾನಗಳು, ಅವುಗಳಿಗೆ ಸಿದ್ಧತೆ ಮತ್ತು ಚೇತರಿಕೆಯ ಮಾಹಿತಿ.")),
    ("care.EquipmentIndexPage", "equipment", "care", True,
     ("Medical Equipment", "The equipment and instruments our clinical teams use."),
     ("ವೈದ್ಯಕೀಯ ಉಪಕರಣಗಳು", "ನಮ್ಮ ವೈದ್ಯಕೀಯ ತಂಡಗಳು ಬಳಸುವ ಉಪಕರಣಗಳು.")),
    ("care.DoctorIndexPage", "doctors", "top", True,
     ("Doctors", "Meet the doctors and find the right person to see."),
     ("ವೈದ್ಯರು", "ನಮ್ಮ ವೈದ್ಯರನ್ನು ಪರಿಚಯಿಸಿಕೊಳ್ಳಿ ಮತ್ತು ಸೂಕ್ತ ವೈದ್ಯರನ್ನು ಆಯ್ಕೆ ಮಾಡಿ.")),
    ("media_library.TestimonialIndexPage", "testimonials", "patients", True,
     ("Patient Testimonials", "Experiences shared by patients, published with their consent."),
     ("ರೋಗಿಗಳ ಅನುಭವಗಳು", "ರೋಗಿಗಳ ಒಪ್ಪಿಗೆಯೊಂದಿಗೆ ಪ್ರಕಟಿಸಿದ ಅವರ ಅನುಭವಗಳು.")),
    ("media_library.GalleryPage", "gallery", "about", True,
     ("Photo and Video Gallery", "A look around the hospital and its facilities."),
     ("ಚಿತ್ರ ಮತ್ತು ವೀಡಿಯೊ ಸಂಗ್ರಹ", "ಆಸ್ಪತ್ರೆ ಮತ್ತು ಅದರ ಸೌಲಭ್ಯಗಳ ಒಂದು ನೋಟ.")),
    ("cases.CaseIndexPage", "case-library", "patients", True,
     ("Clinical Case Library", "Anonymised cases, shared for education with patient consent."),
     ("ವೈದ್ಯಕೀಯ ಪ್ರಕರಣ ಸಂಗ್ರಹ", "ಶಿಕ್ಷಣಕ್ಕಾಗಿ ಒಪ್ಪಿಗೆಯೊಂದಿಗೆ ಹಂಚಿಕೊಂಡ, ಗುರುತು ತೆಗೆದ ಪ್ರಕರಣಗಳು.")),
    ("engagement.AppointmentPage", "book-appointment", "top", True,
     ("Book Appointment", "Tell us who you would like to see and when. We will call you to confirm a time."),
     ("ಭೇಟಿ ಕಾಯ್ದಿರಿಸಿ", "ನೀವು ಯಾರನ್ನು ಮತ್ತು ಯಾವಾಗ ಭೇಟಿಯಾಗಲು ಬಯಸುತ್ತೀರಿ ಎಂದು ತಿಳಿಸಿ. ಸಮಯ ಖಚಿತಪಡಿಸಲು ನಾವು ಕರೆ ಮಾಡುತ್ತೇವೆ.")),
    ("engagement.ContactPage", "contact", "top", True,
     ("Contact Us", "Call, write or visit. We are happy to answer general questions."),
     ("ಸಂಪರ್ಕಿಸಿ", "ಕರೆ ಮಾಡಿ, ಬರೆಯಿರಿ ಅಥವಾ ಭೇಟಿ ನೀಡಿ. ಸಾಮಾನ್ಯ ಪ್ರಶ್ನೆಗಳಿಗೆ ಉತ್ತರಿಸಲು ನಾವು ಸಿದ್ಧರಿದ್ದೇವೆ.")),
    ("pages.StandardPage", "privacy-policy", "footer", True,
     ("Privacy Policy", "How this website uses the information you send us."), None),
]

THANK_YOU = {
    "book-appointment": (
        "<p>Our front desk will call you to confirm a time. Your appointment is not confirmed until you hear from us.</p>",
        "<p>ಸಮಯ ಖಚಿತಪಡಿಸಲು ನಮ್ಮ ಸಿಬ್ಬಂದಿ ನಿಮಗೆ ಕರೆ ಮಾಡುತ್ತಾರೆ. ನಮ್ಮಿಂದ ಕರೆ ಬರುವವರೆಗೆ ನಿಮ್ಮ ಭೇಟಿ ಖಚಿತವಾಗಿರುವುದಿಲ್ಲ.</p>",
    ),
    "contact": (
        "<p>A member of our team will reply during working hours.</p>",
        "<p>ಕೆಲಸದ ಸಮಯದಲ್ಲಿ ನಮ್ಮ ತಂಡದವರು ನಿಮಗೆ ಉತ್ತರಿಸುತ್ತಾರೆ.</p>",
    ),
}

HOME = {
    "en": {
        "title": "Home",
        "hero_title": "Care for women, at every stage of life",
        "hero_text": "Gynaecology, maternity and women's health services, with time to listen and explain.",
        "hero_button_text": "Book appointment",
        "seo_title": "Gynaecology and women's healthcare",
        "search_description": "VGSDC provides gynaecology, maternity and women's healthcare. Meet our doctors and request an appointment online.",
    },
    "kn": {
        "title": "ಮುಖಪುಟ",
        "hero_title": "ಜೀವನದ ಪ್ರತಿ ಹಂತದಲ್ಲೂ ಮಹಿಳೆಯರ ಆರೈಕೆ",
        "hero_text": "ಸ್ತ್ರೀರೋಗ, ಹೆರಿಗೆ ಮತ್ತು ಮಹಿಳಾ ಆರೋಗ್ಯ ಸೇವೆಗಳು. ನಿಮ್ಮ ಮಾತು ಕೇಳಲು ಮತ್ತು ವಿವರಿಸಲು ನಮಗೆ ಸಮಯವಿದೆ.",
        "hero_button_text": "ಭೇಟಿ ಕಾಯ್ದಿರಿಸಿ",
        "seo_title": "ಸ್ತ್ರೀರೋಗ ಮತ್ತು ಮಹಿಳಾ ಆರೋಗ್ಯ ಸೇವೆ",
        "search_description": "VGSDC ಸ್ತ್ರೀರೋಗ, ಹೆರಿಗೆ ಮತ್ತು ಮಹಿಳಾ ಆರೋಗ್ಯ ಸೇವೆ ನೀಡುತ್ತದೆ. ಆನ್‌ಲೈನ್‌ನಲ್ಲಿ ಭೇಟಿ ಕಾಯ್ದಿರಿಸಿ.",
    },
}

HOME_SECTIONS = {
    "en": {
        "welcome": ("Welcome to VGSDC", "<p>Visiting a hospital can feel daunting. We aim to make each visit clear and unhurried, from the first phone call to follow-up care.</p><p>This is sample text. The hospital's own introduction can be added in the CMS.</p>", "About the hospital"),
        "specialities": ("What we look after", "Choose an area to see the services, procedures and doctors connected with it."),
        "services": ("Medical services", "Everyday care, tests and support under one roof."),
        "doctors": ("Our doctors", "Sample profiles, ready to be replaced with your team."),
        "facilities": ("Inside the hospital", "Sample photographs and descriptions of the hospital's facilities."),
        "testimonials": ("What patients say", "Published only with written consent."),
        "banner": ("Would you like to speak to a doctor?", "Send a request online and our front desk will call you to arrange a time.", "Book appointment"),
        "contact": ("Find us and get in touch", ""),
    },
    "kn": {
        "welcome": ("VGSDC ಗೆ ಸ್ವಾಗತ", "<p>ಆಸ್ಪತ್ರೆಗೆ ಭೇಟಿ ನೀಡುವುದು ಆತಂಕ ತರಬಹುದು. ಮೊದಲ ಕರೆಯಿಂದ ಮುಂದಿನ ಆರೈಕೆಯವರೆಗೆ ಪ್ರತಿ ಭೇಟಿಯನ್ನು ಸ್ಪಷ್ಟ ಮತ್ತು ಆತುರವಿಲ್ಲದಂತೆ ಮಾಡುವುದು ನಮ್ಮ ಉದ್ದೇಶ.</p><p>ಇದು ಮಾದರಿ ಪಠ್ಯ. ಆಸ್ಪತ್ರೆಯ ಪರಿಚಯವನ್ನು CMS ನಲ್ಲಿ ಸೇರಿಸಬಹುದು.</p>", "ಆಸ್ಪತ್ರೆಯ ಬಗ್ಗೆ"),
        "specialities": ("ನಮ್ಮ ಆರೈಕೆಯ ಕ್ಷೇತ್ರಗಳು", "ಸಂಬಂಧಿಸಿದ ಸೇವೆಗಳು, ಚಿಕಿತ್ಸೆಗಳು ಮತ್ತು ವೈದ್ಯರನ್ನು ನೋಡಲು ಒಂದನ್ನು ಆಯ್ಕೆ ಮಾಡಿ."),
        "services": ("ವೈದ್ಯಕೀಯ ಸೇವೆಗಳು", "ದೈನಂದಿನ ಆರೈಕೆ, ಪರೀಕ್ಷೆ ಮತ್ತು ನೆರವು ಒಂದೇ ಸೂರಿನಡಿ."),
        "doctors": ("ನಮ್ಮ ವೈದ್ಯರು", "ಮಾದರಿ ವಿವರಗಳು. ನಿಮ್ಮ ತಂಡದ ವಿವರಗಳಿಂದ ಬದಲಾಯಿಸಬಹುದು."),
        "facilities": ("ಆಸ್ಪತ್ರೆಯ ಒಳನೋಟ", "ಆಸ್ಪತ್ರೆಯ ಸೌಲಭ್ಯಗಳ ಮಾದರಿ ಚಿತ್ರಗಳು ಮತ್ತು ವಿವರಣೆ."),
        "testimonials": ("ರೋಗಿಗಳ ಮಾತು", "ಲಿಖಿತ ಒಪ್ಪಿಗೆಯೊಂದಿಗೆ ಮಾತ್ರ ಪ್ರಕಟಿಸಲಾಗುತ್ತದೆ."),
        "banner": ("ವೈದ್ಯರೊಂದಿಗೆ ಮಾತನಾಡಲು ಬಯಸುವಿರಾ?", "ಆನ್‌ಲೈನ್‌ನಲ್ಲಿ ವಿನಂತಿ ಕಳುಹಿಸಿ. ಸಮಯ ನಿಗದಿಪಡಿಸಲು ನಮ್ಮ ಸಿಬ್ಬಂದಿ ಕರೆ ಮಾಡುತ್ತಾರೆ.", "ಭೇಟಿ ಕಾಯ್ದಿರಿಸಿ"),
        "contact": ("ನಮ್ಮನ್ನು ಸಂಪರ್ಕಿಸಿ", ""),
    },
}

FACILITIES = [
    ("Consultation rooms", "Private rooms for talking with your doctor.", "ಸಮಾಲೋಚನಾ ಕೊಠಡಿಗಳು", "ವೈದ್ಯರೊಂದಿಗೆ ಮಾತನಾಡಲು ಖಾಸಗಿ ಕೊಠಡಿಗಳು."),
    ("Maternity ward", "Space for mothers, babies and a companion.", "ಹೆರಿಗೆ ವಾರ್ಡ್", "ತಾಯಿ, ಮಗು ಮತ್ತು ಜೊತೆಗಾರರಿಗೆ ಸ್ಥಳ."),
    ("Operating theatre", "For planned and urgent procedures.", "ಶಸ್ತ್ರಚಿಕಿತ್ಸಾ ಕೊಠಡಿ", "ಯೋಜಿತ ಮತ್ತು ತುರ್ತು ಚಿಕಿತ್ಸೆಗಳಿಗಾಗಿ."),
    ("Ultrasound room", "Scans during pregnancy and for gynaecology.", "ಅಲ್ಟ್ರಾಸೌಂಡ್ ಕೊಠಡಿ", "ಗರ್ಭಾವಸ್ಥೆ ಮತ್ತು ಸ್ತ್ರೀರೋಗ ತಪಾಸಣೆಗಾಗಿ ಸ್ಕ್ಯಾನ್."),
    ("Waiting area", "Seating for patients and family members.", "ನಿರೀಕ್ಷಣಾ ಸ್ಥಳ", "ರೋಗಿಗಳು ಮತ್ತು ಕುಟುಂಬದವರಿಗೆ ಆಸನಗಳು."),
]

# slug: (English title, summary, body, Kannada title, summary, body)
SPECIALITIES = {
    "obstetrics": ("Pregnancy and Childbirth", "Care before, during and after birth.", "<p>Obstetrics covers pregnancy, labour, birth and the weeks that follow. Regular visits help the doctor follow your health and the baby's growth, and give you time to ask questions and plan the birth.</p>", "ಗರ್ಭಧಾರಣೆ ಮತ್ತು ಹೆರಿಗೆ", "ಹೆರಿಗೆಯ ಮೊದಲು, ಸಮಯದಲ್ಲಿ ಮತ್ತು ನಂತರದ ಆರೈಕೆ.", "<p>ಗರ್ಭಧಾರಣೆ, ಹೆರಿಗೆ ಮತ್ತು ನಂತರದ ವಾರಗಳ ಆರೈಕೆಯನ್ನು ಇದು ಒಳಗೊಂಡಿದೆ. ನಿಯಮಿತ ಭೇಟಿಗಳು ನಿಮ್ಮ ಆರೋಗ್ಯ ಮತ್ತು ಮಗುವಿನ ಬೆಳವಣಿಗೆಯನ್ನು ಗಮನಿಸಲು ಸಹಾಯ ಮಾಡುತ್ತವೆ.</p>"),
    "gynaecology": ("General Gynaecology", "Periods, pelvic pain, infections and routine checks.", "<p>Gynaecology looks after the health of the womb, ovaries, cervix and vagina. People visit for many reasons, including heavy or painful periods, unusual discharge, pelvic pain or a routine check.</p>", "ಸಾಮಾನ್ಯ ಸ್ತ್ರೀರೋಗ", "ಮುಟ್ಟು, ಕಿಬ್ಬೊಟ್ಟೆ ನೋವು, ಸೋಂಕು ಮತ್ತು ನಿಯಮಿತ ತಪಾಸಣೆ.", "<p>ಗರ್ಭಕೋಶ, ಅಂಡಾಶಯ ಮತ್ತು ಗರ್ಭಕಂಠದ ಆರೋಗ್ಯವನ್ನು ಸ್ತ್ರೀರೋಗ ವಿಭಾಗ ನೋಡಿಕೊಳ್ಳುತ್ತದೆ. ಅತಿಯಾದ ಅಥವಾ ನೋವಿನ ಮುಟ್ಟು, ಕಿಬ್ಬೊಟ್ಟೆ ನೋವು ಅಥವಾ ನಿಯಮಿತ ತಪಾಸಣೆಗಾಗಿ ಭೇಟಿ ನೀಡಬಹುದು.</p>"),
    "fertility": ("Fertility", "Advice and tests when pregnancy is taking time.", "<p>If you have been trying for a baby without success, a doctor can discuss possible reasons with both partners, arrange tests and explain the options.</p>", "ಫಲವತ್ತತೆ", "ಗರ್ಭಧಾರಣೆ ವಿಳಂಬವಾದಾಗ ಸಲಹೆ ಮತ್ತು ಪರೀಕ್ಷೆ.", "<p>ಗರ್ಭಧಾರಣೆ ವಿಳಂಬವಾಗುತ್ತಿದ್ದರೆ, ವೈದ್ಯರು ಸಂಭವನೀಯ ಕಾರಣಗಳನ್ನು ದಂಪತಿಗಳೊಂದಿಗೆ ಚರ್ಚಿಸಿ, ಪರೀಕ್ಷೆಗಳನ್ನು ಮಾಡಿಸಿ, ಆಯ್ಕೆಗಳನ್ನು ವಿವರಿಸುತ್ತಾರೆ.</p>"),
    "laparoscopy": ("Laparoscopic Surgery", "Keyhole surgery for selected conditions.", "<p>Laparoscopy uses small cuts and a thin camera to look inside the abdomen. Whether it is suitable depends on your condition and general health, which your surgeon will discuss with you.</p>", "ಲ್ಯಾಪರೊಸ್ಕೋಪಿಕ್ ಶಸ್ತ್ರಚಿಕಿತ್ಸೆ", "ಆಯ್ದ ಸಮಸ್ಯೆಗಳಿಗೆ ಸಣ್ಣ ರಂಧ್ರದ ಶಸ್ತ್ರಚಿಕಿತ್ಸೆ.", "<p>ಸಣ್ಣ ಗಾಯಗಳು ಮತ್ತು ತೆಳುವಾದ ಕ್ಯಾಮೆರಾ ಬಳಸಿ ಹೊಟ್ಟೆಯ ಒಳಭಾಗವನ್ನು ನೋಡಲಾಗುತ್ತದೆ. ಇದು ನಿಮಗೆ ಸೂಕ್ತವೇ ಎಂದು ವೈದ್ಯರು ಚರ್ಚಿಸುತ್ತಾರೆ.</p>"),
    "menopause": ("Menopause Care", "Support with symptoms and long-term health.", "<p>Menopause can bring hot flushes, poor sleep, mood changes and changes in bone health. A consultation is a chance to talk through symptoms and ways to manage them.</p>", "ಋತುಬಂಧದ ಆರೈಕೆ", "ಲಕ್ಷಣಗಳು ಮತ್ತು ದೀರ್ಘಕಾಲದ ಆರೋಗ್ಯಕ್ಕೆ ನೆರವು.", "<p>ಋತುಬಂಧದಲ್ಲಿ ಮೈ ಬಿಸಿಯಾಗುವುದು, ನಿದ್ರೆಯ ತೊಂದರೆ ಮತ್ತು ಮನಸ್ಥಿತಿಯ ಬದಲಾವಣೆ ಉಂಟಾಗಬಹುದು. ಲಕ್ಷಣಗಳನ್ನು ನಿಭಾಯಿಸುವ ಬಗೆಯನ್ನು ವೈದ್ಯರೊಂದಿಗೆ ಚರ್ಚಿಸಬಹುದು.</p>"),
    "adolescent-health": ("Adolescent Health", "First periods, questions and gentle advice.", "<p>Teenagers can have irregular periods, pain, acne or simply questions about what is normal. Visits are private, and a parent or trusted adult is welcome.</p>", "ಹದಿಹರೆಯದ ಆರೋಗ್ಯ", "ಮೊದಲ ಮುಟ್ಟು, ಪ್ರಶ್ನೆಗಳು ಮತ್ತು ಸೌಮ್ಯ ಸಲಹೆ.", "<p>ಹದಿಹರೆಯದವರಿಗೆ ಅನಿಯಮಿತ ಮುಟ್ಟು, ನೋವು ಅಥವಾ ಸಹಜವಾದ ಪ್ರಶ್ನೆಗಳಿರಬಹುದು. ಭೇಟಿ ಖಾಸಗಿಯಾಗಿರುತ್ತದೆ. ಪೋಷಕರು ಜೊತೆಗಿರಬಹುದು.</p>"),
}

# As above, with the related speciality slug first.
SERVICES = {
    "antenatal-care": ("obstetrics", "Antenatal Care", "Regular check-ups through pregnancy.", "<p>Antenatal visits usually include blood pressure checks, blood and urine tests, scans and time to discuss diet, activity and birth plans.</p>", "ಗರ್ಭಾವಸ್ಥೆಯ ಆರೈಕೆ", "ಗರ್ಭಾವಸ್ಥೆಯುದ್ದಕ್ಕೂ ನಿಯಮಿತ ತಪಾಸಣೆ.", "<p>ರಕ್ತದೊತ್ತಡ ತಪಾಸಣೆ, ರಕ್ತ ಮತ್ತು ಮೂತ್ರ ಪರೀಕ್ಷೆ, ಸ್ಕ್ಯಾನ್ ಹಾಗೂ ಆಹಾರ ಮತ್ತು ಹೆರಿಗೆ ಯೋಜನೆಯ ಚರ್ಚೆ ಸಾಮಾನ್ಯವಾಗಿ ಇರುತ್ತದೆ.</p>"),
    "postnatal-care": ("obstetrics", "Postnatal Care", "Recovery and feeding support after birth.", "<p>After birth, visits focus on healing, feeding, sleep and emotional wellbeing. Please tell the team about anything that worries you.</p>", "ಹೆರಿಗೆ ನಂತರದ ಆರೈಕೆ", "ಹೆರಿಗೆ ನಂತರ ಚೇತರಿಕೆ ಮತ್ತು ಸ್ತನ್ಯಪಾನಕ್ಕೆ ನೆರವು.", "<p>ಹೆರಿಗೆಯ ನಂತರ ಚೇತರಿಕೆ, ಸ್ತನ್ಯಪಾನ, ನಿದ್ರೆ ಮತ್ತು ಮಾನಸಿಕ ಆರೋಗ್ಯದ ಬಗ್ಗೆ ಗಮನ ನೀಡಲಾಗುತ್ತದೆ.</p>"),
    "ultrasound": ("gynaecology", "Ultrasound Scans", "Pregnancy and gynaecology imaging.", "<p>Ultrasound uses sound waves to create pictures. In India, disclosing the sex of a baby before birth is illegal, and it will not be discussed.</p>", "ಅಲ್ಟ್ರಾಸೌಂಡ್ ಸ್ಕ್ಯಾನ್", "ಗರ್ಭಾವಸ್ಥೆ ಮತ್ತು ಸ್ತ್ರೀರೋಗ ಸ್ಕ್ಯಾನ್.", "<p>ಶಬ್ದ ತರಂಗಗಳಿಂದ ಚಿತ್ರಗಳನ್ನು ಪಡೆಯಲಾಗುತ್ತದೆ. ಭಾರತದಲ್ಲಿ ಜನನಕ್ಕೆ ಮೊದಲು ಮಗುವಿನ ಲಿಂಗವನ್ನು ತಿಳಿಸುವುದು ಕಾನೂನುಬಾಹಿರ. ಅದನ್ನು ಚರ್ಚಿಸಲಾಗುವುದಿಲ್ಲ.</p>"),
    "cervical-screening": ("gynaecology", "Cervical Screening", "A short test that looks for early changes.", "<p>Screening takes a small sample of cells from the cervix. Your doctor can advise when to start and how often to repeat it.</p>", "ಗರ್ಭಕಂಠ ತಪಾಸಣೆ", "ಆರಂಭಿಕ ಬದಲಾವಣೆಗಳನ್ನು ಗುರುತಿಸುವ ಸಣ್ಣ ಪರೀಕ್ಷೆ.", "<p>ಗರ್ಭಕಂಠದಿಂದ ಜೀವಕೋಶಗಳ ಸಣ್ಣ ಮಾದರಿ ತೆಗೆದುಕೊಳ್ಳಲಾಗುತ್ತದೆ. ಯಾವಾಗ ಆರಂಭಿಸಬೇಕು ಎಂದು ವೈದ್ಯರು ತಿಳಿಸುತ್ತಾರೆ.</p>"),
    "family-planning": ("gynaecology", "Family Planning", "Private advice on contraception choices.", "<p>There are several methods of contraception, and each suits different people. A consultation covers how they work, side effects and how to stop or change.</p>", "ಕುಟುಂಬ ಯೋಜನೆ", "ಗರ್ಭನಿರೋಧಕ ಆಯ್ಕೆಗಳ ಬಗ್ಗೆ ಖಾಸಗಿ ಸಲಹೆ.", "<p>ಹಲವು ಗರ್ಭನಿರೋಧಕ ವಿಧಾನಗಳಿವೆ. ಅವು ಹೇಗೆ ಕೆಲಸ ಮಾಡುತ್ತವೆ ಮತ್ತು ಅಡ್ಡಪರಿಣಾಮಗಳೇನು ಎಂಬುದನ್ನು ಚರ್ಚಿಸಬಹುದು.</p>"),
    "fertility-consultation": ("fertility", "Fertility Consultation", "A first conversation for couples.", "<p>The first visit usually covers health history, lifestyle and which tests may help. Partners are encouraged to attend together.</p>", "ಫಲವತ್ತತೆ ಸಮಾಲೋಚನೆ", "ದಂಪತಿಗಳಿಗೆ ಮೊದಲ ಸಮಾಲೋಚನೆ.", "<p>ಮೊದಲ ಭೇಟಿಯಲ್ಲಿ ಆರೋಗ್ಯ, ಜೀವನಶೈಲಿ ಮತ್ತು ಅಗತ್ಯ ಪರೀಕ್ಷೆಗಳ ಬಗ್ಗೆ ಚರ್ಚಿಸಲಾಗುತ್ತದೆ. ದಂಪತಿಗಳು ಒಟ್ಟಿಗೆ ಬರುವುದು ಒಳ್ಳೆಯದು.</p>"),
}

PREPARE = ("<ul><li>Tell the team about medicines and allergies.</li><li>Follow the eating and drinking instructions you are given.</li><li>Arrange for someone to take you home.</li></ul>", "<ul><li>ನಿಮ್ಮ ಔಷಧಿ ಮತ್ತು ಅಲರ್ಜಿಗಳ ಬಗ್ಗೆ ತಂಡಕ್ಕೆ ತಿಳಿಸಿ.</li><li>ಊಟ ಮತ್ತು ನೀರಿನ ಬಗ್ಗೆ ನೀಡಿದ ಸೂಚನೆಗಳನ್ನು ಪಾಲಿಸಿ.</li><li>ಮನೆಗೆ ಕರೆದೊಯ್ಯಲು ಒಬ್ಬರನ್ನು ವ್ಯವಸ್ಥೆ ಮಾಡಿ.</li></ul>")
RECOVER = ("<p>Recovery differs from person to person. Your doctor will explain what to expect, when to return for a check and which symptoms need urgent attention.</p>", "<p>ಚೇತರಿಕೆ ಪ್ರತಿಯೊಬ್ಬರಲ್ಲೂ ಬೇರೆಯಾಗಿರುತ್ತದೆ. ಏನನ್ನು ನಿರೀಕ್ಷಿಸಬಹುದು ಮತ್ತು ಯಾವ ಲಕ್ಷಣಗಳಿಗೆ ತುರ್ತು ಗಮನ ಬೇಕು ಎಂದು ವೈದ್ಯರು ವಿವರಿಸುತ್ತಾರೆ.</p>")

PROCEDURES = {
    "caesarean-section": ("obstetrics", "Caesarean Section", "Birth through a cut in the abdomen and womb.", "<p>A caesarean may be planned or become necessary during labour. Your doctor will explain why it is suggested, the type of anaesthetic and the risks.</p>", "ಸಿಸೇರಿಯನ್ ಹೆರಿಗೆ", "ಹೊಟ್ಟೆ ಮತ್ತು ಗರ್ಭಕೋಶದಲ್ಲಿ ಗಾಯ ಮಾಡಿ ಮಾಡುವ ಹೆರಿಗೆ.", "<p>ಇದನ್ನು ಮೊದಲೇ ಯೋಜಿಸಬಹುದು ಅಥವಾ ಹೆರಿಗೆಯ ಸಮಯದಲ್ಲಿ ಅಗತ್ಯವಾಗಬಹುದು. ಕಾರಣ, ಅರಿವಳಿಕೆ ಮತ್ತು ಅಪಾಯಗಳನ್ನು ವೈದ್ಯರು ವಿವರಿಸುತ್ತಾರೆ.</p>"),
    "hysteroscopy": ("gynaecology", "Hysteroscopy", "Looking inside the womb with a thin camera.", "<p>A hysteroscope passes through the vagina and cervix, so there are no cuts. It can help find the cause of unusual bleeding.</p>", "ಹಿಸ್ಟರೊಸ್ಕೋಪಿ", "ತೆಳುವಾದ ಕ್ಯಾಮೆರಾದಿಂದ ಗರ್ಭಕೋಶದ ಒಳಭಾಗದ ಪರೀಕ್ಷೆ.", "<p>ಇದರಲ್ಲಿ ಯಾವುದೇ ಗಾಯ ಮಾಡುವುದಿಲ್ಲ. ಅಸಹಜ ರಕ್ತಸ್ರಾವದ ಕಾರಣ ತಿಳಿಯಲು ಇದು ಸಹಾಯ ಮಾಡಬಹುದು.</p>"),
    "laparoscopic-hysterectomy": ("laparoscopy", "Laparoscopic Hysterectomy", "Removal of the womb through small cuts.", "<p>Hysterectomy is a major decision, because pregnancy is not possible afterwards. Other treatments are usually discussed first.</p>", "ಲ್ಯಾಪರೊಸ್ಕೋಪಿಕ್ ಹಿಸ್ಟರೆಕ್ಟಮಿ", "ಸಣ್ಣ ಗಾಯಗಳ ಮೂಲಕ ಗರ್ಭಕೋಶ ತೆಗೆಯುವ ಶಸ್ತ್ರಚಿಕಿತ್ಸೆ.", "<p>ಇದರ ನಂತರ ಗರ್ಭಧಾರಣೆ ಸಾಧ್ಯವಿಲ್ಲದ ಕಾರಣ ಇದು ದೊಡ್ಡ ನಿರ್ಧಾರ. ಸಾಮಾನ್ಯವಾಗಿ ಮೊದಲು ಇತರ ಚಿಕಿತ್ಸೆಗಳನ್ನು ಚರ್ಚಿಸಲಾಗುತ್ತದೆ.</p>"),
}

EQUIPMENT = {
    "ultrasound-system": ("Ultrasound System", "Creates images with sound waves.", "<p>Used for pregnancy scans and for looking at the womb and ovaries. Manufacturer and model details will be added by the hospital.</p>", "ಅಲ್ಟ್ರಾಸೌಂಡ್ ಯಂತ್ರ", "ಶಬ್ದ ತರಂಗಗಳಿಂದ ಚಿತ್ರಗಳನ್ನು ರಚಿಸುತ್ತದೆ.", "<p>ಗರ್ಭಾವಸ್ಥೆಯ ಸ್ಕ್ಯಾನ್ ಮತ್ತು ಗರ್ಭಕೋಶದ ಪರೀಕ್ಷೆಗೆ ಬಳಸಲಾಗುತ್ತದೆ.</p>"),
    "laparoscopy-tower": ("Laparoscopy Tower", "Camera, light and screen for keyhole surgery.", "<p>Shows the surgical team a magnified view during laparoscopic procedures. Details will be added by the hospital.</p>", "ಲ್ಯಾಪರೊಸ್ಕೋಪಿ ಉಪಕರಣ", "ಸಣ್ಣ ರಂಧ್ರದ ಶಸ್ತ್ರಚಿಕಿತ್ಸೆಗೆ ಕ್ಯಾಮೆರಾ, ಬೆಳಕು ಮತ್ತು ಪರದೆ.", "<p>ಶಸ್ತ್ರಚಿಕಿತ್ಸೆಯ ಸಮಯದಲ್ಲಿ ತಂಡಕ್ಕೆ ದೊಡ್ಡದಾಗಿ ಕಾಣುವ ದೃಶ್ಯವನ್ನು ನೀಡುತ್ತದೆ.</p>"),
    "fetal-monitor": ("Fetal Monitor", "Follows the baby's heartbeat during labour.", "<p>Records the baby's heart rate alongside contractions, which helps the team follow the progress of labour.</p>", "ಭ್ರೂಣ ಮಾನಿಟರ್", "ಹೆರಿಗೆಯ ಸಮಯದಲ್ಲಿ ಮಗುವಿನ ಹೃದಯ ಬಡಿತವನ್ನು ಗಮನಿಸುತ್ತದೆ.", "<p>ಮಗುವಿನ ಹೃದಯ ಬಡಿತ ಮತ್ತು ಸಂಕೋಚನಗಳನ್ನು ದಾಖಲಿಸುತ್ತದೆ.</p>"),
}

DOCTORS = [
    ("sample-doctor-one", "Sample Doctor One", "ಮಾದರಿ ವೈದ್ಯರು ೧", ["obstetrics", "gynaecology"], ["antenatal-care", "postnatal-care", "ultrasound"]),
    ("sample-doctor-two", "Sample Doctor Two", "ಮಾದರಿ ವೈದ್ಯರು ೨", ["fertility", "gynaecology"], ["fertility-consultation", "family-planning"]),
    ("sample-doctor-three", "Sample Doctor Three", "ಮಾದರಿ ವೈದ್ಯರು ೩", ["laparoscopy", "menopause"], ["cervical-screening"]),
]
DOCTOR_TEXT = {
    "en": ("Specialisation to be confirmed", "Qualifications to be provided by the hospital", "<p>This is a sample profile. The doctor's biography, training and interests will be added here once the hospital provides them.</p>"),
    "kn": ("ವಿಶೇಷತೆ ಖಚಿತಪಡಿಸಬೇಕಿದೆ", "ಅರ್ಹತೆಗಳನ್ನು ಆಸ್ಪತ್ರೆ ಒದಗಿಸಲಿದೆ", "<p>ಇದು ಮಾದರಿ ವಿವರ. ವೈದ್ಯರ ಪರಿಚಯ, ತರಬೇತಿ ಮತ್ತು ಆಸಕ್ತಿಗಳನ್ನು ಆಸ್ಪತ್ರೆ ಒದಗಿಸಿದ ನಂತರ ಇಲ್ಲಿ ಸೇರಿಸಲಾಗುತ್ತದೆ.</p>"),
}

CASE_CATEGORIES = [("obstetrics", "Obstetrics", "ಪ್ರಸೂತಿ"), ("gynaecology", "Gynaecology", "ಸ್ತ್ರೀರೋಗ")]
CASES = [
    ("sample-case-format", "Sample case: how a case is laid out", "obstetrics", "Shows the headings and image positions a published case will use."),
    ("sample-case-with-video", "Sample case: page with an educational video", "gynaecology", "Shows where an approved educational video appears."),
]
CASE_BODY = "<h2>Background</h2><p>Placeholder. An anonymised outline of the situation goes here, without names, exact dates or places.</p><h2>Approach</h2><p>Placeholder. The approach and the reasons behind it go here.</p><h2>Learning points</h2><ul><li>First learning point.</li><li>Second learning point.</li></ul>"

TESTIMONIALS = [
    ("Sample patient A", "This is a placeholder. A patient's own words will appear here once the hospital has written consent.", "en", "", None),
    ("Sample patient B", "ಇದು ಮಾದರಿ ಪಠ್ಯ. ಲಿಖಿತ ಒಪ್ಪಿಗೆ ದೊರೆತ ನಂತರ ರೋಗಿಯ ಮಾತುಗಳು ಇಲ್ಲಿ ಕಾಣಿಸುತ್ತವೆ.", "kn", "This is a placeholder. A patient's words will appear here once written consent is received.", None),
    ("Sample patient C", "This is a placeholder for a testimonial about one procedure. It also appears on that procedure's page.", "en", "", "hysteroscopy"),
]

GALLERY = [
    ("Reception", "ಸ್ವಾಗತ ಕೊಠಡಿ", "hospital"),
    ("Consultation rooms", "ಸಮಾಲೋಚನಾ ಕೊಠಡಿಗಳು", "facilities"),
    ("Maternity ward", "ಹೆರಿಗೆ ವಾರ್ಡ್", "facilities"),
    ("Operating theatre", "ಶಸ್ತ್ರಚಿಕಿತ್ಸಾ ಕೊಠಡಿ", "facilities"),
    ("Health talk", "ಆರೋಗ್ಯ ಮಾಹಿತಿ ಕಾರ್ಯಕ್ರಮ", "events"),
]

ABOUT_BODY = {
    "en": [
        ("text", {"text": "<p>This sample introduction shows how the page will look. The hospital's history, team and approach to care can be written here in the CMS.</p>"}),
        ("principles", {"heading": "What you can expect", "items": [
            {"title": "Clear explanations", "text": "Plain language, with time for your questions."},
            {"title": "Privacy", "text": "Private consultations and careful handling of your information."},
            {"title": "Respect", "text": "Your choices and comfort matter at every visit."},
        ]}),
    ],
    "kn": [
        ("text", {"text": "<p>ಈ ಮಾದರಿ ಪರಿಚಯ ಪುಟ ಹೇಗೆ ಕಾಣುತ್ತದೆ ಎಂಬುದನ್ನು ತೋರಿಸುತ್ತದೆ. ಆಸ್ಪತ್ರೆಯ ಇತಿಹಾಸ ಮತ್ತು ತಂಡದ ಬಗ್ಗೆ CMS ನಲ್ಲಿ ಬರೆಯಬಹುದು.</p>"}),
        ("principles", {"heading": "ನೀವು ಏನನ್ನು ನಿರೀಕ್ಷಿಸಬಹುದು", "items": [
            {"title": "ಸ್ಪಷ್ಟ ವಿವರಣೆ", "text": "ಸರಳ ಭಾಷೆ ಮತ್ತು ನಿಮ್ಮ ಪ್ರಶ್ನೆಗಳಿಗೆ ಸಮಯ."},
            {"title": "ಖಾಸಗಿತನ", "text": "ಖಾಸಗಿ ಸಮಾಲೋಚನೆ ಮತ್ತು ನಿಮ್ಮ ಮಾಹಿತಿಯ ಎಚ್ಚರಿಕೆಯ ನಿರ್ವಹಣೆ."},
            {"title": "ಗೌರವ", "text": "ಪ್ರತಿ ಭೇಟಿಯಲ್ಲೂ ನಿಮ್ಮ ಆಯ್ಕೆ ಮತ್ತು ನೆಮ್ಮದಿಗೆ ಮಹತ್ವ."},
        ]}),
    ],
}
VISION = {
    "en": ("Vision and Mission", "Sample statements, to be replaced with the hospital's own.", [
        ("statement", {"label": "Our vision", "text": "Sample: every woman can reach respectful, trustworthy healthcare close to home."}),
        ("statement", {"label": "Our mission", "text": "Sample: to listen carefully, explain clearly and provide safe care at every stage of life."}),
    ]),
    "kn": ("ದೃಷ್ಟಿ ಮತ್ತು ಧ್ಯೇಯ", "ಮಾದರಿ ಹೇಳಿಕೆಗಳು. ಆಸ್ಪತ್ರೆಯ ಹೇಳಿಕೆಗಳಿಂದ ಬದಲಾಯಿಸಲಾಗುವುದು.", [
        ("statement", {"label": "ನಮ್ಮ ದೃಷ್ಟಿ", "text": "ಮಾದರಿ: ಪ್ರತಿ ಮಹಿಳೆಗೂ ಮನೆಯ ಹತ್ತಿರವೇ ಗೌರವಯುತ ಮತ್ತು ವಿಶ್ವಾಸಾರ್ಹ ಆರೋಗ್ಯ ಸೇವೆ ದೊರೆಯಬೇಕು."}),
        ("statement", {"label": "ನಮ್ಮ ಧ್ಯೇಯ", "text": "ಮಾದರಿ: ಗಮನವಿಟ್ಟು ಕೇಳುವುದು, ಸ್ಪಷ್ಟವಾಗಿ ವಿವರಿಸುವುದು ಮತ್ತು ಸುರಕ್ಷಿತ ಆರೈಕೆ ನೀಡುವುದು."}),
    ]),
}

PRIVACY_BODY = [("text", {"text": (
    "<p><b>Draft for legal review.</b> This text describes how the website works today. The hospital must have it checked against the Digital Personal Data Protection Act, 2023 and add its own contact and retention details before launch.</p>"
    "<h2>What we collect</h2><p>When you request an appointment we ask for the patient's name, a phone number, an optional email address, a preferred doctor or speciality and a preferred date. When you send an enquiry we ask for your name, a phone number or email address, a topic and your message. Please do not send medical details through this website.</p>"
    "<h2>How we use it</h2><p>Authorised hospital staff use these details only to contact you about your request.</p>"
    "<h2>Who can see it</h2><p>Only staff with a protected account. We do not sell your details or use them for advertising.</p>"
    "<h2>How long we keep it</h2><p>To be confirmed by the hospital.</p>"
    "<h2>Cookies and other services</h2><p>The website uses only cookies it needs for forms, security and staff sign-in. If you pause or play the homepage animation, that choice is remembered on your device. Google Maps, YouTube and Vimeo load only after you choose to open a map or video, and they then apply their own privacy policies.</p>"
    "<h2>Your choices</h2><p>You can ask to see, correct or delete the details you sent. Contact details for these requests will be added by the hospital.</p>"
)})]
