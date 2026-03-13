import pandas as pd
import pickle
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression

# Load dataset
data = pd.read_csv("../dataset/ClimaView-dataset.csv")

# Features (inputs)
X = data[['relative_humidity_2m','wind_speed_10m']]

# Target (output)
y = data['temperature_2m']

# Split data
X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=0.2)

# Train model
model = LinearRegression()
model.fit(X_train,y_train)

# Save model
with open("weather_model.pkl","wb") as f:
    pickle.dump(model,f)

print("Model trained and saved successfully")