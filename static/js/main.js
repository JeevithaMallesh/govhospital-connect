document.addEventListener("DOMContentLoaded", function () {
    const langSelect = document.getElementById("langSelect");

    const districtFilter = document.getElementById("districtFilter");
    const talukFilter = document.getElementById("talukFilter");
    const searchInput = document.getElementById("searchInput");
    const searchHospitalsBtn = document.getElementById("searchHospitalsBtn");

    const bloodDistrictFilter = document.getElementById("bloodDistrictFilter");
    const bloodOwnershipFilter = document.getElementById("bloodOwnershipFilter");
    const bloodGroupFilter = document.getElementById("bloodGroupFilter");

    const hospitalsGrid = document.getElementById("hospitalsGrid");
    const hospitalCountText = document.getElementById("hospitalCountText");
    const bloodBanksGrid = document.getElementById("bloodBanksGrid");

    const SUPPORTED_LANGS = ["en", "hi", "kn"];

    const DISTRICTS_I18N = {
        Hassan: { en: "Hassan", hi: "हासन", kn: "ಹಾಸನ" },
        Ramanagara: { en: "Ramanagara", hi: "रामनगर", kn: "ರಾಮನಗರ" }
    };

    const TALUKS_I18N = {
        Hassan: { en: "Hassan", hi: "हासन", kn: "ಹಾಸನ" },
        Alur: { en: "Alur", hi: "अलूर", kn: "ಆಲೂರು" },
        Arkalgud: { en: "Arkalgud", hi: "अर्कलगुड", kn: "ಅರಕಲಗೂಡು" },
        Arsikere: { en: "Arsikere", hi: "अरसिकेरे", kn: "ಅರಸೀಕೆರೆ" },
        Belur: { en: "Belur", hi: "बेलूर", kn: "ಬೇಲೂರು" },
        Channarayapatna: { en: "Channarayapatna", hi: "चन्नरायपटना", kn: "ಚನ್ನರಾಯಪಟ್ಟಣ" },
        Holenarasipura: { en: "Holenarasipura", hi: "होलेनरसीपुरा", kn: "ಹೊಳೆನರಸೀಪುರ" },
        Sakaleshpura: { en: "Sakaleshpura", hi: "सकलेशपुरा", kn: "ಸಕಲೇಶಪುರ" },
        Ramanagara: { en: "Ramanagara", hi: "रामनगर", kn: "ರಾಮನಗರ" },
        Channapatna: { en: "Channapatna", hi: "चन्नपटना", kn: "ಚನ್ನಪಟ್ಟಣ" },
        Kanakapura: { en: "Kanakapura", hi: "कनकपुरा", kn: "ಕನಕಪುರ" },
        Magadi: { en: "Magadi", hi: "मागडी", kn: "ಮಾಗಡಿ" },
        Harohalli: { en: "Harohalli", hi: "हरोहल्ली", kn: "ಹರೋಹಳ್ಳಿ" }
    };

    const CATEGORIES_I18N = {
        "Teaching Hospital": { en: "Teaching Hospital", hi: "शिक्षण अस्पताल", kn: "ಬೋಧನಾ ಆಸ್ಪತ್ರೆ" },
        "District Hospital": { en: "District Hospital", hi: "ज़िला अस्पताल", kn: "ಜಿಲ್ಲಾ ಆಸ್ಪತ್ರೆ" },
        "Taluk General Hospital": { en: "Taluk General Hospital", hi: "तालुक सामान्य अस्पताल", kn: "ತಾಲೂಕು ಸಾರ್ವಜನಿಕ ಆಸ್ಪತ್ರೆ" },
        "Government General Hospital": { en: "Government General Hospital", hi: "सरकारी सामान्य अस्पताल", kn: "ಸರ್ಕಾರಿ ಸಾರ್ವಜನಿಕ ಆಸ್ಪತ್ರೆ" },
        "Government Taluk Hospital": { en: "Government Taluk Hospital", hi: "सरकारी तालुक अस्पताल", kn: "ಸರ್ಕಾರಿ ತಾಲೂಕು ಆಸ್ಪತ್ರೆ" },
        "Government Mother & Child Hospital": { en: "Government Mother & Child Hospital", hi: "सरकारी मातृ एवं शिशु अस्पताल", kn: "ಸರ್ಕಾರಿ ತಾಯಿ ಮತ್ತು ಮಗು ಆಸ್ಪತ್ರೆ" },
        "Government Maternity Hospital": { en: "Government Maternity Hospital", hi: "सरकारी प्रसूति अस्पताल", kn: "ಸರ್ಕಾರಿ ಹೆರಿಗೆ ಆಸ್ಪತ್ರೆ" },
        "Community Health Centre (CHC)": { en: "Community Health Centre (CHC)", hi: "सामुदायिक स्वास्थ्य केंद्र", kn: "ಸಮುದಾಯ ಆರೋಗ್ಯ ಕೇಂದ್ರ" },
        "Primary Health Centre (PHC)": { en: "Primary Health Centre (PHC)", hi: "प्राथमिक स्वास्थ्य केंद्र", kn: "ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ಕೇಂದ್ರ" }
    };

    const PHRASE_MAP = {
        hi: {
            "Not publicly listed (Verify at facility)": "सार्वजनिक रूप से सूचीबद्ध नहीं (केंद्र पर पुष्टि करें)",
            "Not publicly listed": "सार्वजनिक रूप से सूचीबद्ध नहीं",
            "Verify at facility": "केंद्र पर पुष्टि करें",
            "Institute of Medical Sciences": "आयुर्विज्ञान संस्थान",
            "District Hospital": "ज़िला अस्पताल",
            "Taluk General Hospital": "तालुक सामान्य अस्पताल",
            "Government General Hospital": "सरकारी सामान्य अस्पताल",
            "Government Taluk Hospital": "सरकारी तालुक अस्पताल",
            "Government Mother & Child Hospital": "सरकारी मातृ एवं शिशु अस्पताल",
            "Government Maternity Hospital": "सरकारी प्रसूति अस्पताल",
            "Primary Health Centre": "प्राथमिक स्वास्थ्य केंद्र",
            "Community Health Centre": "सामुदायिक स्वास्थ्य केंद्र",
            "Teaching Hospital": "शिक्षण अस्पताल",
            "Blood Bank": "ब्लड बैंक",
            "Blood Centre": "ब्लड सेंटर",
            "Red Cross": "रेड क्रॉस",
            "Mosale Hosahalli": "मोसाले होसहल्ली",
            "Shravanabelagola": "श्रवणबेलगोला",
            "Holenarasipura": "होलेनरसीपुरा",
            "Channarayapatna": "चन्नरायपटना",
            "Sakaleshpura": "सकलेशपुरा",
            "Channapatna": "चन्नपटना",
            "Kanakapura": "कनकपुरा",
            "Ramanagara": "रामनगर",
            "Arkalgud": "अर्कलगुड",
            "Arsikere": "अरसिकेरे",
            "Harohalli": "हरोहल्ली",
            "Arehalli": "अरेहल्ली",
            "Kootagal": "कूटगल",
            "Kodihalli": "कोडिहल्ली",
            "Maralavadi": "मारलवाड़ी",
            "Banavara": "बनवारा",
            "Halebidu": "हलेबिदु",
            "Konanur": "कोननूर",
            "Magadi": "मागडी",
            "Hassan": "हासन",
            "Dudda": "दुड्डा",
            "Palya": "पाल्या",
            "Belur": "बेलूर",
            "Bidadi": "बिदादी",
            "Akkur": "अक्कुर",
            "Solur": "सोलूर",
            "Alur": "अलूर",
            "Hobli": "होबली",
            "Hospital Road": "हॉस्पिटल रोड",
            "B.M. Road": "बी.एम. रोड",
            "Sri Chamarajendra Hospital Road": "श्री चामराजेंद्र हॉस्पिटल रोड",
            "HIMS": "हिम्स",
            "PHC": "प्रा.स्वा.के.",
            "CHC": "सा.स्वा.के.",
            "Taluk": "तालुक",
            "District": "ज़िला",
            "Road": "रोड"
        },
        kn: {
            "Not publicly listed (Verify at facility)": "ಸಾರ್ವಜನಿಕವಾಗಿ ಲಭ್ಯವಿಲ್ಲ (ಕೇಂದ್ರದಲ್ಲಿ ಖಚಿತಪಡಿಸಿ)",
            "Not publicly listed": "ಸಾರ್ವಜನಿಕವಾಗಿ ಲಭ್ಯವಿಲ್ಲ",
            "Verify at facility": "ಕೇಂದ್ರದಲ್ಲಿ ಖಚಿತಪಡಿಸಿ",
            "Institute of Medical Sciences": "ವೈದ್ಯಕೀಯ ವಿಜ್ಞಾನ ಸಂಸ್ಥೆ",
            "District Hospital": "ಜಿಲ್ಲಾ ಆಸ್ಪತ್ರೆ",
            "Taluk General Hospital": "ತಾಲೂಕು ಸಾರ್ವಜನಿಕ ಆಸ್ಪತ್ರೆ",
            "Government General Hospital": "ಸರ್ಕಾರಿ ಸಾರ್ವಜನಿಕ ಆಸ್ಪತ್ರೆ",
            "Government Taluk Hospital": "ಸರ್ಕಾರಿ ತಾಲೂಕು ಆಸ್ಪತ್ರೆ",
            "Government Mother & Child Hospital": "ಸರ್ಕಾರಿ ತಾಯಿ ಮತ್ತು ಮಗು ಆಸ್ಪತ್ರೆ",
            "Government Maternity Hospital": "ಸರ್ಕಾರಿ ಹೆರಿಗೆ ಆಸ್ಪತ್ರೆ",
            "Primary Health Centre": "ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ಕೇಂದ್ರ",
            "Community Health Centre": "ಸಮುದಾಯ ಆರೋಗ್ಯ ಕೇಂದ್ರ",
            "Teaching Hospital": "ಬೋಧನಾ ಆಸ್ಪತ್ರೆ",
            "Blood Bank": "ರಕ್ತ ನಿಧಿ",
            "Blood Centre": "ರಕ್ತ ಕೇಂದ್ರ",
            "Red Cross": "ರೆಡ್ ಕ್ರಾಸ್",
            "Mosale Hosahalli": "ಮೊಸಳೆ ಹೊಸಹಳ್ಳಿ",
            "Shravanabelagola": "ಶ್ರವಣಬೆಳಗೊಳ",
            "Holenarasipura": "ಹೊಳೆನರಸೀಪುರ",
            "Channarayapatna": "ಚನ್ನರಾಯಪಟ್ಟಣ",
            "Sakaleshpura": "ಸಕಲೇಶಪುರ",
            "Channapatna": "ಚನ್ನಪಟ್ಟಣ",
            "Kanakapura": "ಕನಕಪುರ",
            "Ramanagara": "ರಾಮನಗರ",
            "Arkalgud": "ಅರಕಲಗೂಡು",
            "Arsikere": "ಅರಸೀಕೆರೆ",
            "Harohalli": "ಹರೋಹಳ್ಳಿ",
            "Arehalli": "ಅರೆಹಳ್ಳಿ",
            "Kootagal": "ಕೂಟಗಲ್",
            "Kodihalli": "ಕೋಡಿಹಳ್ಳಿ",
            "Maralavadi": "ಮರಳವಾಡಿ",
            "Banavara": "ಬಾಣಾವರ",
            "Halebidu": "ಹಳೇಬೀಡು",
            "Konanur": "ಕೊಣನೂರು",
            "Magadi": "ಮಾಗಡಿ",
            "Hassan": "ಹಾಸನ",
            "Dudda": "ದುದ್ದ",
            "Palya": "ಪಾಲ್ಯ",
            "Belur": "ಬೇಲೂರು",
            "Bidadi": "ಬಿಡದಿ",
            "Akkur": "ಅಕ್ಕೂರು",
            "Solur": "ಸೋಲೂರು",
            "Alur": "ಆಲೂರು",
            "Hobli": "ಹೋಬಳಿ",
            "Hospital Road": "ಆಸ್ಪತ್ರೆ ರಸ್ತೆ",
            "B.M. Road": "ಬಿ.ಎಂ. ರಸ್ತೆ",
            "Sri Chamarajendra Hospital Road": "ಶ್ರೀ ಚಾಮರಾಜೇಂದ್ರ ಆಸ್ಪತ್ರೆ ರಸ್ತೆ",
            "HIMS": "ಹಿಮ್ಸ್",
            "PHC": "ಪ್ರಾ.ಆ.ಕೇಂ.",
            "CHC": "ಸ.ಆ.ಕೇಂ.",
            "Taluk": "ತಾಲೂಕು",
            "District": "ಜಿಲ್ಲೆ",
            "Road": "ರಸ್ತೆ"
        }
    };

    const I18N = {
        en: {
            brand_title: "GovHospital Connect",
            brand_sub: "Hassan & Ramanagara • Govt. Hospitals & Blood Banks",
            strip_label: "Emergency Helplines:",
            strip_amb: "Ambulance",
            strip_health: "Health Helpline",
            strip_police: "Police",
            call_108: "Call 108",
            call_104: "Call 104",
            footer_about: "Citizen-focused healthcare discovery portal for Hassan and Ramanagara districts in Karnataka. Blood bank unit counts are shown only when verified; unverified entries prompt phone confirmation.",
            footer_contacts: "Emergency & Support Contacts",
            footer_amb: "Ambulance (Emergency):",
            footer_health: "State Health Helpline:",
            footer_police: "Integrated Emergency Response:",
            footer_blood_note: "Confirm urgent blood availability directly by phone before travel",
            footer_bottom: "GovHospital Connect • Hassan & Ramanagara Districts • Always verify urgent blood availability by phone.",
            nav_hospitals: "🏥 Hospitals",
            nav_blood_banks: "🩸 Blood Banks",
            nav_map: "🗺️ Map",
            nav_free_care: "🛡️ Free Care",
            nav_admin_login: "Admin Login",
            nav_admin_panel: "Admin Panel",
            nav_logout: "Logout",
            hero_pill: "✨ Karnataka Public Healthcare & Blood Centre Network",
            hero_districts: "Hassan & Ramanagara",
            hero_maps: "Google Maps Turn-by-Turn",
            hero_title: "GovHospital Connect",
            hero_lead: "Browse government hospitals by district and taluk or switch directly to the blood bank directory with Google Maps directions.",
            tab_hospitals: "🏥 Government Hospitals",
            tab_blood_banks: "🩸 Blood Bank Directory",
            tab_map: "🗺️ Live District Map",
            tab_free_care: "🛡️ Free Healthcare Guide",
            eyebrow_hospitals: "PAGE 1 OF 4 • VERIFIED FACILITIES",
            hospitals_heading: "Government Hospitals Directory",
            next_blood_banks: "Next: Blood Bank Directory →",
            label_district: "1. Select District",
            opt_all_districts: "All Districts (Hassan & Ramanagara)",
            label_taluk: "2. Select Taluk",
            opt_all_taluks: "All Taluks",
            label_search_hospital: "3. Search Hospital Name",
            search_placeholder: "e.g., HIMS, Arsikere, Channapatna...",
            btn_search_hospitals: "🔍 Search Hospitals",
            eyebrow_blood_banks: "PAGE 2 OF 4 • EMERGENCY BLOOD CENTRES",
            blood_heading: "Blood Bank Directory (Government & Non-Government)",
            blood_sub: "Stock counts appear only when verified from an official source. Unverified entries require phone confirmation.",
            prev_hospitals: "← Back to Hospitals",
            label_ownership: "2. Filter by Type",
            opt_all_types: "All (Government & Non-Government)",
            opt_govt_only: "Government Only",
            opt_nongovt_only: "Non-Government Only",
            label_blood_group: "3. Highlight Blood Group",
            opt_all_groups: "All 8 Groups",
            next_map: "Next Page: Live District Map →",
            eyebrow_map: "PAGE 3 OF 4 • LIVE GEOLOCATION",
            map_heading: "District Healthcare & Blood Bank Map",
            map_sub: "Click any hospital or blood centre pin to view details and open Google Maps turn-by-turn directions.",
            legend_hospital: "Govt. Hospital",
            legend_blood: "Blood Bank",
            prev_blood_banks: "← Previous: Blood Bank Directory",
            next_free_care: "Next Page: Free Healthcare Guide →",
            eyebrow_free_care: "PAGE 4 OF 4 • CITIZEN ENTITLEMENTS",
            free_heading: "Free & Subsidised Government Healthcare",
            free_sub: "Service availability varies by facility tier (District Hospital vs. Taluk Hospital vs. PHC).",
            fc_1_t: "Free Outpatient Consultation",
            fc_1_d: "Available across PHCs, CHCs, Taluk, and District Hospitals in Karnataka with nominal or zero registration fees.",
            fc_2_t: "Essential Free Medicines",
            fc_2_d: "Essential generic drugs are dispensed free at hospital pharmacies under state supply guidelines.",
            fc_3_t: "Diagnostic & Lab Tests",
            fc_3_d: "Basic lab screening and imaging (at higher facilities) are available free or at subsidised rates.",
            fc_4_t: "Free Hospital Admission (IPD)",
            fc_4_d: "General ward beds and inpatient nursing care are provided free at government hospitals.",
            fc_5_t: "Cashless Surgery (AB-ArK)",
            fc_5_d: "Eligible BPL households receive coverage under Ayushman Bharat – Arogya Karnataka.",
            fc_6_t: "24×7 Emergency & Maternal Care",
            fc_6_d: "Round-the-clock casualty support, 108 ambulance access, and maternal care support.",
            prev_map: "← Previous: Live District Map",
            back_hospitals: "Back to Page 1: Government Hospitals →",
            showing_hospitals: (count, talukLabel) => `Showing ${count} government hospital(s) in ${talukLabel}`,
            no_hospitals: (talukLabel) => `No government hospitals found for ${talukLabel}. You can add more via the Admin Dashboard.`,
            no_blood_banks: "No blood banks found for the selected filter.",
            contact_label: "Contact:",
            details_btn: "Details",
            directions_btn: "🗺️ Directions (Google Maps)",
            maps_btn: "🗺️ Google Maps Directions",
            verified_units: (units) => `${units ?? 0} units (Verified)`,
            verify_call: "Verify via call",
            gov_label: "Government",
            nongov_label: "Non-Government",
            district_suffix: "District",
            taluk_suffix: "Taluk",
            all_taluks_label: "All Taluks",
            default_category: "Government Hospital"
        },
        hi: {
            brand_title: "सरकारी अस्पताल कनेक्ट",
            brand_sub: "हासन और रामनगर • सरकारी अस्पताल एवं ब्लड बैंक",
            strip_label: "आपातकालीन हेल्पलाइन:",
            strip_amb: "एम्बुलेंस",
            strip_health: "स्वास्थ्य हेल्पलाइन",
            strip_police: "पुलिस",
            call_108: "कॉल १०८",
            call_104: "कॉल १०४",
            footer_about: "कर्नाटक के हासन और रामनगर ज़िलों के लिए नागरिक स्वास्थ्य सेवा पोर्टल। रक्त की संख्या केवल सत्यापित होने पर दिखाई जाती है।",
            footer_contacts: "आपातकालीन एवं सहायता संपर्क",
            footer_amb: "एम्बुलेंस (आपातकालीन):",
            footer_health: "राज्य स्वास्थ्य हेल्पलाइन:",
            footer_police: "एकीकृत आपातकालीन सेवा:",
            footer_blood_note: "यात्रा से पहले फ़ोन पर रक्त उपलब्धता की पुष्टि अवश्य करें",
            footer_bottom: "सरकारी अस्पताल कनेक्ट • हासन और रामनगर ज़िले • रक्त उपलब्धता की पुष्टि फ़ोन से करें।",
            nav_hospitals: "🏥 अस्पताल",
            nav_blood_banks: "🩸 ब्लड बैंक",
            nav_map: "🗺️ मानचित्र",
            nav_free_care: "🛡️ निःशुल्क सेवा",
            nav_admin_login: "एडमिन लॉगिन",
            nav_admin_panel: "एडमिन पैनल",
            nav_logout: "लॉगआउट",
            hero_pill: "✨ कर्नाटक सार्वजनिक स्वास्थ्य एवं ब्लड सेंटर नेटवर्क",
            hero_districts: "हासन और रामनगर",
            hero_maps: "मानचित्र दिशा-निर्देश",
            hero_title: "सरकारी अस्पताल कनेक्ट",
            hero_lead: "ज़िला और तालुक के अनुसार सरकारी अस्पताल देखें या सीधे ब्लड बैंक निर्देशिका और दिशा-निर्देश खोलें।",
            tab_hospitals: "🏥 सरकारी अस्पताल",
            tab_blood_banks: "🩸 ब्लड बैंक निर्देशिका",
            tab_map: "🗺️ लाइव ज़िला मानचित्र",
            tab_free_care: "🛡️ निःशुल्क स्वास्थ्य मार्गदर्शिका",
            eyebrow_hospitals: "पृष्ठ १ / ४ • सत्यापित केंद्र",
            hospitals_heading: "सरकारी अस्पताल निर्देशिका",
            next_blood_banks: "अगला: ब्लड बैंक निर्देशिका →",
            label_district: "१. ज़िला चुनें",
            opt_all_districts: "सभी ज़िले (हासन और रामनगर)",
            label_taluk: "२. तालुक चुनें",
            opt_all_taluks: "सभी तालुक",
            label_search_hospital: "३. अस्पताल का नाम खोजें",
            search_placeholder: "जैसे: हासन, अरसिकेरे, चन्नपटना...",
            btn_search_hospitals: "🔍 अस्पताल खोजें",
            eyebrow_blood_banks: "पृष्ठ २ / ४ • आपातकालीन ब्लड केंद्र",
            blood_heading: "ब्लड बैंक निर्देशिका (सरकारी और गैर-सरकारी)",
            blood_sub: "रक्त उपलब्धता केवल आधिकारिक पुष्टि होने पर दिखती है। असत्यापित विवरण के लिए फ़ोन से पुष्टि करें।",
            prev_hospitals: "← अस्पतालों पर वापस जाएं",
            label_ownership: "२. प्रकार चुनें",
            opt_all_types: "सभी (सरकारी और गैर-सरकारी)",
            opt_govt_only: "केवल सरकारी",
            opt_nongovt_only: "केवल गैर-सरकारी",
            label_blood_group: "३. ब्लड ग्रुप हाइलाइट करें",
            opt_all_groups: "सभी ८ ग्रुप",
            next_map: "अगला पृष्ठ: लाइव ज़िला मानचित्र →",
            eyebrow_map: "पृष्ठ ३ / ४ • लाइव लोकेशन",
            map_heading: "ज़िला अस्पताल एवं ब्लड बैंक मानचित्र",
            map_sub: "किसी भी पिन पर क्लिक करके विवरण देखें और दिशा-निर्देश खोलें।",
            legend_hospital: "सरकारी अस्पताल",
            legend_blood: "ब्लड बैंक",
            prev_blood_banks: "← पिछला: ब्लड बैंक निर्देशिका",
            next_free_care: "अगला पृष्ठ: निःशुल्क स्वास्थ्य मार्गदर्शिका →",
            eyebrow_free_care: "पृष्ठ ४ / ४ • नागरिक सुविधाएं",
            free_heading: "निःशुल्क और रियायती सरकारी स्वास्थ्य सेवाएं",
            free_sub: "सुविधाएं अस्पताल स्तर (ज़िला अस्पताल, तालुक अस्पताल, प्राथमिक स्वास्थ्य केंद्र) के अनुसार अलग हो सकती हैं।",
            fc_1_t: "निःशुल्क ओपीडी परामर्श",
            fc_1_d: "कर्नाटक के प्राथमिक स्वास्थ्य केंद्र, सामुदायिक स्वास्थ्य केंद्र, तालुक और ज़िला अस्पतालों में निःशुल्क या नाममात्र शुल्क पर उपलब्ध।",
            fc_2_t: "आवश्यक निःशुल्क दवाइयां",
            fc_2_d: "राज्य आपूर्ति दिशानिर्देशों के तहत अस्पताल फार्मेसी में आवश्यक दवाइयां निःशुल्क मिलती हैं।",
            fc_3_t: "जांच और लैब टेस्ट",
            fc_3_d: "बुनियादी लैब जांच और स्कैनिंग (उच्च केंद्रों पर) निःशुल्क या रियायती दरों पर उपलब्ध।",
            fc_4_t: "निःशुल्क अस्पताल भर्ती",
            fc_4_d: "सरकारी अस्पतालों में सामान्य वार्ड बेड और नर्सिंग देखभाल निःशुल्क प्रदान की जाती है।",
            fc_5_t: "कैशलेस सर्जरी",
            fc_5_d: "पात्र परिवारों को आयुष्मान भारत – आरोग्य कर्नाटक योजना के तहत लाभ मिलता है।",
            fc_6_t: "२४×७ आपातकालीन एवं मातृ सेवा",
            fc_6_d: "चौबीसों घंटे आपातकालीन सहायता, १०८ एम्बुलेंस सेवा और मातृ देखभाल।",
            prev_map: "← पिछला: लाइव ज़िला मानचित्र",
            back_hospitals: "पृष्ठ १ पर वापस जाएं: सरकारी अस्पताल →",
            showing_hospitals: (count, talukLabel) => `${talukLabel} में ${localizeDigits(count)} सरकारी अस्पताल दिख रहे हैं`,
            no_hospitals: (talukLabel) => `${talukLabel} के लिए कोई सरकारी अस्पताल नहीं मिला।`,
            no_blood_banks: "चुने गए फ़िल्टर के लिए कोई ब्लड बैंक नहीं मिला।",
            contact_label: "संपर्क:",
            details_btn: "विवरण",
            directions_btn: "🗺️ दिशा-निर्देश",
            maps_btn: "🗺️ मानचित्र दिशा-निर्देश",
            verified_units: (units) => `${localizeDigits(units ?? 0)} यूनिट (सत्यापित)`,
            verify_call: "फ़ोन से पुष्टि करें",
            gov_label: "सरकारी",
            nongov_label: "गैर-सरकारी",
            district_suffix: "ज़िला",
            taluk_suffix: "तालुक",
            all_taluks_label: "सभी तालुक",
            default_category: "सरकारी अस्पताल"
        },
        kn: {
            brand_title: "ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆ ಸಂಪರ್ಕ",
            brand_sub: "ಹಾಸನ ಮತ್ತು ರಾಮನಗರ • ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆಗಳು ಮತ್ತು ರಕ್ತ ನಿಧಿಗಳು",
            strip_label: "ತುರ್ತು ಸಹಾಯವಾಣಿ:",
            strip_amb: "ಆಂಬ್ಯುಲೆನ್ಸ್",
            strip_health: "ಆರೋಗ್ಯ ಸಹಾಯವಾಣಿ",
            strip_police: "ಪೊಲೀಸ್",
            call_108: "ಕರೆ ೧೦೮",
            call_104: "ಕರೆ ೧೦೪",
            footer_about: "ಕರ್ನಾಟಕದ ಹಾಸನ ಮತ್ತು ರಾಮನಗರ ಜಿಲ್ಲೆಗಳ ನಾಗರಿಕ ಆರೋಗ್ಯ ಸೇವಾ ಪೋರ್ಟಲ್. ದೃಢೀಕರಿಸಿದಾಗ ಮಾತ್ರ ರಕ್ತದ ದಾಸ್ತಾನು ತೋರಿಸಲಾಗುತ್ತದೆ.",
            footer_contacts: "ತುರ್ತು ಮತ್ತು ಬೆಂಬಲ ಸಂಪರ್ಕಗಳು",
            footer_amb: "ಆಂಬ್ಯುಲೆನ್ಸ್ (ತುರ್ತು):",
            footer_health: "ರಾಜ್ಯ ಆರೋಗ್ಯ ಸಹಾಯವಾಣಿ:",
            footer_police: "ಸಮಗ್ರ ತುರ್ತು ಸೇವೆ:",
            footer_blood_note: "ಪ್ರಯಾಣಕ್ಕೂ ಮೊದಲು ಕರೆ ಮಾಡಿ ರಕ್ತದ ಲಭ್ಯತೆಯನ್ನು ಖಚಿತಪಡಿಸಿ",
            footer_bottom: "ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆ ಸಂಪರ್ಕ • ಹಾಸನ ಮತ್ತು ರಾಮನಗರ ಜಿಲ್ಲೆಗಳು • ತುರ್ತು ರಕ್ತ ಲಭ್ಯತೆಯನ್ನು ಕರೆ ಮಾಡಿ ಖಚಿತಪಡಿಸಿ.",
            nav_hospitals: "🏥 ಆಸ್ಪತ್ರೆಗಳು",
            nav_blood_banks: "🩸 ರಕ್ತ ನಿಧಿಗಳು",
            nav_map: "🗺️ ನಕ್ಷೆ",
            nav_free_care: "🛡️ ಉಚಿತ ಸೇವೆ",
            nav_admin_login: "ಅಡ್ಮಿನ್ ಲಾಗಿನ್",
            nav_admin_panel: "ಅಡ್ಮಿನ್ ಪ್ಯಾನೆಲ್",
            nav_logout: "ಲಾಗ್ ಔಟ್",
            hero_pill: "✨ ಕರ್ನಾಟಕ ಸಾರ್ವಜನಿಕ ಆರೋಗ್ಯ ಮತ್ತು ರಕ್ತ ಕೇಂದ್ರ ಜಾಲ",
            hero_districts: "ಹಾಸನ ಮತ್ತು ರಾಮನಗರ",
            hero_maps: "ನಕ್ಷೆ ಮಾರ್ಗದರ್ಶನ",
            hero_title: "ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆ ಸಂಪರ್ಕ",
            hero_lead: "ಜಿಲ್ಲೆ ಮತ್ತು ತಾಲೂಕುವಾರು ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆಗಳನ್ನು ವೀಕ್ಷಿಸಿ ಅಥವಾ ರಕ್ತ ನಿಧಿ ವಿಭಾಗ ಮತ್ತು ನಕ್ಷೆ ಮಾರ್ಗದರ್ಶನಕ್ಕೆ ಬದಲಾಯಿಸಿ.",
            tab_hospitals: "🏥 ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆಗಳು",
            tab_blood_banks: "🩸 ರಕ್ತ ನಿಧಿ ಪಟ್ಟಿ",
            tab_map: "🗺️ ಲೈವ್ ಜಿಲ್ಲಾ ನಕ್ಷೆ",
            tab_free_care: "🛡️ ಉಚಿತ ಆರೋಗ್ಯ ಮಾರ್ಗದರ್ಶಿ",
            eyebrow_hospitals: "ಪುಟ ೧ / ೪ • ದೃಢೀಕೃತ ಕೇಂದ್ರಗಳು",
            hospitals_heading: "ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆಗಳ ಪಟ್ಟಿ",
            next_blood_banks: "ಮುಂದಿನದು: ರಕ್ತ ನಿಧಿ ಪಟ್ಟಿ →",
            label_district: "೧. ಜಿಲ್ಲೆ ಆಯ್ಕೆಮಾಡಿ",
            opt_all_districts: "ಎಲ್ಲಾ ಜಿಲ್ಲೆಗಳು (ಹಾಸನ ಮತ್ತು ರಾಮನಗರ)",
            label_taluk: "೨. ತಾಲೂಕು ಆಯ್ಕೆಮಾಡಿ",
            opt_all_taluks: "ಎಲ್ಲಾ ತಾಲೂಕುಗಳು",
            label_search_hospital: "೩. ಆಸ್ಪತ್ರೆಯ ಹೆಸರು ಹುಡುಕಿ",
            search_placeholder: "ಉದಾ: ಹಾಸನ, ಅರಸೀಕೆರೆ, ಚನ್ನಪಟ್ಟಣ...",
            btn_search_hospitals: "🔍 ಆಸ್ಪತ್ರೆ ಹುಡುಕಿ",
            eyebrow_blood_banks: "ಪುಟ ೨ / ೪ • ತುರ್ತು ರಕ್ತ ಕೇಂದ್ರಗಳು",
            blood_heading: "ರಕ್ತ ನಿಧಿ ಪಟ್ಟಿ (ಸರ್ಕಾರಿ ಮತ್ತು ಸರ್ಕಾರೇತರ)",
            blood_sub: "ಅಧಿಕೃತ ದೃಢೀಕರಣವಿದ್ದಾಗ ಮಾತ್ರ ರಕ್ತದ ದಾಸ್ತಾನು ತೋರಿಸಲಾಗುತ್ತದೆ. ದೃಢೀಕರಿಸದ ವಿವರಗಳಿಗೆ ಕರೆ ಮಾಡಿ ಖಚಿತಪಡಿಸಿ.",
            prev_hospitals: "← ಆಸ್ಪತ್ರೆಗಳಿಗೆ ಹಿಂತಿರುಗಿ",
            label_ownership: "೨. ವಿಧ ಆಯ್ಕೆಮಾಡಿ",
            opt_all_types: "ಎಲ್ಲಾ (ಸರ್ಕಾರಿ ಮತ್ತು ಸರ್ಕಾರೇತರ)",
            opt_govt_only: "ಸರ್ಕಾರಿ ಮಾತ್ರ",
            opt_nongovt_only: "ಸರ್ಕಾರೇತರ ಮಾತ್ರ",
            label_blood_group: "೩. ರಕ್ತದ ಗುಂಪು ಹೈಲೈಟ್ ಮಾಡಿ",
            opt_all_groups: "ಎಲ್ಲಾ ೮ ಗುಂಪುಗಳು",
            next_map: "ಮುಂದಿನ ಪುಟ: ಲೈವ್ ಜಿಲ್ಲಾ ನಕ್ಷೆ →",
            eyebrow_map: "ಪುಟ ೩ / ೪ • ಲೈವ್ ಸ್ಥಳ",
            map_heading: "ಜಿಲ್ಲಾ ಆಸ್ಪತ್ರೆ ಮತ್ತು ರಕ್ತ ನಿಧಿ ನಕ್ಷೆ",
            map_sub: "ವಿವರ ನೋಡಲು ಮತ್ತು ನಕ್ಷೆ ದಾರಿ ತೆರೆಯಲು ಯಾವುದೇ ಪಿನ್ ಕ್ಲಿಕ್ ಮಾಡಿ.",
            legend_hospital: "ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆ",
            legend_blood: "ರಕ್ತ ನಿಧಿ",
            prev_blood_banks: "← ಹಿಂದಿನದು: ರಕ್ತ ನಿಧಿ ಪಟ್ಟಿ",
            next_free_care: "ಮುಂದಿನ ಪುಟ: ಉಚಿತ ಆರೋಗ್ಯ ಮಾರ್ಗದರ್ಶಿ →",
            eyebrow_free_care: "ಪುಟ ೪ / ೪ • ನಾಗರಿಕ ಸೌಲಭ್ಯಗಳು",
            free_heading: "ಉಚಿತ ಮತ್ತು ರಿಯಾಯಿತಿ ಸರ್ಕಾರಿ ಆರೋಗ್ಯ ಸೇವೆಗಳು",
            free_sub: "ಸೇವೆಗಳು ಆಸ್ಪತ್ರೆಯ ಹಂತಕ್ಕೆ (ಜಿಲ್ಲಾ ಆಸ್ಪತ್ರೆ, ತಾಲೂಕು ಆಸ್ಪತ್ರೆ, ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ಕೇಂದ್ರ) ಅನುಗುಣವಾಗಿ ಬದಲಾಗುತ್ತವೆ.",
            fc_1_t: "ಉಚಿತ ಹೊರರೋಗಿ ಸಮಾಲೋಚನೆ",
            fc_1_d: "ಕರ್ನಾಟಕದ ಪ್ರಾಥಮಿಕ ಆರೋಗ್ಯ ಕೇಂದ್ರ, ಸಮುದಾಯ ಆರೋಗ್ಯ ಕೇಂದ್ರ, ತಾಲೂಕು ಮತ್ತು ಜಿಲ್ಲಾ ಆಸ್ಪತ್ರೆಗಳಲ್ಲಿ ಉಚಿತ ಅಥವಾ ಕನಿಷ್ಠ ಶುಲ್ಕದಲ್ಲಿ ಲಭ್ಯ.",
            fc_2_t: "ಅಗತ್ಯ ಉಚಿತ ಔಷಧಗಳು",
            fc_2_d: "ಸರ್ಕಾರಿ ಮಾರ್ಗಸೂಚಿಯಂತೆ ಆಸ್ಪತ್ರೆ ಔಷಧಾಲಯಗಳಲ್ಲಿ ಅಗತ್ಯ ಔಷಧಗಳು ಉಚಿತವಾಗಿ ಸಿಗುತ್ತವೆ.",
            fc_3_t: "ಪರೀಕ್ಷೆ ಮತ್ತು ಲ್ಯಾಬ್ ಸೌಲಭ್ಯ",
            fc_3_d: "ಮೂಲ ಲ್ಯಾಬ್ ಪರೀಕ್ಷೆಗಳು ಮತ್ತು ಸ್ಕ್ಯಾನಿಂಗ್ ಉಚಿತ ಅಥವಾ ರಿಯಾಯಿತಿ ದರದಲ್ಲಿ ಲಭ್ಯ.",
            fc_4_t: "ಉಚಿತ ಆಸ್ಪತ್ರೆ ದಾಖಲಾತಿ",
            fc_4_d: "ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆಗಳಲ್ಲಿ ಸಾಮಾನ್ಯ ವಾರ್ಡ್ ಹಾಸಿಗೆ ಮತ್ತು ಶುಶ್ರೂಷೆ ಉಚಿತವಾಗಿ ನೀಡಲಾಗುತ್ತದೆ.",
            fc_5_t: "ನಗದುರಹಿತ ಶಸ್ತ್ರಚಿಕಿತ್ಸೆ",
            fc_5_d: "ಅರ್ಹ ಕುಟುಂಬಗಳಿಗೆ ಆಯುಷ್ಮಾನ್ ಭಾರತ್ – ಆರೋಗ್ಯ ಕರ್ನಾಟಕ ಅಡಿಯಲ್ಲಿ ಸೌಲಭ್ಯ ದೊರೆಯುತ್ತದೆ.",
            fc_6_t: "೨೪×೭ ತುರ್ತು ಮತ್ತು ಮಾತೃ ಸೇವೆ",
            fc_6_d: "ದಿನದ ೨೪ ಗಂಟೆ ತುರ್ತು ನೆರವು, ೧೦೮ ಆಂಬ್ಯುಲೆನ್ಸ್ ಮತ್ತು ಮಾತೃ ಆರೈಕೆ ಬೆಂಬಲ.",
            prev_map: "← ಹಿಂದಿನದು: ಲೈವ್ ಜಿಲ್ಲಾ ನಕ್ಷೆ",
            back_hospitals: "ಪುಟ ೧ ಕ್ಕೆ ಹಿಂತಿರುಗಿ: ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆಗಳು →",
            showing_hospitals: (count, talukLabel) => `${talukLabel} ನಲ್ಲಿ ${localizeDigits(count)} ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆಗಳು ತೋರಿಸಲಾಗುತ್ತಿದೆ`,
            no_hospitals: (talukLabel) => `${talukLabel} ಗೆ ಯಾವುದೇ ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆ ಕಂಡುಬಂದಿಲ್ಲ.`,
            no_blood_banks: "ಆಯ್ದ ಫಿಲ್ಟರ್‌ಗೆ ಯಾವುದೇ ರಕ್ತ ನಿಧಿ ಕಂಡುಬಂದಿಲ್ಲ.",
            contact_label: "ಸಂಪರ್ಕ:",
            details_btn: "ವಿವರಗಳು",
            directions_btn: "🗺️ ದಾರಿ",
            maps_btn: "🗺️ ನಕ್ಷೆ ದಾರಿ",
            verified_units: (units) => `${localizeDigits(units ?? 0)} ಯೂನಿಟ್ (ದೃಢೀಕೃತ)`,
            verify_call: "ಕರೆ ಮಾಡಿ ಖಚಿತಪಡಿಸಿ",
            gov_label: "ಸರ್ಕಾರಿ",
            nongov_label: "ಸರ್ಕಾರೇತರ",
            district_suffix: "ಜಿಲ್ಲೆ",
            taluk_suffix: "ತಾಲೂಕು",
            all_taluks_label: "ಎಲ್ಲಾ ತಾಲೂಕುಗಳು",
            default_category: "ಸರ್ಕಾರಿ ಆಸ್ಪತ್ರೆ"
        }
    };

    let currentLang = localStorage.getItem("ghc_lang") || "en";
    if (!SUPPORTED_LANGS.includes(currentLang)) currentLang = "en";
    let hasSearchedHospitals = false;

    function t(key) {
        return (I18N[currentLang] && I18N[currentLang][key]) || I18N.en[key] || key;
    }

    function localizeDigits(input) {
        const str = String(input ?? "");
        if (currentLang === "hi") {
            const hiMap = ["०", "१", "२", "३", "४", "५", "६", "७", "८", "९"];
            return str.replace(/[0-9]/g, (d) => hiMap[Number(d)]);
        }
        if (currentLang === "kn") {
            const knMap = ["೦", "೧", "೨", "೩", "೪", "೫", "೬", "೭", "೮", "೯"];
            return str.replace(/[0-9]/g, (d) => knMap[Number(d)]);
        }
        return str;
    }

    function locDistrict(name) {
        const entry = DISTRICTS_I18N[name];
        const base = entry ? (entry[currentLang] || entry.en) : (name || "");
        return `${base} ${t("district_suffix")}`.trim();
    }

    function locTaluk(name) {
        const entry = TALUKS_I18N[name];
        const base = entry ? (entry[currentLang] || entry.en) : (name || "");
        return `${base} ${t("taluk_suffix")}`.trim();
    }

    function locCategory(cat) {
        const entry = CATEGORIES_I18N[cat];
        if (entry) return entry[currentLang] || entry.en;
        return currentLang === "en" ? (cat || t("default_category")) : t("default_category");
    }

    function locTitleText(rawText) {
        if (!rawText) return "";
        if (currentLang === "en") return rawText;

        let out = rawText;
        const mapForLang = PHRASE_MAP[currentLang] || {};

        Object.entries(mapForLang).forEach(([enPhrase, targetPhrase]) => {
            const escaped = enPhrase.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
            out = out.replace(new RegExp(escaped, "gi"), targetPhrase);
        });

        out = localizeDigits(out);
        return out;
    }

    function updateDistrictSelectLabels(selectEl) {
        if (!selectEl) return;
        Array.from(selectEl.options).forEach((opt) => {
            const raw = opt.dataset.rawDistrict;
            if (raw) {
                opt.textContent = locDistrict(raw);
            }
        });
    }

    const DISTRICT_TALUKS = {
        Hassan: [
            "Hassan",
            "Alur",
            "Arkalgud",
            "Arsikere",
            "Belur",
            "Channarayapatna",
            "Holenarasipura",
            "Sakaleshpura"
        ],
        Ramanagara: [
            "Ramanagara",
            "Channapatna",
            "Kanakapura",
            "Magadi",
            "Harohalli"
        ]
    };

    const HOSPITAL_TALUK_MAP = {
        "Hassan Institute of Medical Sciences (HIMS) Teaching Hospital": "Hassan",
        "Primary Health Centre (PHC), Dudda": "Hassan",
        "Community Health Centre (CHC), Mosale Hosahalli": "Hassan",
        "Taluk General Hospital, Alur": "Alur",
        "Primary Health Centre (PHC), Palya": "Alur",
        "Taluk General Hospital, Arkalgud": "Arkalgud",
        "Community Health Centre (CHC), Konanur": "Arkalgud",
        "Jayachamarajendra Taluk General Hospital, Arsikere": "Arsikere",
        "Community Health Centre (CHC), Banavara": "Arsikere",
        "Taluk General Hospital, Belur": "Belur",
        "Community Health Centre (CHC), Halebidu": "Belur",
        "Government General Hospital, Channarayapatna": "Channarayapatna",
        "Community Health Centre (CHC), Shravanabelagola": "Channarayapatna",
        "Government General Hospital, Holenarasipura": "Holenarasipura",
        "Government Mother & Child Hospital, Holenarasipura": "Holenarasipura",
        "Crawford Taluk Government Hospital, Sakaleshpura": "Sakaleshpura",
        "Community Health Centre (CHC), Arehalli": "Sakaleshpura",

        "District Hospital, Ramanagara": "Ramanagara",
        "Community Health Centre (CHC), Bidadi": "Ramanagara",
        "Primary Health Centre (PHC), Kootagal": "Ramanagara",
        "Government General Hospital, Channapatna": "Channapatna",
        "Primary Health Centre (PHC), Akkur": "Channapatna",
        "Government General Hospital, Kanakapura": "Kanakapura",
        "Government Maternity Hospital, Kanakapura": "Kanakapura",
        "Primary Health Centre (PHC), Kodihalli": "Kanakapura",
        "Government Taluk Hospital, Magadi": "Magadi",
        "Community Health Centre (CHC), Solur": "Magadi",
        "Community Health Centre (CHC), Harohalli": "Harohalli",
        "Primary Health Centre (PHC), Maralavadi": "Harohalli"
    };

    let allFetchedHospitals = [];
    let currentFilteredHospitals = [];
    let currentBloodBanks = [];
    let mapHospitals = [];
    let mapBloodBanks = [];

    const map = L.map("locatorMap").setView([12.88, 76.68], 8);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors"
    }).addTo(map);

    const markersLayer = L.layerGroup().addTo(map);

    function renderInitialHospitalPrompt() {
        currentFilteredHospitals = [];
        if (hospitalCountText) {
            hospitalCountText.textContent = "Select a district, then click Search Hospitals.";
        }
        if (hospitalsGrid) {
            hospitalsGrid.innerHTML = `<div class="card" style="--i:0"><p>Select a district and click <strong>Search Hospitals</strong> to display matching hospitals.</p></div>`;
        }
        renderMarkers(mapHospitals);
    }

    function applyTranslations() {
        document.documentElement.lang = currentLang;
        if (langSelect && langSelect.value !== currentLang) {
            langSelect.value = currentLang;
        }

        document.querySelectorAll("[data-i18n]").forEach((el) => {
            const key = el.dataset.i18n;
            const val = t(key);
            if (typeof val === "string") {
                el.textContent = val;
            }
        });

        updateDistrictSelectLabels(districtFilter);
        updateDistrictSelectLabels(bloodDistrictFilter);

        if (searchInput) {
            searchInput.placeholder = t("search_placeholder");
        }

        populateTaluksForDistrict(talukFilter.value);
        if (hasSearchedHospitals) {
            renderHospitals();
        } else {
            renderInitialHospitalPrompt();
        }
        renderBloodBanks();
    }

    function setLanguage(nextLang) {
        if (!SUPPORTED_LANGS.includes(nextLang)) return;
        currentLang = nextLang;
        localStorage.setItem("ghc_lang", currentLang);
        applyTranslations();
    }

    window.setLanguage = setLanguage;

    if (langSelect) {
        langSelect.value = currentLang;
        langSelect.addEventListener("change", (e) => {
            setLanguage(e.target.value);
        });
    }

    function switchView(viewName, updateHash = true) {
        const validViews = ["hospitals", "blood-banks", "map", "free-care"];
        const target = validViews.includes(viewName) ? viewName : "hospitals";

        document.querySelectorAll(".app-view").forEach((sec) => {
            sec.classList.toggle("active", sec.id === `view-${target}`);
        });

        document.querySelectorAll(".view-tab").forEach((btn) => {
            btn.classList.toggle("active", btn.dataset.viewTarget === target);
        });

        document.querySelectorAll("[data-nav-view]").forEach((link) => {
            link.classList.toggle("active-nav", link.dataset.navView === target);
        });

        if (updateHash) {
            history.replaceState(null, "", `#${target}`);
        }

        if (target === "map") {
            setTimeout(() => {
                map.invalidateSize();
                renderMarkers(hasSearchedHospitals ? currentFilteredHospitals : mapHospitals);
            }, 60);
        }

        window.scrollTo({ top: 0, behavior: "smooth" });
    }

    document.querySelectorAll("[data-view-target]").forEach((el) => {
        el.addEventListener("click", () => {
            switchView(el.dataset.viewTarget);
        });
    });

    document.querySelectorAll("[data-nav-view]").forEach((link) => {
        link.addEventListener("click", (e) => {
            const target = link.dataset.navView;
            if (document.getElementById(`view-${target}`)) {
                e.preventDefault();
                switchView(target);
            }
        });
    });

    function googleMapsUrl(lat, lng) {
        return `https://www.google.com/maps/dir/?api=1&destination=${lat},${lng}`;
    }

    function getSelectedDistrictRawName() {
        if (!districtFilter.value) return "";
        const opt = districtFilter.options[districtFilter.selectedIndex];
        return (opt && opt.dataset.rawDistrict) ? opt.dataset.rawDistrict : "";
    }

    function populateTaluksForDistrict(preserveValue = "") {
        const dName = getSelectedDistrictRawName();
        const talukWrapper = talukFilter ? talukFilter.closest(".filter-group, .form-group, .field, div") : null;

        if (!dName || !DISTRICT_TALUKS[dName]) {
            talukFilter.innerHTML = `<option value="">${t("opt_all_taluks")}</option>`;
            talukFilter.value = "";
            talukFilter.disabled = true;
            if (talukWrapper && talukWrapper !== hospitalsGrid) {
                talukWrapper.style.display = "none";
            }
            return;
        }

        talukFilter.disabled = false;
        if (talukWrapper && talukWrapper !== hospitalsGrid) {
            talukWrapper.style.display = "";
        }

        const taluks = DISTRICT_TALUKS[dName];
        talukFilter.innerHTML = `<option value="">${t("opt_all_taluks")}</option>`;
        taluks.forEach((tName) => {
            const opt = document.createElement("option");
            opt.value = tName;
            opt.textContent = locTaluk(tName);
            talukFilter.appendChild(opt);
        });

        if (preserveValue && taluks.includes(preserveValue)) {
            talukFilter.value = preserveValue;
        } else {
            talukFilter.value = "";
        }
    }

    function extractTaluk(hospital) {
        if (hospital.name && HOSPITAL_TALUK_MAP[hospital.name]) {
            return HOSPITAL_TALUK_MAP[hospital.name];
        }

        const text = `${hospital.name || ""} ${hospital.address || ""}`.toLowerCase();
        const dName = hospital.district_name;
        const candidates = (DISTRICT_TALUKS[dName] || Object.values(DISTRICT_TALUKS).flat())
            .slice()
            .sort((a, b) => b.length - a.length);

        for (const tName of candidates) {
            const tl = tName.toLowerCase();
            const regex = new RegExp(`\\b${tl}\\b`, "i");
            if (regex.test(text)) {
                if (tl === dName.toLowerCase() && new RegExp(`${tl}\\s+district`, "i").test(text)) {
                    const otherMatch = candidates.find(
                        (other) => other.toLowerCase() !== tl && new RegExp(`\\b${other.toLowerCase()}\\b`, "i").test(text)
                    );
                    if (otherMatch) return otherMatch;
                }
                return tName;
            }
        }

        return dName || "Unknown";
    }

    function renderMarkers(hospitalsToShow) {
        markersLayer.clearLayers();
        const bounds = [];

        const hospitalList = Array.isArray(hospitalsToShow) && hospitalsToShow.length > 0
            ? hospitalsToShow
            : mapHospitals;

        const bloodBankList = mapBloodBanks.length > 0 ? mapBloodBanks : currentBloodBanks;

        hospitalList.forEach((h) => {
            const lat = Number(h.latitude);
            const lng = Number(h.longitude);
            if (Number.isFinite(lat) && Number.isFinite(lng) && lat !== 0 && lng !== 0) {
                const marker = L.circleMarker([lat, lng], {
                    radius: 9,
                    fillColor: "#0284c7",
                    color: "#ffffff",
                    weight: 2,
                    opacity: 1,
                    fillOpacity: 0.92
                });

                marker.bindPopup(`
                    <strong>${locTitleText(h.name)}</strong><br>
                    <span>${locDistrict(h.district_name)} • ${locCategory(h.category)}</span><br>
                    <small>${locTitleText(h.address)}</small><br><br>
                    <a href="/hospital/${h.id}">${t("details_btn")}</a> &nbsp;|&nbsp;
                    <a href="${googleMapsUrl(lat, lng)}" target="_blank" rel="noopener">${t("maps_btn")}</a>
                `);
                marker.addTo(markersLayer);
                bounds.push([lat, lng]);
            }
        });

        bloodBankList.forEach((b) => {
            const lat = Number(b.latitude);
            const lng = Number(b.longitude);
            if (Number.isFinite(lat) && Number.isFinite(lng) && lat !== 0 && lng !== 0) {
                const ownLabel = b.ownership === "Government" ? t("gov_label") : t("nongov_label");
                const marker = L.circleMarker([lat, lng], {
                    radius: 9,
                    fillColor: "#dc2626",
                    color: "#ffffff",
                    weight: 2,
                    opacity: 1,
                    fillOpacity: 0.92
                });

                marker.bindPopup(`
                    <strong>🩸 ${locTitleText(b.name)}</strong><br>
                    <span>${locDistrict(b.district_name)} • ${ownLabel}</span><br>
                    <small>${locTitleText(b.address)}</small><br><br>
                    <a href="${googleMapsUrl(lat, lng)}" target="_blank" rel="noopener">${t("maps_btn")}</a>
                `);
                marker.addTo(markersLayer);
                bounds.push([lat, lng]);
            }
        });

        if (bounds.length > 0) {
            map.fitBounds(bounds, { padding: [35, 35], maxZoom: 12 });
        }
    }

    function renderHospitals() {
        const selectedTaluk = talukFilter.value.trim().toLowerCase();
        const searchTerm = searchInput.value.trim().toLowerCase();

        const filtered = allFetchedHospitals.filter((h) => {
            const hTaluk = extractTaluk(h).toLowerCase();
            if (selectedTaluk && hTaluk !== selectedTaluk) {
                return false;
            }
            if (searchTerm) {
                const hay = `${h.name} ${locTitleText(h.name)} ${h.address} ${locTitleText(h.address)} ${h.category} ${hTaluk} ${locTaluk(extractTaluk(h))}`.toLowerCase();
                if (!hay.includes(searchTerm)) return false;
            }
            return true;
        });

        currentFilteredHospitals = filtered;
        const talukLabel = talukFilter.value
            ? locTaluk(talukFilter.value)
            : t("all_taluks_label");

        hospitalCountText.textContent = t("showing_hospitals")(filtered.length, talukLabel);

        if (filtered.length === 0) {
            hospitalsGrid.innerHTML = `<div class="card" style="--i:0"><p>${t("no_hospitals")(talukLabel)}</p></div>`;
            renderMarkers(mapHospitals);
            return;
        }

        hospitalsGrid.innerHTML = filtered.map((h, idx) => {
            const talukName = extractTaluk(h);
            const pinStr = h.pincode ? ` - ${localizeDigits(h.pincode)}` : "";
            return `
                <article class="hospital-card" style="--i:${Math.min(idx, 12)}">
                    <div>
                        <div class="badges-row">
                            <span class="badge badge-blue">${locDistrict(h.district_name)}</span>
                            <span class="badge badge-teal">${locTaluk(talukName)}</span>
                            <span class="badge badge-blue">${locCategory(h.category)}</span>
                        </div>
                        <h3>${locTitleText(h.name)}</h3>
                        <p class="muted-text">${locTitleText(h.address)}${pinStr}</p>
                        <p class="contact-line"><strong>${t("contact_label")}</strong> ${locTitleText(h.phone)}</p>
                    </div>
                    <div class="card-actions" style="margin-top: 1rem; display: flex; gap: 0.6rem; flex-wrap: wrap;">
                        <a href="/hospital/${h.id}" class="btn btn-sm btn-outline">${t("details_btn")}</a>
                        <a href="${googleMapsUrl(h.latitude, h.longitude)}" target="_blank" rel="noopener" class="btn btn-sm btn-primary">${t("directions_btn")}</a>
                    </div>
                </article>
            `;
        }).join("");

        renderMarkers(filtered);
    }

    function renderBloodBanks() {
        const selectedBg = bloodGroupFilter.value;
        const selectedOwnership = bloodOwnershipFilter.value;

        const filteredBanks = currentBloodBanks.filter((b) => {
            if (selectedOwnership && b.ownership !== selectedOwnership) {
                return false;
            }
            return true;
        });

        if (!filteredBanks.length) {
            bloodBanksGrid.innerHTML = `<div class="card" style="--i:0"><p>${t("no_blood_banks")}</p></div>`;
            return;
        }

        bloodBanksGrid.innerHTML = filteredBanks.map((b, idx) => {
            const ownershipLabel = b.ownership === "Government" ? t("gov_label") : t("nongov_label");
            const ownershipBadgeClass = b.ownership === "Government" ? "badge-teal" : "badge-warn";

            const stockChips = (b.stock || []).map((s) => {
                const isHighlight = selectedBg && s.blood_group === selectedBg;
                const isVerified = Boolean(s.is_verified);
                const statusText = isVerified
                    ? t("verified_units")(s.units_available)
                    : t("verify_call");

                return `
                    <div class="blood-chip ${isVerified ? "verified" : ""} ${isHighlight ? "highlight" : ""}">
                        <strong>${s.blood_group}</strong>
                        <span>${statusText}</span>
                    </div>
                `;
            }).join("");

            return `
                <article class="blood-card" style="--i:${Math.min(idx, 12)}">
                    <div>
                        <div class="badges-row">
                            <span class="badge ${ownershipBadgeClass}">${ownershipLabel}</span>
                            <span class="badge badge-blue">${locDistrict(b.district_name)}</span>
                        </div>
                        <h3>${locTitleText(b.name)}</h3>
                        <p class="muted-text">${locTitleText(b.address)}</p>
                        <p class="contact-line"><strong>${t("contact_label")}</strong> ${locTitleText(b.phone)}</p>
                        <div class="blood-grid">${stockChips}</div>
                    </div>
                    <div class="card-actions" style="margin-top: 0.75rem; display: flex; gap: 0.6rem; flex-wrap: wrap;">
                        <a href="${googleMapsUrl(b.latitude, b.longitude)}" target="_blank" rel="noopener" class="btn btn-sm btn-primary">${t("maps_btn")}</a>
                    </div>
                </article>
            `;
        }).join("");
    }

    async function fetchMapMarkers() {
        try {
            const res = await fetch("/api/map-markers");
            if (!res.ok) return;
            const data = await res.json();
            mapHospitals = Array.isArray(data.hospitals) ? data.hospitals : [];
            mapBloodBanks = Array.isArray(data.blood_banks) ? data.blood_banks : [];
        } catch (err) {
            console.error("Failed to fetch map markers:", err);
        }
    }

    async function runHospitalSearch() {
        const districtId = districtFilter.value;
        const params = new URLSearchParams();
        if (districtId) params.set("district_id", districtId);

        const res = await fetch(`/api/hospitals?${params.toString()}`);
        allFetchedHospitals = await res.json();
        renderHospitals();
    }

    async function fetchBloodBanks() {
        const params = new URLSearchParams();
        if (bloodDistrictFilter.value) params.set("district_id", bloodDistrictFilter.value);
        if (bloodGroupFilter.value) params.set("blood_group", bloodGroupFilter.value);

        const res = await fetch(`/api/blood-banks?${params.toString()}`);
        currentBloodBanks = await res.json();
        renderBloodBanks();
    }

    districtFilter.addEventListener("change", () => {
        populateTaluksForDistrict("");
        if (hasSearchedHospitals) {
            hasSearchedHospitals = false;
            renderInitialHospitalPrompt();
        }
    });

    searchHospitalsBtn.addEventListener("click", async () => {
        hasSearchedHospitals = true;
        await runHospitalSearch();
    });

    searchInput.addEventListener("keydown", async (e) => {
        if (e.key === "Enter") {
            e.preventDefault();
            hasSearchedHospitals = true;
            await runHospitalSearch();
        }
    });

    bloodDistrictFilter.addEventListener("change", fetchBloodBanks);
    bloodOwnershipFilter.addEventListener("change", renderBloodBanks);
    bloodGroupFilter.addEventListener("change", fetchBloodBanks);

    const initialHash = window.location.hash.replace("#", "");
    if (initialHash) {
        switchView(initialHash, false);
    }

    (async () => {
        populateTaluksForDistrict("");
        await Promise.all([fetchMapMarkers(), fetchBloodBanks()]);
        renderInitialHospitalPrompt();
        applyTranslations();
    })();
});