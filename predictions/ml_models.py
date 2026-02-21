import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error
import xgboost as xgb
import joblib
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from django.conf import settings
from stocks.models import Stock, HistoricalData
from stocks.services import StockDataService
from .models import StockPrediction, AnomalyDetection, StockCluster, StockClusterAssignment, TechnicalIndicators

logger = logging.getLogger(__name__)


class StockLSTMModel:
    """LSTM model for stock price prediction"""
    
    def __init__(self):
        self.model = None
        self.scaler = MinMaxScaler()
        self.sequence_length = 60
        self.feature_columns = ['close', 'volume', 'returns', 'ma_7', 'ma_30', 'rsi']
        
    def prepare_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for LSTM training"""
        df = df.copy()
        
        # Calculate technical indicators
        df['returns'] = df['close'].pct_change()
        df['ma_7'] = df['close'].rolling(window=7).mean()
        df['ma_30'] = df['close'].rolling(window=30).mean()
        
        # Calculate RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # Fill missing values
        df = df.fillna(method='ffill').fillna(method='bfill')
        
        # Scale features
        scaled_data = self.scaler.fit_transform(df[self.feature_columns])
        
        # Create sequences
        X, y = [], []
        for i in range(len(scaled_data) - self.sequence_length):
            X.append(scaled_data[i:i + self.sequence_length])
            y.append(scaled_data[i + self.sequence_length, 0])  # Predict close price
        
        return np.array(X), np.array(y)
    
    def create_model(self, input_shape: Tuple[int, int]):
        """Create LSTM model"""
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
        from tensorflow.keras.optimizers import Adam
        
        self.model = Sequential([
            LSTM(128, return_sequences=True, input_shape=input_shape),
            Dropout(0.2),
            BatchNormalization(),
            
            LSTM(64, return_sequences=True),
            Dropout(0.2),
            BatchNormalization(),
            
            LSTM(32, return_sequences=False),
            Dropout(0.2),
            
            Dense(16, activation='relu'),
            Dense(8, activation='relu'),
            Dense(1, activation='linear')
        ])
        
        self.model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )
    
    def train(self, symbol: str, epochs: int = 100) -> Dict:
        """Train LSTM model for a specific stock"""
        try:
            stock_service = StockDataService()
            df = stock_service.get_stock_dataframe(symbol, days=365*2)
            
            if df is None or len(df) < self.sequence_length + 50:
                return {'success': False, 'error': 'Insufficient data'}
            
            # Prepare data
            X, y = self.prepare_data(df)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, shuffle=False
            )
            
            # Create and train model
            self.create_model((X_train.shape[1], X_train.shape[2]))
            
            history = self.model.fit(
                X_train, y_train,
                validation_data=(X_test, y_test),
                epochs=epochs,
                batch_size=32,
                verbose=0,
                callbacks=[
                    EarlyStopping(patience=10, restore_best_weights=True)
                ]
            )
            
            # Evaluate model
            predictions = self.model.predict(X_test)
            mse = mean_squared_error(y_test, predictions)
            mae = mean_absolute_error(y_test, predictions)
            
            return {
                'success': True,
                'mse': mse,
                'mae': mae,
                'training_samples': len(X_train)
            }
            
        except Exception as e:
            logger.error(f"Error training LSTM model for {symbol}: {e}")
            return {'success': False, 'error': str(e)}
    
    def predict(self, symbol: str, days_ahead: int = 7) -> List[Dict]:
        """Predict stock prices for future days"""
        try:
            stock_service = StockDataService()
            df = stock_service.get_stock_dataframe(symbol, days=365)
            
            if df is None or len(df) < self.sequence_length:
                return []
            
            # Prepare last sequence
            X, _ = self.prepare_data(df)
            last_sequence = X[-1:].copy()
            
            predictions = []
            current_sequence = last_sequence.copy()
            
            for _ in range(days_ahead):
                # Make prediction
                pred_scaled = self.model.predict(current_sequence, verbose=0)[0][0]
                
                # Inverse transform to get actual price
                pred_array = np.zeros((1, len(self.feature_columns)))
                pred_array[0, 0] = pred_scaled
                pred_price = self.scaler.inverse_transform(pred_array)[0, 0]
                
                predictions.append({
                    'date': datetime.now() + timedelta(days=len(predictions) + 1),
                    'predicted_price': float(pred_price),
                    'confidence': 75.0  # Base confidence, could be calculated
                })
                
                # Update sequence for next prediction
                current_sequence = np.roll(current_sequence, -1, axis=1)
                current_sequence[0, -1, 0] = pred_scaled
            
            return predictions
            
        except Exception as e:
            logger.error(f"Error predicting with LSTM for {symbol}: {e}")
            return []
    
    def save_model(self, symbol: str):
        """Save trained model"""
        if self.model:
            model_path = settings.MODEL_DIR / f'lstm_{symbol.lower()}.h5'
            scaler_path = settings.MODEL_DIR / f'scaler_{symbol.lower()}.pkl'
            
            self.model.save(model_path)
            joblib.dump(self.scaler, scaler_path)
            
            logger.info(f"Model saved for {symbol}")
    
    def load_model(self, symbol: str) -> bool:
        """Load trained model"""
        try:
            model_path = settings.MODEL_DIR / f'lstm_{symbol.lower()}.h5'
            scaler_path = settings.MODEL_DIR / f'scaler_{symbol.lower()}.pkl'
            
            if model_path.exists() and scaler_path.exists():
                from tensorflow.keras.models import load_model
                self.model = load_model(model_path)
                self.scaler = joblib.load(scaler_path)
                return True
            return False
        except Exception as e:
            logger.error(f"Error loading model for {symbol}: {e}")
            return False


class IsolationForestAnomalyDetector:
    """Isolation Forest for anomaly detection"""
    
    def __init__(self, contamination: float = 0.05):
        self.model = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100
        )
        self.scaler = StandardScaler()
    
    def detect_anomalies(self, symbol: str, days: int = 90) -> List[Dict]:
        """Detect anomalies in stock price data"""
        try:
            stock_service = StockDataService()
            df = stock_service.get_stock_dataframe(symbol, days=days)
            
            if df is None or len(df) < 30:
                return []
            
            # Prepare features
            features = df[['close', 'volume']].copy()
            features['returns'] = df['close'].pct_change()
            features['volatility'] = df['close'].rolling(window=10).std()
            features = features.fillna(method='ffill').fillna(0)
            
            # Scale features
            features_scaled = self.scaler.fit_transform(features)
            
            # Fit and predict
            predictions = self.model.fit_predict(features_scaled)
            anomalies = []
            
            for i, pred in enumerate(predictions):
                if pred == -1:  # Anomaly detected
                    deviation = abs(features['returns'].iloc[i]) * 100
                    severity = self._classify_severity(deviation)
                    
                    anomalies.append({
                        'date': df.index[i],
                        'severity': severity,
                        'price': df['close'].iloc[i],
                        'volume': df['volume'].iloc[i],
                        'returns': features['returns'].iloc[i],
                        'deviation': deviation,
                        'type': self._classify_anomaly_type(features.iloc[i])
                    })
            
            return anomalies
            
        except Exception as e:
            logger.error(f"Error detecting anomalies for {symbol}: {e}")
            return []
    
    def _classify_severity(self, deviation: float) -> str:
        """Classify anomaly severity"""
        if deviation > 10:
            return 'HIGH'
        elif deviation > 5:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def _classify_anomaly_type(self, features: pd.Series) -> str:
        """Classify type of anomaly"""
        if abs(features['returns']) > 0.05:
            return 'Price Spike'
        elif features['volume'] > features['volume'].mean() * 2:
            return 'Volume Spike'
        else:
            return 'Pattern Anomaly'


class KMeansStockClusterer:
    """K-Means clustering for stock categorization"""
    
    def __init__(self, n_clusters: int = 5):
        self.model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        self.scaler = StandardScaler()
        self.n_clusters = n_clusters
    
    def cluster_stocks(self, symbols: List[str]) -> Dict:
        """Cluster stocks based on their characteristics"""
        try:
            features_list = []
            valid_symbols = []
            
            # Gather features for each stock
            for symbol in symbols:
                stock_service = StockDataService()
                df = stock_service.get_stock_dataframe(symbol, days=90)
                
                if df is not None and len(df) > 30:
                    features = self._extract_stock_features(df, symbol)
                    features_list.append(features)
                    valid_symbols.append(symbol)
            
            if len(features_list) < 3:
                return {'success': False, 'error': 'Insufficient stocks for clustering'}
            
            # Create DataFrame and scale
            features_df = pd.DataFrame(features_list)
            features_scaled = self.scaler.fit_transform(features_df.drop('symbol', axis=1))
            
            # Perform clustering
            clusters = self.model.fit_predict(features_scaled)
            
            # Create cluster assignments
            results = {}
            for symbol, cluster_id in zip(valid_symbols, clusters):
                if cluster_id not in results:
                    results[cluster_id] = []
                results[cluster_id].append(symbol)
            
            return {
                'success': True,
                'clusters': results,
                'n_clusters': self.n_clusters,
                'total_stocks': len(valid_symbols)
            }
            
        except Exception as e:
            logger.error(f"Error clustering stocks: {e}")
            return {'success': False, 'error': str(e)}
    
    def _extract_stock_features(self, df: pd.DataFrame, symbol: str) -> Dict:
        """Extract features for clustering"""
        return {
            'symbol': symbol,
            'avg_return': df['close'].pct_change().mean(),
            'volatility': df['close'].pct_change().std(),
            'avg_volume': df['volume'].mean(),
            'price_momentum': (df['close'].iloc[-1] / df['close'].iloc[0] - 1),
            'max_drawdown': (df['close'].max() - df['close'].min()) / df['close'].max()
        }
    
    def get_cluster_characteristics(self, cluster_id: int, symbols: List[str]) -> Dict:
        """Get characteristics of a specific cluster"""
        try:
            cluster_symbols = [s for s in symbols if s in self.cluster_symbols.get(cluster_id, [])]
            
            if not cluster_symbols:
                return {}
            
            # Calculate cluster statistics
            avg_return = []
            volatility = []
            
            for symbol in cluster_symbols:
                stock_service = StockDataService()
                df = stock_service.get_stock_dataframe(symbol, days=90)
                
                if df is not None:
                    returns = df['close'].pct_change()
                    avg_return.append(returns.mean())
                    volatility.append(returns.std())
            
            return {
                'cluster_id': cluster_id,
                'avg_return': np.mean(avg_return) if avg_return else 0,
                'avg_volatility': np.mean(volatility) if volatility else 0,
                'n_stocks': len(cluster_symbols),
                'risk_level': 'HIGH' if np.mean(volatility) > 0.03 else 'MEDIUM' if np.mean(volatility) > 0.015 else 'LOW'
            }
            
        except Exception as e:
            logger.error(f"Error getting cluster characteristics: {e}")
            return {}


class XGBoostPredictor:
    """XGBoost model for stock trend prediction"""
    
    def __init__(self):
        self.model = xgb.XGBRegressor(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42
        )
        self.scaler = MinMaxScaler()
        self.feature_columns = None
    
    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Prepare features for XGBoost"""
        df = df.copy()
        
        # Calculate technical indicators
        df['returns'] = df['close'].pct_change()
        df['ma_7'] = df['close'].rolling(window=7).mean()
        df['ma_30'] = df['close'].rolling(window=30).mean()
        df['rsi'] = self._calculate_rsi(df['close'])
        df['bollinger_upper'] = df['ma_30'] + 2 * df['close'].rolling(window=30).std()
        df['bollinger_lower'] = df['ma_30'] - 2 * df['close'].rolling(window=30).std()
        df['momentum'] = df['close'] - df['close'].shift(5)
        
        # Create target (next day's close)
        df['target'] = df['close'].shift(-1)
        
        # Drop NaN values
        df = df.dropna()
        
        self.feature_columns = [
            'open', 'high', 'low', 'close', 'volume',
            'returns', 'ma_7', 'ma_30', 'rsi',
            'bollinger_upper', 'bollinger_lower', 'momentum'
        ]
        
        return df
    
    def _calculate_rsi(self, prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI indicator"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def train(self, symbol: str) -> Dict:
        """Train XGBoost model for a stock"""
        try:
            stock_service = StockDataService()
            df = stock_service.get_stock_dataframe(symbol, days=365*2)
            
            if df is None or len(df) < 100:
                return {'success': False, 'error': 'Insufficient data'}
            
            # Prepare features
            df = self.prepare_features(df)
            
            if len(df) < 50:
                return {'success': False, 'error': 'Insufficient data after feature preparation'}
            
            # Prepare data
            X = df[self.feature_columns]
            y = df['target']
            
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X_scaled, y, test_size=0.2, shuffle=False
            )
            
            # Train model
            self.model.fit(X_train, y_train)
            
            # Evaluate
            predictions = self.model.predict(X_test)
            mse = mean_squared_error(y_test, predictions)
            mae = mean_absolute_error(y_test, predictions)
            
            return {
                'success': True,
                'mse': mse,
                'mae': mae,
                'feature_importance': dict(zip(
                    self.feature_columns,
                    self.model.feature_importances_.tolist()
                ))
            }
            
        except Exception as e:
            logger.error(f"Error training XGBoost for {symbol}: {e}")
            return {'success': False, 'error': str(e)}
    
    def predict(self, symbol: str, days_ahead: int = 7) -> List[Dict]:
        """Predict stock prices using XGBoost"""
        try:
            stock_service = StockDataService()
            df = stock_service.get_stock_dataframe(symbol, days=365)
            
            if df is None or len(df) < 50:
                return []
            
            # Prepare features
            df = self.prepare_features(df)
            
            if len(df) < 30:
                return []
            
            predictions = []
            current_features = df[self.feature_columns].iloc[-1:].values
            current_features_scaled = self.scaler.transform(current_features)
            
            for _ in range(days_ahead):
                # Make prediction
                pred_price = self.model.predict(current_features_scaled)[0]
                
                predictions.append({
                    'date': datetime.now() + timedelta(days=len(predictions) + 1),
                    'predicted_price': float(pred_price),
                    'confidence': 70.0
                })
                
                # Update features for next prediction (simplified)
                current_features[0, 3] = pred_price  # Update close price
                
            return predictions
            
        except Exception as e:
            logger.error(f"Error predicting with XGBoost for {symbol}: {e}")
            return []
    
    def get_feature_importance(self) -> Dict:
        """Get feature importance"""
        if hasattr(self.model, 'feature_importances_') and self.feature_columns:
            return dict(zip(
                self.feature_columns,
                self.model.feature_importances_.tolist()
            ))
        return {}


# Early stopping callback for LSTM
class EarlyStopping:
    def __init__(self, patience: int = 10, restore_best_weights: bool = True):
        self.patience = patience
        self.restore_best_weights = restore_best_weights
        self.best_loss = float('inf')
        self.wait = 0
        self.best_weights = None
    
    def __call__(self, current_loss: float, model) -> bool:
        """Returns True if training should stop"""
        if current_loss < self.best_loss:
            self.best_loss = current_loss
            self.wait = 0
            if self.restore_best_weights:
                self.best_weights = model.get_weights()
        else:
            self.wait += 1
            if self.wait >= self.patience:
                if self.restore_best_weights and self.best_weights:
                    model.set_weights(self.best_weights)
                return True
        return False