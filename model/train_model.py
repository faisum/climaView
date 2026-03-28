import pandas as pd
import pickle
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.preprocessing import StandardScaler

# ---------------- LOAD DATA ----------------
data = pd.read_csv("../dataset/ClimaView-dataset.csv")

print("Dataset shape:", data.shape)
print("Columns available:", data.columns.tolist())

# Check for required columns
required_cols = ['temperature_2m', 'relative_humidity_2m', 'wind_speed_10m']
for col in required_cols:
    if col not in data.columns:
        print(f"Warning: {col} not found in dataset")

# -------- CREATE LABELS --------

def classify_weather(row):
    if row.get('precipitation', 0) > 0:
        return 'Rainy'
    elif row.get('cloudcover', 0) > 70:
        return 'Cloudy'
    elif row.get('shortwave_radiation', 0) > 200:
        return 'Sunny'
    else:
        return 'Clear'


def temp_feeling(temp):
    if temp < 18:
        return 'Cool'
    elif temp < 28:
        return 'Pleasant'
    else:
        return 'Hot'


# Apply labels
data['WeatherCondition'] = data.apply(classify_weather, axis=1)
data['TempFeeling'] = data['temperature_2m'].apply(temp_feeling)

# -------- FEATURE SELECTION --------

# For regression (temperature prediction) - use only 3 features we can get from API
# humidity, wind_speed, and cloud cover
feature_cols = ['relative_humidity_2m', 'wind_speed_10m', 'cloudcover']

X_reg = data[feature_cols]
y_reg = data['temperature_2m']

# Remove any rows with missing values
valid_idx = X_reg.notna().all(axis=1) & y_reg.notna()
X_reg = X_reg[valid_idx]
y_reg = y_reg[valid_idx]

# For classification
X_clf = data[['temperature_2m', 'relative_humidity_2m', 'wind_speed_10m', 'cloudcover', 'precipitation']]
X_clf = X_clf.fillna(0)  # Fill missing values with 0
y_weather = data['WeatherCondition']
y_tempfeel = data['TempFeeling']

# -------- SPLIT DATA --------

# Regression split
Xr_train, Xr_test, yr_train, yr_test = train_test_split(X_reg, y_reg, test_size=0.2, random_state=42)

# Classification split
Xc_train, Xc_test, yw_train, yw_test = train_test_split(X_clf, y_weather, test_size=0.2, random_state=42)
_, _, yt_train, yt_test = train_test_split(X_clf, y_tempfeel, test_size=0.2, random_state=42)

# -------- TRAIN MODELS --------

# Improved Temperature Prediction Model (Random Forest instead of Linear Regression)
model_reg = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42)
model_reg.fit(Xr_train, yr_train)

# Calculate training score
train_score = model_reg.score(Xr_train, yr_train)
test_score = model_reg.score(Xr_test, yr_test)
print(f"Temperature Model - Train Score: {train_score:.4f}, Test Score: {test_score:.4f}")

# Classification Models
model_weather = RandomForestClassifier(n_estimators=100, random_state=42)
model_tempfeel = RandomForestClassifier(n_estimators=100, random_state=42)

model_weather.fit(Xc_train, yw_train)
model_tempfeel.fit(Xc_train, yt_train)

print(f"Weather Model - Train Score: {model_weather.score(Xc_train, yw_train):.4f}")
print(f"TempFeel Model - Train Score: {model_tempfeel.score(Xc_train, yt_train):.4f}")

# -------- SAVE MODELS --------

with open("weather_model.pkl", "wb") as f:
    pickle.dump(model_reg, f)

with open("model_weather.pkl", "wb") as f:
    pickle.dump(model_weather, f)

with open("model_tempfeel.pkl", "wb") as f:
    pickle.dump(model_tempfeel, f)

print("All models trained and saved successfully ✅")