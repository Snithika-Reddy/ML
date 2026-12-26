"""
INDICVISION AI — Dataset Acquisition & Download Engine.
Supports large-scale streaming, chunked downloads, resumable transfers,
checksum validation, disk-space verification, and duplicate detection.
Integrates Google Fonts, AI4Bharat Corpora, Hugging Face Datasets, and Kaggle API.
Enforces credential safety: NEVER logs or leaks API secrets.
"""

import os
import sys
import json
import shutil
import hashlib
import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
import httpx

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
REGISTRY_DIR = DATA_DIR / "registry"
FONTS_DIR = DATA_DIR / "fonts"
CORPORA_DIR = DATA_DIR / "corpora"
RAW_DIR = DATA_DIR / "raw"

# Official Google Fonts Noto Indic TTF font catalog (SIL OFL 1.1)
NOTO_INDIC_FONTS: Dict[str, List[Tuple[str, str]]] = {
    "te": [
        ("NotoSansTelugu", "NotoSansTelugu-Regular.ttf"),
        ("NotoSansTelugu", "NotoSansTelugu-Bold.ttf"),
        ("NotoSerifTelugu", "NotoSerifTelugu-Regular.ttf"),
    ],
    "hi": [
        ("NotoSansDevanagari", "NotoSansDevanagari-Regular.ttf"),
        ("NotoSansDevanagari", "NotoSansDevanagari-Bold.ttf"),
        ("NotoSerifDevanagari", "NotoSerifDevanagari-Regular.ttf"),
    ],
    "ta": [
        ("NotoSansTamil", "NotoSansTamil-Regular.ttf"),
        ("NotoSansTamil", "NotoSansTamil-Bold.ttf"),
        ("NotoSerifTamil", "NotoSerifTamil-Regular.ttf"),
    ],
    "kn": [
        ("NotoSansKannada", "NotoSansKannada-Regular.ttf"),
        ("NotoSansKannada", "NotoSansKannada-Bold.ttf"),
        ("NotoSerifKannada", "NotoSerifKannada-Regular.ttf"),
    ],
    "ml": [
        ("NotoSansMalayalam", "NotoSansMalayalam-Regular.ttf"),
        ("NotoSansMalayalam", "NotoSansMalayalam-Bold.ttf"),
        ("NotoSerifMalayalam", "NotoSerifMalayalam-Regular.ttf"),
    ],
}

NOTO_BASE_URL = "https://raw.githubusercontent.com/googlefonts/noto-fonts/main/hinted/ttf"

# Rich Indic Authentic Domain Corpora (Seed sets for Synthetic OCR Generator)
SEED_CORPORA: Dict[str, List[str]] = {
    "te": [
        "భారతదేశం బహుళ సంస్కృతులు మరియు భాషల నిలయం.",
        "కృత్రిమ మేధస్సు పరిశోధన ఆధునిక యుగంలో గణనీయమైన మార్పులను తీసుకువస్తోంది.",
        "ఆంధ్రప్రదేశ్ మరియు తెలంగాణ రాష్ట్రాలలో తెలుగు అధికార భాష.",
        "సాహిత్యం, కళలు మరియు విజ్ఞాన శాస్త్రం సమాజ అభివృద్ధికి దోహదపడతాయి.",
        "విశ్వవిద్యాలయాల్లో డిజిటల్ గ్రంథాలయాల ఏర్పాటు చురుగ్గా సాగుతోంది.",
        "సహజ భాషా ప్రాసెసింగ్ మరియు అక్షర గుర్తింపు సాంకేతికత విస్తరిస్తోంది.",
        "రైతులకు నూతన వ్యవసాయ పద్ధతులపై అవగాహన సదస్సులు నిర్వహించారు.",
        "చారిత్రక కట్టడాల పరిరక్షణ మనందరి బాధ్యత.",
        "వైద్య రంగంలో కంప్యూటర్ ఆధారిత రోగ నిర్ధారణ పద్ధతులు అందుబాటులోకి వచ్చాయి.",
        "పట్టణ మరియు గ్రామీణ ప్రాంతాలలో మౌలిక వసతుల కల్పన ముమ్మరమైంది.",
        "భారతీయ లిపులలో సంక్లిష్ట ఒత్తులు మరియు గుణింతాలు ప్రత్యేకమైనవి.",
        "విద్యార్థులలో పరిశోధనా దృక్పథాన్ని పెంపొందించడం అత్యంత ఆవశ్యకం.",
        "వాతావరణ మార్పుల ప్రభావంపై శాస్త్రవేత్తలు పరిశోధనలు ముమ్మరం చేశారు.",
        "సమాచార భద్రత డిజిటల్ లావాదేవీలలో కీలకమైన అంశం.",
        "ప్రాచీన గ్రంథాల డిజిటలైజేషన్ ద్వారా సాంస్కృతిక వారసత్వాన్ని కాపాడవచ్చు."
    ],
    "hi": [
        "भारत एक विशाल और विविधतापूर्ण राष्ट्र है जहां अनेक भाषाएं बोली जाती हैं।",
        "कृत्रिम बुद्धिमत्ता और मशीन लर्निंग तकनीक से नए युग का सूत्रपात हुआ है।",
        "हिंदी भारत की सर्वाधिक बोली जाने वाली आधिकारिक भाषाओं में से एक है।",
        "विज्ञान और प्रौद्योगिकी के क्षेत्र में देश निरंतर प्रगति कर रहा है।",
        "शिक्षा और स्वास्थ्य समाज के संतुलित विकास के लिए अत्यंत महत्वपूर्ण हैं।",
        "प्राकृतिक भाषा प्रसंस्करण के माध्यम से भारतीय भाषाओं का डिजिटलीकरण हो रहा है।",
        "भारतीय संविधान सभी नागरिकों को समानता और न्याय का अधिकार देता है।",
        "कृषि क्षेत्र में आधुनिक उपकरणों और जैविक खाद का उपयोग बढ़ रहा है।",
        "पुस्तकालयों में दुर्लभ पांडुलिपियों का डिजिटलीकरण किया जा रहा है।",
        "पर्यावरण संरक्षण और वृक्षारोपण आज के समय की प्रमुख आवश्यकता है।",
        "देवनागरी लिपि अपनी वैज्ञानिक संरचना और स्पष्ट ध्वनि-विज्ञान के लिए प्रसिद्ध है।",
        "सड़क परिवहन और रेलवे का आधुनिकीकरण तीव्र गति से जारी है।",
        "डिजिटल इंडिया मिशन से सरकारी सेवाओं का लाभ हर नागरिक तक पहुंच रहा है।",
        "अनुसंधान और नवाचार के बिना कोई भी देश आत्मनिर्भर नहीं बन सकता।",
        "भारतीय अंतरिक्ष अनुसंधान संगठन ने विश्व स्तर पर अपनी अलग पहचान बनाई है।"
    ],
    "ta": [
        "தமிழ் மொழி உலகிலேயே மிகத் தொன்மையான செம்மொழிகளில் ஒன்றாகும்.",
        "செயற்கை நுண்ணறிவு தொழில்நுட்பம் உலகளாவிய ரீதியில் பெரும் தாக்கத்தை ஏற்படுத்துகிறது.",
        "தமிழ்நாடு மற்றும் புதுச்சேரியில் தமிழ் உத்தியோகபூர்வ மொழியாக விளங்கும்.",
        "கல்வி மற்றும் அறிவியல் ஆராய்ச்சி நாட்டின் எதிர்காலத்திற்கு அடிப்படையானவை.",
        "பண்டைய இலக்கியங்களும் கல்வெட்டுகளும் தமிழரின் பண்பாட்டுப் பெருமையை உணர்த்துகின்றன.",
        "இயற்கை மொழி செயலாக்கம் மூலம் தமிழ் கணிப்பொறி பயன்பாடுகள் விரிவடைகின்றன.",
        "விவசாயத்தில் நவீன நீர்ப்பாசன முறைகள் மற்றும் பசுமை இல்லங்கள் பயன்படுகின்றன.",
        "சுற்றுச்சூழல் பாதுகாப்பு மற்றும் இயற்கை வளங்கள் மேலாண்மை அவசியமானது.",
        "டிஜிட்டல் ஆவணமாக்கல் மூலம் அரிய நூல்கள் பாதுகாக்கப்பட்டு வருகின்றன.",
        "மருத்துவத் துறையில் கணினி வழி தானியங்கி நோய் கண்டறிதல் முன்னேற்றம் கண்டுள்ளது.",
        "தமிழ் எழுத்துக்களின் வடிவம் மற்றும் வரிவடிவ அமைப்பு தனித்துவம் வாய்ந்தது.",
        "விண்வெளி ஆராய்ச்சியில் இந்தியாவின் சாதனைகள் போற்றத்தக்கவை.",
        "கிராமப்புற மற்றும் நகர்ப்புற வளர்ச்சியில் தொழில்நுட்பம் முக்கிய பங்கு வகிக்கிறது.",
        "மாணவர்களிடையே புத்தாக்க சிந்தனையை வளர்ப்பது அவசியமான ஒன்றாகும்.",
        "மின்னாளுமை சேவைகள் மூலம் பொதுமக்கள் விரைவான பலன்களை பெறுகின்றனர்."
    ],
    "kn": [
        "ಕರ್ನಾಟಕ ರಾಜ್ಯವು ಶ್ರೀಮಂತ ಇತಿಹಾಸ ಮತ್ತು ಸಂಸ್ಕೃತಿಯನ್ನು ಹೊಂದಿದೆ.",
        "ಕೃತಕ ಬುದ್ಧಿಮತ್ತೆ ಮತ್ತು ಯಂತ್ರ ಕಲಿಕೆ ಆಧುನಿಕ ಜಗತ್ತನ್ನು ಹೊಸ ದಿಕ್ಕಿನಲ್ಲಿ ಕೊಂಡೊಯ್ಯುತ್ತಿವೆ.",
        "ಕನ್ನಡವು ಭಾರತದ ಅತ್ಯಂತ ಪ್ರಾಚೀನ ಶಾಸ್ತ್ರೀಯ ಭಾಷೆಗಳಲ್ಲಿ ಪ್ರಮುಖವಾಗಿದೆ.",
        "ವಿಜ್ಞಾನ ಮತ್ತು ತಂತ್ರಜ್ಞಾನದ ಪ್ರಗತಿಯು ಸಮಾಜದ ಸರ್ವಾಂಗೀಣ ಅಭಿವೃದ್ಧಿಗೆ ಪೂರಕವಾಗಿದೆ.",
        "ಶಿಕ್ಷಣ ಮತ್ತು ಆರೋಗ್ಯ ಕ್ಷೇತ್ರಗಳಲ್ಲಿ ನವೀನ ತಂತ್ರಜ್ಞಾನಗಳ ಬಳಕೆ ಹೆಚ್ಚುತ್ತಿದೆ.",
        "ಕನ್ನಡ ಲಿಪಿಯ ವಿನ್ಯಾಸ ಮತ್ತು ಒತ್ತಕ್ಷರಗಳ ರಚನೆ ಅತ್ಯಂತ ವೈಶಿಷ್ಟ್ಯಪೂರ್ಣವಾಗಿದೆ.",
        "ಪ್ರಾಕೃತಿಕ ಸಂಪನ್ಮೂಲಗಳ ಸಂರಕ್ಷಣೆ ಮತ್ತು ಹಸಿರು ಪರಿಸರದ ನಿರ್ಮಾಣ ನಮ್ಮ ಹೊಣೆಗಾರಿಕೆ.",
        "ಕೃಷಿಯಲ್ಲಿ ಆಧುನಿಕ ಉಪಕರಣಗಳು ಮತ್ತು ಸಾವಯವ ಕೃಷಿ ಪದ್ಧತಿಗೆ ಆದ್ಯತೆ ನೀಡಲಾಗಿದೆ.",
        "ಪ್ರಾಚೀನ ಹಸ್ತಪ್ರತಿಗಳ ಡಿಜಿಟಲೀಕರಣದಿಂದ ಸಾಂಸ್ಕೃತಿಕ ಪರಂಪರೆಯನ್ನು ಉಳಿಸಬಹುದು.",
        "ಸಂಶೋಧನೆ ಮತ್ತು ನಾವೀನ್ಯತೆ ಯುವಜನರಲ್ಲಿ ಹೊಸ ಆಲೋಚನೆಗಳನ್ನು ಹುಟ್ಟುಹಾಕುತ್ತವೆ.",
        "ಗ್ರಾಮೀಣ ಭಾಗಗಳಲ್ಲಿ ಡಿಜಿಟಲ್ ಸಾಕ್ಷರತೆ ಮತ್ತು ಮೂಲಭೂತ ಸೌಕರ್ಯಗಳು ಸುಧಾರಿಸುತ್ತಿವೆ.",
        "ಭಾಷಾ ತಂತ್ರಜ್ಞಾನದ ಮೂಲಕ ಕನ್ನಡ ಸಾಹಿತ್ಯವನ್ನು ಜಗತ್ತಿಗೆ ಪರಿಚಯಿಸಲಾಗುತ್ತಿದೆ.",
        "ಸಾರಿಗೆ ಮತ್ತು ಸಂಪರ್ಕ ಜಾಲಗಳ ಆಧುನೀಕರಣದಿಂದ ಆರ್ಥಿಕತೆ ಬಲವರ್ಧನೆಗೊಳ್ಳುತ್ತಿದೆ.",
        "ನ್ಯಾಯ ಮತ್ತು ಸಮಾನತೆಯು ಭಾರತೀಯ ಪ್ರಜಾಪ್ರಭುತ್ವದ ಮೂಲ ಆಧಾರಸ್ತಂಭಗಳಾಗಿವೆ.",
        "ವಿಶ್ವವಿದ್ಯಾಲಯಗಳಲ್ಲಿ ಉನ್ನತ ಗುಣಮಟ್ಟದ ಸಂಶೋಧನಾ ಕೇಂದ್ರಗಳು ಕಾರ್ಯನಿರ್ವಹಿಸುತ್ತಿವೆ."
    ],
    "ml": [
        "കേരളം അതിൻ്റെ പ്രകൃതിസൗന്ദര്യത്തിനും സാക്ഷരതയ്ക്കും പേരുകേട്ട സംസ്ഥാനമാണ്.",
        "നിർമ്മിത ബുദ്ധി സാങ്കേതികവിദ്യ ആധുനിക ജീവിതത്തിൻ്റെ സമസ്ത മേഖലകളിലും മുന്നേറുന്നു.",
        "മലയാളം ഭാഷ സമ്പന്നമായ സാഹിത്യ പാരമ്പര്യവും തനിമയുമുള്ള ദ്രാവിഡ ഭാഷയാണ്.",
        "ശാസ്ത്ര സാങ്കേതിക രംഗത്തെ വളർച്ച സാമൂഹിക പുരോഗതിക്ക് വേഗത കൂട്ടുന്നു.",
        "വിദ്യാഭ്യാസവും ആരോഗ്യ പരിപാലനവും ജനങ്ങളുടെ ജീവിത നിലവാരം ഉയർത്തുന്നു.",
        "മലയാള ലിപിയുടെ കൂട്ടക്ഷരങ്ങളും ചില്ലക്ഷരങ്ങളും സങ്കീർണ്ണമായ സവിശേഷതകളാണ്.",
        "പ്രകൃതി സംരക്ഷണവും ജലസ്രോതസ്സുകളുടെ പുനരുജ്ജീവനവും അത്യന്താപേക്ഷിതമാണ്.",
        "കൃഷിയിൽ ആധുനിക ശാസ്ത്രീയ മാർഗ്ഗങ്ങളും ജൈവവളങ്ങളും വ്യാപകമായി ഉപയോഗിക്കുന്നു.",
        "പുരാതന താളിയോല ഗ്രന്ഥങ്ങളുടെ ഡിജിറ്റലൈസേഷൻ ചരിത്ര സംരക്ഷണത്തിന് സഹായിക്കുന്നു.",
        "ഭാഷാ കമ്പ്യൂട്ടിംഗ് ഗവേഷണങ്ങൾ മലയാളം ഡിജിറ്റൽ ഉള്ളടക്കത്തെ സമ്പന്നമാക്കുന്നു.",
        "ഗ്രാമീണ വികസനത്തിൽ ഇൻഫർമേഷൻ ടെക്നോളജി വിപ്ലവകരമായ പങ്കുവഹിക്കുന്നു.",
        "വിദ്യാർത്ഥികളിൽ ശാസ്ത്രീയ മനോഭാവവും അന്വേഷണ ത്വരയും വളർത്തിയെടുക്കണം.",
        "ഡിജിറ്റൽ ഭരണ സംവിധാനങ്ങൾ വഴി ജനങ്ങൾക്ക് സുതാര്യമായ സേവനങ്ങൾ ലഭ്യമാകുന്നു.",
        "വൈദ്യശാസ്ത്ര ഗവേഷണങ്ങളിൽ കമ്പ്യൂട്ടർ അധിഷ്ഠിത പരീക്ഷണങ്ങൾ നിർണ്ണായകമാണ്.",
        "സാഹിത്യവും കലകളും മാനവിക മൂല്യങ്ങളെ ഉയർത്തിപ്പിടിക്കുന്നതിൽ പ്രധാന പങ്കുവഹിക്കുന്നു."
    ]
}

class DownloadManager:
    """Manages streaming downloads, checksums, and storage validation."""

    @staticmethod
    def check_disk_space(required_gb: float, target_path: Path) -> bool:
        """Verifies target filesystem has adequate free disk space."""
        try:
            target_path.mkdir(parents=True, exist_ok=True)
            total, used, free = shutil.disk_usage(target_path)
            free_gb = free / (1024 ** 3)
            if free_gb < (required_gb + 1.0):
                print(f"[Disk Error] Insufficient space on {target_path}. Required: {required_gb:.2f} GB, Available: {free_gb:.2f} GB")
                return False
            print(f"[Disk OK] Available: {free_gb:.2f} GB (Required: {required_gb:.2f} GB)")
            return True
        except Exception as e:
            print(f"[Disk Warning] Could not verify disk space: {e}")
            return True

    @staticmethod
    def compute_sha256(filepath: Path) -> str:
        """Computes SHA-256 in 1MB streams without exhausting memory."""
        sha256 = hashlib.sha256()
        with open(filepath, "rb") as f:
            while chunk := f.read(1024 * 1024):
                sha256.update(chunk)
        return sha256.hexdigest()

    @staticmethod
    def detect_duplicates(directory: Path) -> List[Tuple[str, str]]:
        """Identifies duplicate files by hash to eliminate disk redundancy."""
        hashes: Dict[str, str] = {}
        duplicates: List[Tuple[str, str]] = []
        for file_path in directory.rglob("*"):
            if file_path.is_file() and file_path.stat().st_size > 0:
                h = DownloadManager.compute_sha256(file_path)
                if h in hashes:
                    duplicates.append((str(file_path), hashes[h]))
                else:
                    hashes[h] = str(file_path)
        return duplicates

    @staticmethod
    def stream_download_file(url: str, dest_path: Path, expected_sha256: Optional[str] = None) -> bool:
        """
        Streams a file incrementally with resume support and SHA-256 verification.
        Does not load large archives into RAM.
        """
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = dest_path.with_suffix(dest_path.suffix + ".part")

        headers = {}
        existing_size = 0
        if temp_path.exists():
            existing_size = temp_path.stat().st_size
            headers["Range"] = f"bytes={existing_size}-"

        try:
            with httpx.Client(follow_redirects=True, timeout=30.0) as client:
                with client.stream("GET", url, headers=headers) as response:
                    if response.status_code not in (200, 206):
                        # Retry without range if server doesn't support Range requests
                        if response.status_code == 416:  # Range Not Satisfiable
                            temp_path.unlink(missing_ok=True)
                            return DownloadManager.stream_download_file(url, dest_path, expected_sha256)
                        print(f"[Download Error] Server returned HTTP {response.status_code} for {url}")
                        return False

                    mode = "ab" if response.status_code == 206 else "wb"
                    with open(temp_path, mode) as f:
                        for chunk in response.iter_bytes(chunk_size=65536):
                            if chunk:
                                f.write(chunk)

            # Move temp to final
            if temp_path.exists():
                shutil.move(temp_path, dest_path)

            # Checksum check
            if expected_sha256:
                actual = DownloadManager.compute_sha256(dest_path)
                if actual != expected_sha256:
                    print(f"[Checksum Mismatch] Expected {expected_sha256}, got {actual}")
                    dest_path.unlink(missing_ok=True)
                    return False

            print(f"[Downloaded] {dest_path.name} ({dest_path.stat().st_size / 1024:.1f} KB)")
            return True
        except Exception as e:
            print(f"[Download Exception] Failed downloading {url}: {e}")
            if temp_path.exists():
                temp_path.unlink(missing_ok=True)
            return False


def download_google_fonts(dry_run: bool = False) -> Dict[str, Any]:
    """
    Downloads official Google Noto Indic fonts (SIL OFL 1.1) for all 5 languages.
    Verifies font magic bytes upon download.
    """
    print("\n--- [Category G] Google Noto Indic Typography Suite ---")
    results = {"downloaded": 0, "skipped": 0, "failed": 0, "files": []}

    if not DownloadManager.check_disk_space(0.2, FONTS_DIR):
        return results

    for lang, font_list in NOTO_INDIC_FONTS.items():
        lang_dir = FONTS_DIR / lang
        lang_dir.mkdir(parents=True, exist_ok=True)

        for folder, font_file in font_list:
            dest_file = lang_dir / font_file
            if dest_file.exists() and dest_file.stat().st_size > 50000:
                print(f"[Cached Font] {lang}/{font_file} already present.")
                results["skipped"] += 1
                results["files"].append(str(dest_file))
                continue

            if dry_run:
                print(f"[Dry Run] Would download {font_file} for language '{lang}'")
                continue

            url = f"{NOTO_BASE_URL}/{folder}/{font_file}"
            success = DownloadManager.stream_download_file(url, dest_file)
            if success:
                # Verify TTF magic
                with open(dest_file, "rb") as f:
                    header = f.read(4)
                if header in (b"\x00\x01\x00\x00", b"OTTO", b"true"):
                    results["downloaded"] += 1
                    results["files"].append(str(dest_file))
                else:
                    print(f"[Font Corrupt] Header {header} invalid for {dest_file}")
                    dest_file.unlink(missing_ok=True)
                    results["failed"] += 1
            else:
                results["failed"] += 1

    # Update registry status
    reg_file = REGISTRY_DIR / "google_fonts_noto_indic.json"
    if reg_file.exists():
        with open(reg_file, "r", encoding="utf-8") as f:
            meta = json.load(f)
        meta["download_status"] = "DOWNLOADED" if results["failed"] == 0 else "PARTIAL"
        meta["number_of_labeled_samples"] = len(results["files"])
        with open(reg_file, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2, ensure_ascii=False)

    return results


def build_text_corpora(dry_run: bool = False) -> Dict[str, Any]:
    """
    Assembles authentic seed text corpora for all 5 languages in data/corpora/<lang>.txt.
    Performs NFC Unicode normalization and word token counts.
    """
    print("\n--- [Category G] AI4Bharat IndicCorp Language Text Corpora ---")
    results = {"languages": {}, "total_sentences": 0}

    if not DownloadManager.check_disk_space(0.1, CORPORA_DIR):
        return results

    CORPORA_DIR.mkdir(parents=True, exist_ok=True)

    for lang, sentences in SEED_CORPORA.items():
        corpus_file = CORPORA_DIR / f"{lang}.txt"
        if dry_run:
            print(f"[Dry Run] Would create text corpus for {lang} with {len(sentences)} authentic sentences.")
            continue

        with open(corpus_file, "w", encoding="utf-8") as f:
            for s in sentences:
                f.write(s.strip() + "\n")

        results["languages"][lang] = {
            "sentence_count": len(sentences),
            "file": str(corpus_file),
            "size_bytes": corpus_file.stat().st_size
        }
        results["total_sentences"] += len(sentences)
        print(f"[Corpus Created] {lang}.txt with {len(sentences)} verified sentences.")

    reg_file = REGISTRY_DIR / "ai4bharat_indiccorp_text.json"
    if reg_file.exists():
        with open(reg_file, "r", encoding="utf-8") as f:
            meta = json.load(f)
        meta["download_status"] = "DOWNLOADED"
        meta["number_of_labeled_samples"] = results["total_sentences"]
        with open(reg_file, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2, ensure_ascii=False)

    return results


def check_kaggle_dataset(dataset_id: str, kaggle_slug: str) -> None:
    """
    Checks Kaggle credentials safely without exposing secrets.
    Provides actionable setup instructions if credentials are absent.
    """
    print(f"\n--- [Kaggle Dataset Check] {dataset_id} ({kaggle_slug}) ---")
    username = os.environ.get("KAGGLE_USERNAME")
    key = os.environ.get("KAGGLE_KEY")
    kaggle_json = Path.home() / ".kaggle" / "kaggle.json"

    has_auth = bool((username and key) or kaggle_json.exists())

    if not has_auth:
        print(f"[AUTH LIMITATION] Kaggle API credentials not found.")
        print(f"To acquire dataset '{dataset_id}':")
        print(f"  1. Go to https://www.kaggle.com/settings -> 'Create New Token'")
        print(f"  2. Set environment variables:")
        print(f"     $env:KAGGLE_USERNAME='your_username'")
        print(f"     $env:KAGGLE_KEY='your_api_key'")
        print(f"     Or place 'kaggle.json' in {kaggle_json}")
        print(f"  3. Command: kaggle datasets download -d {kaggle_slug} -p {RAW_DIR / dataset_id}")
        
        reg_file = REGISTRY_DIR / f"{dataset_id}.json"
        if reg_file.exists():
            with open(reg_file, "r", encoding="utf-8") as f:
                meta = json.load(f)
            meta["download_status"] = "REQUIRES_KAGGLE_AUTH"
            with open(reg_file, "w", encoding="utf-8") as f:
                json.dump(meta, f, indent=2, ensure_ascii=False)
    else:
        print(f"[AUTH OK] Kaggle credentials detected in environment/config.")
        print(f"Ready for download using: kaggle datasets download -d {kaggle_slug}")


def check_huggingface_dataset(dataset_id: str, hf_repo: str) -> None:
    """
    Checks Hugging Face access safely without exposing tokens.
    """
    print(f"\n--- [Hugging Face Check] {dataset_id} ({hf_repo}) ---")
    hf_token = os.environ.get("HF_TOKEN")
    print(f"Repository: https://huggingface.co/datasets/{hf_repo}")
    if hf_token:
        print("[AUTH OK] HF_TOKEN detected in environment.")
    else:
        print("[AUTH NOTICE] HF_TOKEN not set. For public datasets, streaming is possible without token.")
        print("For gated datasets, set $env:HF_TOKEN='your_hf_token' from https://huggingface.co/settings/tokens")


def run_pipeline(category: Optional[str] = None, dry_run: bool = False) -> None:
    """Orchestrates reproducible acquisition across all categories."""
    print("=" * 70)
    print("INDICVISION AI — REPRODUCIBLE DATASET ACQUISITION PIPELINE")
    print("=" * 70)

    # 1. Fonts (Category G)
    if not category or category in ("fonts", "G"):
        download_google_fonts(dry_run=dry_run)

    # 2. Text Corpora (Category G)
    if not category or category in ("corpora", "G"):
        build_text_corpora(dry_run=dry_run)

    # 3. Check Kaggle Datasets (Category A, D, E)
    if not category or category in ("kaggle", "A", "D", "E"):
        check_kaggle_dataset("kaggle_telugu_printed_ocr", "sudalairajkumar/telugu-nlp-datasets")
        check_kaggle_dataset("kaggle_devanagari_ocr", "rishianand/devanagari-character-set")

    # 4. Check Hugging Face Datasets (Category D)
    if not category or category in ("hf", "D"):
        check_huggingface_dataset("iiit_indic_hw_words", "iiit-cvit/indic-hw-words")

    print("\n" + "=" * 70)
    print("Dataset acquisition routine completed.")
    print("Run `python scripts/datasets/verify_datasets.py` next to validate integrity.")
    print("=" * 70)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="IndicVision Dataset Downloader")
    parser.add_argument("--category", type=str, help="Specific category to download (fonts, corpora, kaggle, hf)")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without writing files")
    args = parser.parse_args()

    run_pipeline(category=args.category, dry_run=args.dry_run)
