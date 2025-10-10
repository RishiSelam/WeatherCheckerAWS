import argparse
df[f'temp_lag_{lag}'] = df['temp'].shift(lag)
df['hour'] = df['dt'].dt.hour
df['dayofyear'] = df['dt'].dt.dayofyear
df = df.dropna().reset_index(drop=True)
return df




def main():
p = argparse.ArgumentParser()
p.add_argument('--input', type=str, required=True)
p.add_argument('--out', type=str, default='model.pkl')
args = p.parse_args()


df = pd.read_csv(args.input, parse_dates=['dt'])
df = df.sort_values('dt')
df_features = make_lags(df)


X = df_features[[c for c in df_features.columns if c.startswith('temp_lag_')] + ['hour','dayofyear']]
y = df_features['temp']


X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)


model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
model.fit(X_train, y_train)


preds = model.predict(X_test)
mae = mean_absolute_error(y_test, preds)
print(f'MAE on test set: {mae:.3f} deg C')


os.makedirs(os.path.dirname(args.out) or '.', exist_ok=True)
joblib.dump({'model': model, 'lags': [1,2,3,6,12,24]}, args.out)
print('Saved model to', args.out)




if __name__ == '__main__':
main()
