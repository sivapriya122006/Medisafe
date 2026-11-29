# 💊 MEDISAFE
### A Fuzzy Logic-Based Bilingual Medicine Reminder and Drug Interaction Checker

MediSafe is a web-based medicine management application designed to help users manage their medication schedules and understand potential drug interaction risks.

The application supports both **English and Tamil**, making medicine management more accessible to bilingual users.

## 🚀 Features

- **User Authentication:** Separate patient and caregiver login.
- **Medicine Management:** Add, update, view and delete medicine details.
- **Medicine Reminders:** Browser-based reminders for scheduled medications.
- **Medication Tracking:** Track medicines as Taken or Missed.
- **Drug Interaction Checking:** Uses Fuzzy Logic to estimate interaction severity between two medicines.
- **Severity Classification:** Displays Safe, Mild or Dangerous risk levels.
- **Bilingual Interface:** Switch between English and Tamil.
- **History Tracking:** View previous medication and interaction records.

## 🧠 Fuzzy Logic Implementation

MediSafe uses the Mamdani Fuzzy Inference System to estimate potential interaction severity.

The system considers interaction-related inputs and produces a severity score from 0 to 10.

### Risk Classification

| Severity Score | Risk Level |
|---|---|
| 0–3 | Safe |
| 4–6 | Mild |
| 7–10 | Dangerous |

*Note: These are application-defined demonstration categories, not clinically validated medical thresholds.*

## 🛠️ Technologies Used

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | SQLite |
| Fuzzy Logic | Scikit-Fuzzy, NumPy |
| Language Support | English and Tamil |

## 📂 Project Structure

```text
MEDISAFE/
│
├── app.py
├── templates/
├── static/
├── database/
├── requirements.txt
└── README.md
```



## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/sivapriya122006/Medisafe.git
```

### 2. Navigate to the project folder

```bash
cd MEDISAFE
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

## 🎯 Project Objective

The main objective of MediSafe is to provide a simple and accessible platform for medication schedule management and preliminary interaction-risk demonstrations through fuzzy logic.

## ⚠️ Disclaimer

MediSafe is an educational project and is not a substitute for professional medical advice, diagnosis or treatment.

Its interaction results are experimental and should not be used to make real medication decisions. Always consult a qualified healthcare professional.

## 👩‍💻 Project Information

**Project Name:** MediSafe

**Domain:** Artificial Intelligence and Machine Learning + Web Development

**Project Type:** Academic Micro Project

---

⭐ If you find this project interesting, feel free to explore the repository!
