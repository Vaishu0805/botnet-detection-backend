import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
import joblib

print("Loading dataset...")
df = pd.read_csv(r"C:\ml-data\UNSW_NB15_training-set.csv")

features = [
    'dur', 'sbytes', 'dbytes', 'spkts', 'dpkts',
    'ct_src_dport_ltm', 'ct_dst_sport_ltm'
]

X = df[features].copy()
y = df['label']

print("Scaling features...")
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

print("Splitting data...")
X_train, X_test, y_train, y_test = train_test_split(
    X_scaled, y, test_size=0.3, random_state=42
)

print("Training Random Forest...")
model = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)

print("Saving model...")
joblib.dump(model, "botnet_rf_model.pkl")
joblib.dump(scaler, "scaler.pkl")

print("DONE ✅ Model and scaler saved.")