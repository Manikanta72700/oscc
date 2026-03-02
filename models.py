import streamlit as st
import pandas as pd
import numpy as np
import os
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

# Try to import TensorFlow for 1D CNN
try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import Conv1D, MaxPooling1D, Dense, Flatten, Dropout, BatchNormalization
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import EarlyStopping
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False

@st.cache_data
def load_training_data():
    if os.path.exists('gene_expression.csv'):
        return pd.read_csv('gene_expression.csv')
    else:
        return None

@st.cache_resource
def build_cnn_model(input_shape):
    if not TF_AVAILABLE:
        return None
    
    model = Sequential([
        Conv1D(filters=32, kernel_size=2, activation='relu', input_shape=input_shape),
        MaxPooling1D(pool_size=2),
        Dropout(0.3),
        Flatten(),
        Dense(16, activation='relu'),
        Dropout(0.3),
        Dense(1, activation='sigmoid')
    ])
    model.compile(optimizer=Adam(learning_rate=0.001), loss='binary_crossentropy', metrics=['accuracy'])
    return model

@st.cache_resource
def build_mlp_model(X_train_scaled, y_train):
    model = MLPClassifier(hidden_layer_sizes=(30, 15), activation='relu', solver='adam', max_iter=50, random_state=101)
    model.fit(X_train_scaled, y_train)
    return model

def train_and_get_model():
    df_train = load_training_data()
    if df_train is None:
        return None, None, None, None, None, None, 0

    X = df_train.drop('Cancer Present', axis=1).values
    y = df_train['Cancer Present'].values

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=101)

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    cnn_model = None
    mlp_model = None
    model = None
    model_type = "MLP"
    X_test_cnn = None
    cnn_accuracy = 0

    if TF_AVAILABLE:
        n_features = X_train_scaled.shape[1]
        if n_features >= 4:
            X_train_cnn = X_train_scaled.reshape(-1, n_features, 1)
            X_test_cnn = X_test_scaled.reshape(-1, n_features, 1)
            
            cnn_model = build_cnn_model((n_features, 1))
            if cnn_model:
                early_stop = EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True, verbose=0)
                cnn_model.fit(X_train_cnn, y_train, epochs=50, batch_size=16, validation_split=0.2, callbacks=[early_stop], verbose=0)
                
                cnn_accuracy = cnn_model.evaluate(X_test_cnn, y_test, verbose=0)[1]
                
                mlp_model = build_mlp_model(X_train_scaled, y_train)
                mlp_accuracy = mlp_model.score(X_test_scaled, y_test)
                
                if cnn_accuracy >= mlp_accuracy:
                    model = cnn_model
                    model_type = "1D CNN"
                else:
                    model = mlp_model
                    model_type = "MLP"
        else:
             model = build_mlp_model(X_train_scaled, y_train)
    else:
        model = build_mlp_model(X_train_scaled, y_train)

    return model, model_type, scaler, X_test_scaled, y_test, X_test_cnn, cnn_accuracy