# CafePulse – Café Sales & Business Analytics

CafePulse is a data analytics application designed to help café owners understand sales performance, customer behaviour, and future demand through data processing, SQL analytics, machine learning, and interactive dashboards.

## Features

- **Sales Analytics:** Track revenue, daily sales, and product performance.
- **Customer Segmentation:** Group customers using K-Means clustering.
- **Sales Forecasting:** Predict upcoming sales using Linear Regression.
- **Order Management:** Add new customer orders through the application.
- **Data Refresh:** Process new data and refresh analytics and ML predictions.
- **Interactive Dashboard:** Explore business insights through Streamlit.

## Tech Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Database | MySQL |
| Backend | FastAPI |
| Machine Learning | Scikit-learn, K-Means, Linear Regression |
| Frontend | Streamlit |
| Visualization | Matplotlib, Tableau Public |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Project Architecture

```text
CafePulse/
├── backend/       # FastAPI application and API routes
├── database/      # MySQL database schema
├── data/
│   ├── raw/       # Generated source datasets
│   └── processed/ # Cleaned datasets and ML outputs
├── pipeline/      # Data generation, cleaning and loading
├── ml/            # Customer segmentation and sales forecasting
├── frontend/      # Streamlit dashboard
├── dashboard/     # Dashboard-related exports
├── tests/         # Automated API tests
└── .github/
    └── workflows/ # GitHub Actions CI
```

## Data Pipeline

1. Generate sample café datasets.
2. Clean data by handling duplicates, missing values, invalid records, and inconsistent values.
3. Load cleaned data into MySQL.
4. Perform SQL-based business analysis.
5. Train machine learning models.
6. Display insights through the Streamlit application.

## Machine Learning

### Customer Segmentation
Uses K-Means clustering to group customers based on purchasing frequency, spending, and recency.

### Sales Forecasting
Uses Linear Regression with date-based features to estimate sales for the next seven days.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | API homepage |
| GET | `/health` | Health check |
| GET | `/sales/summary` | Sales summary |
| GET | `/customers/segments` | Customer segments |
| GET | `/sales/forecast` | Sales predictions |
| POST | `/orders/add` | Add a new order |
| POST | `/analytics/refresh` | Refresh analytics |

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Shrushti-Kurve/CafePulse.git
cd CafePulse
```

### 2. Create and activate virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=cafepulse_db
```

Replace the password with your local MySQL password. Never upload `.env` to GitHub.

### 5. Set up the database

Run the SQL commands from `database/schema.sql` using MySQL.

### 6. Generate and process data

```bash
python -m pipeline.generate_data
python -m pipeline.clean_data
python -m pipeline.load_data
```

### 7. Train machine learning models

```bash
python -m ml.segment_customers
python -m ml.predict_sales
```

### 8. Start the backend

```bash
uvicorn backend.app.main:app --reload
```

API documentation: `http://127.0.0.1:8000/docs`

### 9. Start the frontend

Open another terminal:

```bash
cd ~/Desktop/CafePulse
source .venv/bin/activate
streamlit run frontend/app.py
```

## Testing

Run automated tests:

```bash
python -m pytest -v
```

GitHub Actions is configured to run tests on pushes and pull requests.

## Future Improvements

- Deploy the application to a cloud platform.
- Automate scheduled data updates.
- Improve forecasting with additional time-series models.
- Publish interactive Tableau dashboards.

## Author

**Srishti Kurve**

B.Tech – Data Science

GitHub: [Shrushti-Kurve](https://github.com/Shrushti-Kurve)