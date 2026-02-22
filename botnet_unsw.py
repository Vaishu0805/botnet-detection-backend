import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
# ---- Save the trained model and scaler ----
# Load dataset
path = r"C:\ml-data\UNSW_NB15_training-set.csv"
df = pd.read_csv(path)

# Select NetFlow-style features (adjusted to UNSW-NB15 columns)
features = [
    'dur', 'sbytes', 'dbytes', 'spkts', 'dpkts',
    'ct_src_dport_ltm', 'ct_dst_sport_ltm'
]

X = df[features].copy()
y = df['label']   # 0 = normal, 1 = attack

# Split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42
)

# Scale
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# Train Random Forest
model = RandomForestClassifier(n_estimators=150, random_state=42)
model.fit(X_train, y_train)

# Predict
y_pred = model.predict(X_test)

# Results
print("Confusion Matrix:\n", confusion_matrix(y_test, y_pred))
print("\nClassification Report:\n", classification_report(y_test, y_pred))
# ---- Save the trained model and scaler ----
import joblib

joblib.dump(model, "botnet_rf_model.pkl")
joblib.dump(scaler, "scaler.pkl")

print("✅ Model saved as botnet_rf_model.pkl")
print("✅ Scaler saved as scaler.pkl")