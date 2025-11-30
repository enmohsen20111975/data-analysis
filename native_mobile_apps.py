"""
PowerPy Phase 5: Native Mobile Applications
React Native apps for iOS and Android with full BI functionality
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_mobile_app_structure():
    """Generate React Native mobile app structure"""
    
    # Create mobile app directory structure
    directories = [
        "mobile_app",
        "mobile_app/src",
        "mobile_app/src/components",
        "mobile_app/src/components/charts",
        "mobile_app/src/components/dashboards",
        "mobile_app/src/components/auth",
        "mobile_app/src/components/common",
        "mobile_app/src/screens",
        "mobile_app/src/screens/auth",
        "mobile_app/src/screens/dashboards",
        "mobile_app/src/screens/charts",
        "mobile_app/src/screens/settings",
        "mobile_app/src/navigation",
        "mobile_app/src/services",
        "mobile_app/src/services/api",
        "mobile_app/src/services/auth",
        "mobile_app/src/services/data",
        "mobile_app/src/services/offline",
        "mobile_app/src/utils",
        "mobile_app/src/store",
        "mobile_app/src/store/slices",
        "mobile_app/src/assets",
        "mobile_app/src/assets/images",
        "mobile_app/src/assets/icons",
        "mobile_app/src/types",
        "mobile_app/ios",
        "mobile_app/android",
        "mobile_app/src/__tests__"
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    
    logger.info("Mobile app directory structure created")

def generate_package_json():
    """Generate package.json for React Native app"""
    package_json = {
        "name": "PowerPy Mobile",
        "version": "1.0.0",
        "description": "PowerPy Mobile - Business Intelligence Platform",
        "main": "index.js",
        "scripts": {
            "android": "react-native run-android",
            "ios": "react-native run-ios",
            "start": "react-native start",
            "test": "jest",
            "lint": "eslint .",
            "build:android": "cd android && ./gradlew assembleRelease",
            "build:ios": "cd ios && xcodebuild -workspace PowerPy.xcworkspace -scheme PowerPy archive",
            "codepush:android": "appcenter codepush release-react -a powerpy/PowerPy-Android -t Staging",
            "codepush:ios": "appcenter codepush release-react -a powerpy/PowerPy-iOS -t Staging"
        },
        "dependencies": {
            "@react-native-async-storage/async-storage": "^1.19.3",
            "@react-navigation/bottom-tabs": "^6.5.11",
            "@react-navigation/drawer": "^6.6.6",
            "@react-navigation/native": "^6.1.9",
            "@react-navigation/native-stack": "^6.9.17",
            "@reduxjs/toolkit": "^2.0.1",
            "react": "18.2.0",
            "react-native": "0.72.7",
            "react-native-chart-kit": "^6.12.0",
            "react-native-device-info": "^10.11.0",
            "react-native-elements": "^3.4.3",
            "react-native-gesture-handler": "^2.14.1",
            "react-native-linear-gradient": "^2.8.3",
            "react-native-maps": "^1.10.0",
            "react-native-modal": "^13.0.1",
            "react-native-push-notification": "^8.1.1",
            "react-native-reanimated": "^3.6.1",
            "react-native-safe-area-context": "^4.8.2",
            "react-native-screens": "^3.29.0",
            "react-native-share": "^10.0.2",
            "react-native-svg": "^14.1.0",
            "react-native-vector-icons": "^10.0.3",
            "react-native-webview": "^13.6.4",
            "react-redux": "^9.0.4",
            "redux-persist": "^6.0.0",
            "victory-native": "^36.6.11"
        },
        "devDependencies": {
            "@babel/core": "^7.20.0",
            "@babel/preset-env": "^7.20.0",
            "@babel/runtime": "^7.20.0",
            "@react-native/eslint-config": "^0.72.2",
            "@react-native/metro-config": "^0.72.11",
            "@tsconfig/react-native": "^3.0.0",
            "@types/react": "^18.0.24",
            "@types/react-test-renderer": "^18.0.0",
            "babel-jest": "^29.2.1",
            "eslint": "^8.19.0",
            "jest": "^29.2.1",
            "metro-react-native-babel-preset": "0.76.8",
            "prettier": "^2.4.1",
            "react-test-renderer": "18.2.0",
            "typescript": "^5.0.4"
        },
        "jest": {
            "preset": "react-native"
        },
        "keywords": [
            "react-native",
            "business-intelligence",
            "mobile-app",
            "analytics",
            "dashboard"
        ],
        "author": "PowerPy Team",
        "license": "MIT"
    }
    
    with open("mobile_app/package.json", "w") as f:
        json.dump(package_json, f, indent=2)
    
    logger.info("package.json generated")

def generate_main_app():
    """Generate main App.js file"""
    app_js = '''/**
 * PowerPy Mobile App - Main Entry Point
 * Business Intelligence Platform for iOS and Android
 */

import React from 'react';
import { StatusBar } from 'react-native';
import { NavigationContainer } from '@react-navigation/native';
import { Provider } from 'react-redux';
import { PersistGate } from 'redux-persist/integration/react';
import { store, persistor } from './src/store';
import AppNavigator from './src/navigation/AppNavigator';
import LoadingScreen from './src/components/common/LoadingScreen';
import ErrorBoundary from './src/components/common/ErrorBoundary';
import NotificationService from './src/services/notifications/NotificationService';
import { colors } from './src/utils/theme';

const App = () => {
  React.useEffect(() => {
    // Initialize notification service
    NotificationService.initialize();
    
    // Initialize offline data sync
    import('./src/services/offline/OfflineManager').then(({ default: OfflineManager }) => {
      OfflineManager.initialize();
    });
  }, []);

  return (
    <ErrorBoundary>
      <Provider store={store}>
        <PersistGate loading={<LoadingScreen />} persistor={persistor}>
          <NavigationContainer>
            <StatusBar 
              barStyle="light-content" 
              backgroundColor={colors.primary} 
            />
            <AppNavigator />
          </NavigationContainer>
        </PersistGate>
      </Provider>
    </ErrorBoundary>
  );
};

export default App;
'''
    
    with open("mobile_app/App.js", "w") as f:
        f.write(app_js)
    
    logger.info("App.js generated")

def generate_navigation():
    """Generate navigation structure"""
    # App Navigator
    app_navigator = '''/**
 * Main App Navigation
 * Handles authentication flow and main app navigation
 */

import React from 'react';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import { createDrawerNavigator } from '@react-navigation/drawer';
import { useSelector } from 'react-redux';

// Auth Screens
import LoginScreen from '../screens/auth/LoginScreen';
import RegisterScreen from '../screens/auth/RegisterScreen';
import ForgotPasswordScreen from '../screens/auth/ForgotPasswordScreen';

// Main App Screens
import DashboardScreen from '../screens/dashboards/DashboardScreen';
import ChartScreen from '../screens/charts/ChartScreen';
import ReportsScreen from '../screens/dashboards/ReportsScreen';
import SettingsScreen from '../screens/settings/SettingsScreen';
import ProfileScreen from '../screens/settings/ProfileScreen';

// Common Components
import CustomDrawerContent from '../components/common/CustomDrawerContent';
import Header from '../components/common/Header';

const Stack = createNativeStackNavigator();
const Drawer = createDrawerNavigator();

const AuthNavigator = () => (
  <Stack.Navigator 
    screenOptions={{ headerShown: false }}
    initialRouteName="Login"
  >
    <Stack.Screen name="Login" component={LoginScreen} />
    <Stack.Screen name="Register" component={RegisterScreen} />
    <Stack.Screen name="ForgotPassword" component={ForgotPasswordScreen} />
  </Stack.Navigator>
);

const DashboardStack = () => (
  <Stack.Navigator>
    <Stack.Screen 
      name="DashboardMain" 
      component={DashboardScreen}
      options={{ 
        header: (props) => <Header {...props} title="Dashboard" />
      }}
    />
    <Stack.Screen 
      name="Chart" 
      component={ChartScreen}
      options={{ 
        header: (props) => <Header {...props} title="Chart Analysis" />
      }}
    />
  </Stack.Navigator>
);

const ReportsStack = () => (
  <Stack.Navigator>
    <Stack.Screen 
      name="ReportsMain" 
      component={ReportsScreen}
      options={{ 
        header: (props) => <Header {...props} title="Reports" />
      }}
    />
    <Stack.Screen 
      name="Chart" 
      component={ChartScreen}
      options={{ 
        header: (props) => <Header {...props} title="Chart Analysis" />
      }}
    />
  </Stack.Navigator>
);

const SettingsStack = () => (
  <Stack.Navigator>
    <Stack.Screen 
      name="SettingsMain" 
      component={SettingsScreen}
      options={{ 
        header: (props) => <Header {...props} title="Settings" />
      }}
    />
    <Stack.Screen 
      name="Profile" 
      component={ProfileScreen}
      options={{ 
        header: (props) => <Header {...props} title="Profile" />
      }}
    />
  </Stack.Navigator>
);

const DrawerNavigator = () => (
  <Drawer.Navigator
    drawerContent={(props) => <CustomDrawerContent {...props} />}
    screenOptions={{
      headerShown: false,
      drawerActiveBackgroundColor: 'rgba(74, 144, 226, 0.1)',
      drawerActiveTintColor: '#4A90E2',
      drawerInactiveTintColor: '#333',
      drawerLabelStyle: {
        fontFamily: 'System',
        fontWeight: '600',
      },
    }}
  >
    <Drawer.Screen 
      name="DashboardStack" 
      component={DashboardStack}
      options={{ drawerLabel: 'Dashboard' }}
    />
    <Drawer.Screen 
      name="ReportsStack" 
      component={ReportsStack}
      options={{ drawerLabel: 'Reports' }}
    />
    <Drawer.Screen 
      name="SettingsStack" 
      component={SettingsStack}
      options={{ drawerLabel: 'Settings' }}
    />
  </Drawer.Navigator>
);

const AppNavigator = () => {
  const { isAuthenticated } = useSelector((state) => state.auth);

  return isAuthenticated ? <DrawerNavigator /> : <AuthNavigator />;
};

export default AppNavigator;
'''
    
    with open("mobile_app/src/navigation/AppNavigator.js", "w") as f:
        f.write(app_navigator)
    
    logger.info("Navigation files generated")

def generate_redux_store():
    """Generate Redux store structure"""
    # Store configuration
    store_config = '''/**
 * Redux Store Configuration
 * Configure Redux store with Redux Toolkit and persistence
 */

import { configureStore } from '@reduxjs/toolkit';
import { persistStore, persistReducer } from 'redux-persist';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { combineReducers } from '@reduxjs/toolkit';

// Import slices
import authSlice from './slices/authSlice';
import dashboardSlice from './slices/dashboardSlice';
import chartSlice from './slices/chartSlice';
import offlineSlice from './slices/offlineSlice';
import settingsSlice from './slices/settingsSlice';

// Persist configuration
const persistConfig = {
  key: 'root',
  storage: AsyncStorage,
  whitelist: ['auth', 'settings', 'offline'], // Only persist these reducers
};

const rootReducer = combineReducers({
  auth: authSlice,
  dashboard: dashboardSlice,
  chart: chartSlice,
  offline: offlineSlice,
  settings: settingsSlice,
});

const persistedReducer = persistReducer(persistConfig, rootReducer);

export const store = configureStore({
  reducer: persistedReducer,
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: ['persist/PERSIST', 'persist/REHYDRATE'],
      },
    }),
});

export const persistor = persistStore(store);

export default { store, persistor };
'''
    
    with open("mobile_app/src/store/index.js", "w") as f:
        f.write(store_config)
    
    # Auth Slice
    auth_slice = '''/**
 * Auth Redux Slice
 * Manages authentication state and actions
 */

import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { authAPI } from '../services/auth/authAPI';

// Async thunks
export const loginUser = createAsyncThunk(
  'auth/loginUser',
  async ({ email, password }, { rejectWithValue }) => {
    try {
      const response = await authAPI.login(email, password);
      return response;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const registerUser = createAsyncThunk(
  'auth/registerUser',
  async (userData, { rejectWithValue }) => {
    try {
      const response = await authAPI.register(userData);
      return response;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const logoutUser = createAsyncThunk(
  'auth/logoutUser',
  async (_, { rejectWithValue }) => {
    try {
      await authAPI.logout();
      return {};
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const refreshToken = createAsyncThunk(
  'auth/refreshToken',
  async (_, { rejectWithValue }) => {
    try {
      const response = await authAPI.refreshToken();
      return response;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const initialState = {
  user: null,
  token: null,
  refreshToken: null,
  isAuthenticated: false,
  isLoading: false,
  error: null,
};

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    setUser: (state, action) => {
      state.user = action.payload;
    },
    updateUserProfile: (state, action) => {
      state.user = { ...state.user, ...action.payload };
    },
  },
  extraReducers: (builder) => {
    // Login
    builder
      .addCase(loginUser.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(loginUser.fulfilled, (state, action) => {
        state.isLoading = false;
        state.user = action.payload.user;
        state.token = action.payload.token;
        state.refreshToken = action.payload.refreshToken;
        state.isAuthenticated = true;
      })
      .addCase(loginUser.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload;
        state.isAuthenticated = false;
      });

    // Register
    builder
      .addCase(registerUser.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(registerUser.fulfilled, (state, action) => {
        state.isLoading = false;
        state.user = action.payload.user;
        state.token = action.payload.token;
        state.refreshToken = action.payload.refreshToken;
        state.isAuthenticated = true;
      })
      .addCase(registerUser.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload;
      });

    // Logout
    builder
      .addCase(logoutUser.fulfilled, (state) => {
        state.user = null;
        state.token = null;
        state.refreshToken = null;
        state.isAuthenticated = false;
      });

    // Refresh Token
    builder
      .addCase(refreshToken.fulfilled, (state, action) => {
        state.token = action.payload.token;
        state.refreshToken = action.payload.refreshToken;
      })
      .addCase(refreshToken.rejected, (state) => {
        state.user = null;
        state.token = null;
        state.refreshToken = null;
        state.isAuthenticated = false;
      });
  },
});

export const { clearError, setUser, updateUserProfile } = authSlice.actions;
export default authSlice.reducer;
'''
    
    with open("mobile_app/src/store/slices/authSlice.js", "w") as f:
        f.write(auth_slice)
    
    # Dashboard Slice
    dashboard_slice = '''/**
 * Dashboard Redux Slice
 * Manages dashboard data and state
 */

import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { dashboardAPI } from '../../services/api/dashboardAPI';

export const fetchDashboards = createAsyncThunk(
  'dashboard/fetchDashboards',
  async (_, { rejectWithValue }) => {
    try {
      const response = await dashboardAPI.getDashboards();
      return response;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const fetchDashboardData = createAsyncThunk(
  'dashboard/fetchDashboardData',
  async (dashboardId, { rejectWithValue }) => {
    try {
      const response = await dashboardAPI.getDashboardData(dashboardId);
      return { dashboardId, data: response };
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const createDashboard = createAsyncThunk(
  'dashboard/createDashboard',
  async (dashboardData, { rejectWithValue }) => {
    try {
      const response = await dashboardAPI.createDashboard(dashboardData);
      return response;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const updateDashboard = createAsyncThunk(
  'dashboard/updateDashboard',
  async ({ dashboardId, data }, { rejectWithValue }) => {
    try {
      const response = await dashboardAPI.updateDashboard(dashboardId, data);
      return response;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const initialState = {
  dashboards: [],
  currentDashboard: null,
  dashboardData: {},
  isLoading: false,
  error: null,
  filters: {},
  refreshInterval: null,
};

const dashboardSlice = createSlice({
  name: 'dashboard',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    setFilters: (state, action) => {
      state.filters = action.payload;
    },
    setRefreshInterval: (state, action) => {
      state.refreshInterval = action.payload;
    },
    clearCurrentDashboard: (state) => {
      state.currentDashboard = null;
      state.dashboardData = {};
    },
  },
  extraReducers: (builder) => {
    // Fetch Dashboards
    builder
      .addCase(fetchDashboards.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(fetchDashboards.fulfilled, (state, action) => {
        state.isLoading = false;
        state.dashboards = action.payload;
      })
      .addCase(fetchDashboards.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload;
      });

    // Fetch Dashboard Data
    builder
      .addCase(fetchDashboardData.pending, (state) => {
        state.isLoading = true;
      })
      .addCase(fetchDashboardData.fulfilled, (state, action) => {
        state.isLoading = false;
        state.dashboardData[action.payload.dashboardId] = action.payload.data;
      })
      .addCase(fetchDashboardData.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload;
      });

    // Create Dashboard
    builder
      .addCase(createDashboard.fulfilled, (state, action) => {
        state.dashboards.push(action.payload);
      })
      .addCase(createDashboard.rejected, (state, action) => {
        state.error = action.payload;
      });

    // Update Dashboard
    builder
      .addCase(updateDashboard.fulfilled, (state, action) => {
        const index = state.dashboards.findIndex(d => d.id === action.payload.id);
        if (index !== -1) {
          state.dashboards[index] = action.payload;
        }
        if (state.currentDashboard?.id === action.payload.id) {
          state.currentDashboard = action.payload;
        }
      })
      .addCase(updateDashboard.rejected, (state, action) => {
        state.error = action.payload;
      });
  },
});

export const { 
  clearError, 
  setFilters, 
  setRefreshInterval, 
  clearCurrentDashboard 
} = dashboardSlice.actions;

export default dashboardSlice.reducer;
'''
    
    with open("mobile_app/src/store/slices/dashboardSlice.js", "w") as f:
        f.write(dashboard_slice)
    
    logger.info("Redux store structure generated")

def generate_services():
    """Generate service layer for API calls and offline functionality"""
    # API Service Base
    api_base = '''/**
 * Base API Service
 * Handles HTTP requests, authentication, and error handling
 */

import AsyncStorage from '@react-native-async-storage/async-storage';
import { Alert } from 'react-native';

const BASE_URL = 'https://api.powerpy.com/v1';

class APIService {
  constructor() {
    this.baseURL = BASE_URL;
    this.timeout = 30000; // 30 seconds
  }

  async getAuthToken() {
    try {
      const token = await AsyncStorage.getItem('accessToken');
      return token;
    } catch (error) {
      console.error('Error getting auth token:', error);
      return null;
    }
  }

  async request(endpoint, options = {}) {
    try {
      const token = await this.getAuthToken();
      
      const config = {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
          ...(token && { Authorization: `Bearer ${token}` }),
          ...options.headers,
        },
        ...options,
      };

      const url = `${this.baseURL}${endpoint}`;
      
      // Add timeout
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), this.timeout);
      config.signal = controller.signal;

      const response = await fetch(url, config);
      clearTimeout(timeoutId);

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.message || 'Network request failed');
      }

      const contentType = response.headers.get('content-type');
      if (contentType && contentType.includes('application/json')) {
        return await response.json();
      } else {
        return await response.text();
      }
    } catch (error) {
      if (error.name === 'AbortError') {
        throw new Error('Request timeout');
      }
      console.error('API Request failed:', error);
      throw error;
    }
  }

  async uploadFile(endpoint, fileUri, filename, mimeType) {
    try {
      const token = await this.getAuthToken();
      const formData = new FormData();
      
      formData.append('file', {
        uri: fileUri,
        type: mimeType,
        name: filename,
      });

      const response = await fetch(`${this.baseURL}${endpoint}`, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'multipart/form-data',
        },
        body: formData,
      });

      if (!response.ok) {
        throw new Error('File upload failed');
      }

      return await response.json();
    } catch (error) {
      console.error('File upload failed:', error);
      throw error;
    }
  }

  handleError(error) {
    if (error.message.includes('401')) {
      // Handle unauthorized
      Alert.alert('Session Expired', 'Please login again');
      // Navigate to login
    } else if (error.message.includes('403')) {
      Alert.alert('Access Denied', 'You do not have permission to access this resource');
    } else if (error.message.includes('500')) {
      Alert.alert('Server Error', 'Something went wrong. Please try again later.');
    } else {
      Alert.alert('Error', error.message);
    }
  }
}

export default new APIService();
'''
    
    with open("mobile_app/src/services/api/APIService.js", "w") as f:
        f.write(api_base)
    
    # Auth API
    auth_api = '''/**
 * Authentication API Service
 * Handles user authentication and session management
 */

import APIService from '../api/APIService';

class AuthAPI {
  async login(email, password) {
    try {
      const response = await APIService.request('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      });

      // Store tokens
      await Promise.all([
        APIService.setItem('accessToken', response.token),
        APIService.setItem('refreshToken', response.refreshToken),
        APIService.setItem('user', JSON.stringify(response.user)),
      ]);

      return response;
    } catch (error) {
      throw error;
    }
  }

  async register(userData) {
    try {
      const response = await APIService.request('/auth/register', {
        method: 'POST',
        body: JSON.stringify(userData),
      });

      // Store tokens
      await Promise.all([
        APIService.setItem('accessToken', response.token),
        APIService.setItem('refreshToken', response.refreshToken),
        APIService.setItem('user', JSON.stringify(response.user)),
      ]);

      return response;
    } catch (error) {
      throw error;
    }
  }

  async logout() {
    try {
      await APIService.request('/auth/logout', {
        method: 'POST',
      });
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      // Clear stored data regardless of API call success
      await Promise.all([
        APIService.removeItem('accessToken'),
        APIService.removeItem('refreshToken'),
        APIService.removeItem('user'),
      ]);
    }
  }

  async refreshToken() {
    try {
      const refreshToken = await APIService.getItem('refreshToken');
      
      const response = await APIService.request('/auth/refresh', {
        method: 'POST',
        body: JSON.stringify({ refreshToken }),
      });

      await APIService.setItem('accessToken', response.token);
      await APIService.setItem('refreshToken', response.refreshToken);

      return response;
    } catch (error) {
      // Refresh failed, logout user
      await this.logout();
      throw error;
    }
  }

  async forgotPassword(email) {
    try {
      const response = await APIService.request('/auth/forgot-password', {
        method: 'POST',
        body: JSON.stringify({ email }),
      });
      return response;
    } catch (error) {
      throw error;
    }
  }

  async resetPassword(token, newPassword) {
    try {
      const response = await APIService.request('/auth/reset-password', {
        method: 'POST',
        body: JSON.stringify({ token, password: newPassword }),
      });
      return response;
    } catch (error) {
      throw error;
    }
  }

  async getProfile() {
    try {
      const response = await APIService.request('/auth/profile');
      return response;
    } catch (error) {
      throw error;
    }
  }

  async updateProfile(profileData) {
    try {
      const response = await APIService.request('/auth/profile', {
        method: 'PUT',
        body: JSON.stringify(profileData),
      });
      return response;
    } catch (error) {
      throw error;
    }
  }

  async changePassword(currentPassword, newPassword) {
    try {
      const response = await APIService.request('/auth/change-password', {
        method: 'POST',
        body: JSON.stringify({ currentPassword, newPassword }),
      });
      return response;
    } catch (error) {
      throw error;
    }
  }

  // Helper methods for AsyncStorage
  async setItem(key, value) {
    try {
      await AsyncStorage.setItem(key, value);
    } catch (error) {
      console.error('Error storing item:', error);
    }
  }

  async getItem(key) {
    try {
      return await AsyncStorage.getItem(key);
    } catch (error) {
      console.error('Error retrieving item:', error);
      return null;
    }
  }

  async removeItem(key) {
    try {
      await AsyncStorage.removeItem(key);
    } catch (error) {
      console.error('Error removing item:', error);
    }
  }
}

export default new AuthAPI();
'''
    
    with open("mobile_app/src/services/auth/authAPI.js", "w") as f:
        f.write(auth_api)
    
    # Dashboard API
    dashboard_api = '''/**
 * Dashboard API Service
 * Handles dashboard data fetching and management
 */

import APIService from '../api/APIService';

class DashboardAPI {
  async getDashboards() {
    try {
      const response = await APIService.request('/dashboards');
      return response.data;
    } catch (error) {
      throw error;
    }
  }

  async getDashboardData(dashboardId, filters = {}) {
    try {
      const queryParams = new URLSearchParams(filters).toString();
      const endpoint = `/dashboards/${dashboardId}/data${queryParams ? `?${queryParams}` : ''}`;
      
      const response = await APIService.request(endpoint);
      return response.data;
    } catch (error) {
      throw error;
    }
  }

  async createDashboard(dashboardData) {
    try {
      const response = await APIService.request('/dashboards', {
        method: 'POST',
        body: JSON.stringify(dashboardData),
      });
      return response.data;
    } catch (error) {
      throw error;
    }
  }

  async updateDashboard(dashboardId, dashboardData) {
    try {
      const response = await APIService.request(`/dashboards/${dashboardId}`, {
        method: 'PUT',
        body: JSON.stringify(dashboardData),
      });
      return response.data;
    } catch (error) {
      throw error;
    }
  }

  async deleteDashboard(dashboardId) {
    try {
      const response = await APIService.request(`/dashboards/${dashboardId}`, {
        method: 'DELETE',
      });
      return response.data;
    } catch (error) {
      throw error;
    }
  }

  async cloneDashboard(dashboardId, newName) {
    try {
      const response = await APIService.request(`/dashboards/${dashboardId}/clone`, {
        method: 'POST',
        body: JSON.stringify({ name: newName }),
      });
      return response.data;
    } catch (error) {
      throw error;
    }
  }

  async getDashboardTemplates() {
    try {
      const response = await APIService.request('/dashboards/templates');
      return response.data;
    } catch (error) {
      throw error;
    }
  }

  async shareDashboard(dashboardId, shareConfig) {
    try {
      const response = await APIService.request(`/dashboards/${dashboardId}/share`, {
        method: 'POST',
        body: JSON.stringify(shareConfig),
      });
      return response.data;
    } catch (error) {
      throw error;
    }
  }

  async getDashboardPermissions(dashboardId) {
    try {
      const response = await APIService.request(`/dashboards/${dashboardId}/permissions`);
      return response.data;
    } catch (error) {
      throw error;
    }
  }

  async updateDashboardPermissions(dashboardId, permissions) {
    try {
      const response = await APIService.request(`/dashboards/${dashboardId}/permissions`, {
        method: 'PUT',
        body: JSON.stringify({ permissions }),
      });
      return response.data;
    } catch (error) {
      throw error;
    }
  }
}

export default new DashboardAPI();
'''
    
    with open("mobile_app/src/services/api/dashboardAPI.js", "w") as f:
        f.write(dashboard_api)
    
    logger.info("Service layer generated")

def generate_components():
    """Generate React Native components"""
    # Chart Component
    chart_component = '''/**
 * Mobile Chart Component
 * Handles various chart types for mobile visualization
 */

import React, { useEffect, useState } from 'react';
import { View, StyleSheet, Dimensions, ActivityIndicator } from 'react-native';
import { LineChart, BarChart, PieChart, ContributionGraph } from 'react-native-chart-kit';
import { Text, Card } from 'react-native-elements';
import { useSelector, useDispatch } from 'react-redux';

const { width: screenWidth } = Dimensions.get('window');

const ChartComponent = ({ 
  chartType, 
  data, 
  chartConfig, 
  style, 
  onDataPointClick,
  isLoading = false 
}) => {
  const { theme } = useSelector((state) => state.settings);
  const [chartData, setChartData] = useState(null);

  useEffect(() => {
    if (data) {
      formatChartData();
    }
  }, [data, chartType]);

  const formatChartData = () => {
    try {
      switch (chartType) {
        case 'line':
          setChartData({
            labels: data.labels || [],
            datasets: [{
              data: data.values || [],
              color: (opacity = 1) => `rgba(74, 144, 226, ${opacity})`,
              strokeWidth: 2
            }],
            legend: data.legend || []
          });
          break;
        
        case 'bar':
          setChartData({
            labels: data.labels || [],
            datasets: [{
              data: data.values || [],
              color: (opacity = 1) => `rgba(74, 144, 226, ${opacity})`
            }]
          });
          break;
        
        case 'pie':
          setChartData(data.values?.map((value, index) => ({
            name: data.labels?.[index] || `Item ${index + 1}`,
            population: value,
            color: `hsl(${index * 137.5 % 360}, 70%, 50%)`,
            legendFontColor: theme.textColor,
            legendFontSize: 12
          })) || []);
          break;
        
        case 'contribution':
          setChartData(data.values || []);
          break;
        
        default:
          console.warn(`Unsupported chart type: ${chartType}`);
      }
    } catch (error) {
      console.error('Error formatting chart data:', error);
    }
  };

  const renderChart = () => {
    if (isLoading) {
      return (
        <View style={[styles.loadingContainer, style]}>
          <ActivityIndicator size="large" color={theme.primaryColor} />
        </View>
      );
    }

    if (!chartData) {
      return (
        <View style={[styles.noDataContainer, style]}>
          <Text h4 style={{ color: theme.textColor }}>No Data Available</Text>
        </View>
      );
    }

    const baseConfig = {
      width: screenWidth - 32,
      height: 220,
      backgroundColor: theme.backgroundColor,
      decimalPlaces: 2,
      color: (opacity = 1) => `rgba(74, 144, 226, ${opacity})`,
      labelColor: (opacity = 1) => `rgba(74, 144, 226, ${opacity})`,
      style: {
        borderRadius: 16
      },
      propsForBackgroundLines: {
        strokeDasharray: "3 3",
        stroke: theme.borderColor,
        strokeWidth: 1
      },
      ...chartConfig
    };

    switch (chartType) {
      case 'line':
        return (
          <LineChart
            data={chartData}
            width={baseConfig.width}
            height={baseConfig.height}
            chartConfig={{
              ...baseConfig,
              propsForDots: {
                r: "6",
                strokeWidth: "2",
                stroke: theme.primaryColor
              }
            }}
            bezier
            style={styles.chartStyle}
            onDataPointClick={onDataPointClick}
          />
        );
      
      case 'bar':
        return (
          <BarChart
            data={chartData}
            width={baseConfig.width}
            height={baseConfig.height}
            chartConfig={baseConfig}
            verticalLabelRotation={30}
            style={styles.chartStyle}
            onDataPointClick={onDataPointClick}
          />
        );
      
      case 'pie':
        return (
          <PieChart
            data={chartData}
            width={baseConfig.width}
            height={baseConfig.height}
            chartConfig={baseConfig}
            accessor="population"
            backgroundColor="transparent"
            paddingLeft="15"
            absolute
            style={styles.chartStyle}
          />
        );
      
      case 'contribution':
        return (
          <ContributionGraph
            values={chartData}
            endDate={new Date()}
            numDays={105}
            width={baseConfig.width}
            height={220}
            chartConfig={{
              backgroundColor: theme.backgroundColor,
              color: (opacity = 1) => `rgba(74, 144, 226, ${opacity})`,
            }}
            style={styles.chartStyle}
          />
        );
      
      default:
        return (
          <View style={styles.errorContainer}>
            <Text>Unsupported chart type</Text>
          </View>
        );
    }
  };

  return (
    <Card containerStyle={[styles.container, style]}>
      {renderChart()}
    </Card>
  );
};

const styles = StyleSheet.create({
  container: {
    margin: 8,
    borderRadius: 12,
    elevation: 3,
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  chartStyle: {
    borderRadius: 12,
    marginVertical: 8,
  },
  loadingContainer: {
    height: 220,
    justifyContent: 'center',
    alignItems: 'center',
  },
  noDataContainer: {
    height: 220,
    justifyContent: 'center',
    alignItems: 'center',
  },
  errorContainer: {
    height: 220,
    justifyContent: 'center',
    alignItems: 'center',
  },
});

export default ChartComponent;
'''
    
    with open("mobile_app/src/components/charts/ChartComponent.js", "w") as f:
        f.write(chart_component)
    
    # Dashboard Component
    dashboard_component = '''/**
 * Mobile Dashboard Component
 * Main dashboard view with multiple charts and widgets
 */

import React, { useEffect, useState, useCallback } from 'react';
import {
  View,
  ScrollView,
  StyleSheet,
  RefreshControl,
  Alert,
  Dimensions,
} from 'react-native';
import { Text, Card, Button, SearchBar } from 'react-native-elements';
import { useSelector, useDispatch } from 'react-redux';
import { FlatGrid } from 'react-native-super-grid';
import { fetchDashboards, fetchDashboardData } from '../../store/slices/dashboardSlice';
import ChartComponent from '../charts/ChartComponent';
import LoadingScreen from '../common/LoadingScreen';
import ErrorMessage from '../common/ErrorMessage';

const { width: screenWidth } = Dimensions.get('window');

const DashboardComponent = ({ navigation }) => {
  const dispatch = useDispatch();
  const { dashboards, dashboardData, isLoading, error } = useSelector(
    (state) => state.dashboard
  );
  const { theme } = useSelector((state) => state.settings);

  const [searchQuery, setSearchQuery] = useState('');
  const [refreshing, setRefreshing] = useState(false);
  const [selectedDashboard, setSelectedDashboard] = useState(null);

  useEffect(() => {
    loadDashboards();
  }, []);

  const loadDashboards = useCallback(async () => {
    try {
      await dispatch(fetchDashboards()).unwrap();
    } catch (error) {
      console.error('Error loading dashboards:', error);
    }
  }, [dispatch]);

  const onRefresh = useCallback(async () => {
    setRefreshing(true);
    await loadDashboards();
    setRefreshing(false);
  }, [loadDashboards]);

  const loadDashboardData = async (dashboardId) => {
    try {
      await dispatch(fetchDashboardData(dashboardId)).unwrap();
      setSelectedDashboard(dashboardId);
    } catch (error) {
      Alert.alert('Error', 'Failed to load dashboard data');
    }
  };

  const renderDashboardItem = ({ item }) => (
    <Card
      containerStyle={[
        styles.dashboardCard,
        { backgroundColor: theme.cardBackground }
      ]}
      onPress={() => {
        loadDashboardData(item.id);
        navigation.navigate('Chart', { dashboardId: item.id });
      }}
    >
      <View style={styles.dashboardHeader}>
        <Text h4 style={{ color: theme.textColor }}>
          {item.name}
        </Text>
        <Text style={{ color: theme.secondaryText }}>
          {item.description || 'No description'}
        </Text>
      </View>
      
      <View style={styles.dashboardMetrics}>
        <View style={styles.metricItem}>
          <Text style={[styles.metricLabel, { color: theme.secondaryText }]}>
            Widgets
          </Text>
          <Text style={[styles.metricValue, { color: theme.textColor }]}>
            {item.widgets?.length || 0}
          </Text>
        </View>
        
        <View style={styles.metricItem}>
          <Text style={[styles.metricLabel, { color: theme.secondaryText }]}>
            Last Updated
          </Text>
          <Text style={[styles.metricValue, { color: theme.textColor }]}>
            {item.updatedAt ? new Date(item.updatedAt).toLocaleDateString() : 'N/A'}
          </Text>
        </View>
      </View>
    </Card>
  );

  const renderDashboardData = () => {
    if (!selectedDashboard || !dashboardData[selectedDashboard]) {
      return (
        <View style={styles.noDataContainer}>
          <Text h4 style={{ color: theme.textColor }}>
            Select a dashboard to view data
          </Text>
        </View>
      );
    }

    const data = dashboardData[selectedDashboard];
    const chartWidgets = data.widgets?.filter(widget => widget.type === 'chart') || [];

    if (chartWidgets.length === 0) {
      return (
        <View style={styles.noDataContainer}>
          <Text style={{ color: theme.textColor }}>
            No charts available for this dashboard
          </Text>
        </View>
      );
    }

    return (
      <View style={styles.dataContainer}>
        <Text h4 style={{ color: theme.textColor, marginBottom: 16 }}>
          Charts
        </Text>
        
        <FlatGrid
          itemDimension={screenWidth - 40}
          data={chartWidgets}
          renderItem={({ item }) => (
            <ChartComponent
              chartType={item.chartType}
              data={item.data}
              chartConfig={item.config}
              style={styles.chartWidget}
              onDataPointClick={(dataPoint) => {
                // Handle chart interaction
                console.log('Chart data point clicked:', dataPoint);
              }}
            />
          )}
          keyExtractor={(item) => item.id}
          spacing={16}
        />
      </View>
    );
  };

  if (isLoading && !refreshing) {
    return <LoadingScreen />;
  }

  const filteredDashboards = dashboards.filter(dashboard =>
    dashboard.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    (dashboard.description && dashboard.description.toLowerCase().includes(searchQuery.toLowerCase()))
  );

  return (
    <View style={[styles.container, { backgroundColor: theme.backgroundColor }]}>
      <ScrollView
        style={styles.scrollView}
        refreshControl={
          <RefreshControl
            refreshing={refreshing}
            onRefresh={onRefresh}
            colors={[theme.primaryColor]}
          />
        }
      >
        <SearchBar
          placeholder="Search dashboards..."
          onChangeText={setSearchQuery}
          value={searchQuery}
          containerStyle={styles.searchContainer}
          inputContainerStyle={styles.searchInputContainer}
          inputStyle={{ color: theme.textColor }}
          searchIcon={{ color: theme.secondaryText }}
          clearIcon={{ color: theme.secondaryText }}
          placeholderTextColor={theme.secondaryText}
        />

        {error && (
          <ErrorMessage
            message={error}
            onRetry={loadDashboards}
            style={styles.errorContainer}
          />
        )}

        <View style={styles.contentContainer}>
          <Text h3 style={[styles.sectionTitle, { color: theme.textColor }]}>
            My Dashboards
          </Text>
          
          <FlatGrid
            itemDimension={screenWidth - 32}
            data={filteredDashboards}
            renderItem={renderDashboardItem}
            keyExtractor={(item) => item.id}
            spacing={16}
            style={styles.gridContainer}
          />

          {renderDashboardData()}
        </View>
      </ScrollView>

      <Button
        title="Create Dashboard"
        onPress={() => navigation.navigate('CreateDashboard')}
        buttonStyle={[
          styles.fabButton,
          { backgroundColor: theme.primaryColor }
        ]}
        icon={{
          name: 'plus',
          type: 'material-community',
          color: 'white',
        }}
      />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  scrollView: {
    flex: 1,
  },
  contentContainer: {
    padding: 16,
  },
  sectionTitle: {
    marginBottom: 16,
  },
  searchContainer: {
    backgroundColor: 'transparent',
    borderTopWidth: 0,
    borderBottomWidth: 0,
    paddingHorizontal: 16,
  },
  searchInputContainer: {
    backgroundColor: 'rgba(255, 255, 255, 0.1)',
    borderRadius: 25,
  },
  dashboardCard: {
    borderRadius: 12,
    elevation: 3,
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.1,
    shadowRadius: 4,
  },
  dashboardHeader: {
    marginBottom: 16,
  },
  dashboardMetrics: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  metricItem: {
    alignItems: 'center',
  },
  metricLabel: {
    fontSize: 12,
    marginBottom: 4,
  },
  metricValue: {
    fontSize: 16,
    fontWeight: 'bold',
  },
  chartWidget: {
    marginBottom: 16,
  },
  dataContainer: {
    marginTop: 24,
  },
  noDataContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    padding: 32,
    minHeight: 200,
  },
  errorContainer: {
    margin: 16,
  },
  fabButton: {
    position: 'absolute',
    margin: 16,
    right: 0,
    bottom: 0,
    borderRadius: 28,
    width: 56,
    height: 56,
  },
  gridContainer: {
    marginBottom: 24,
  },
});

export default DashboardComponent;
'''
    
    with open("mobile_app/src/components/dashboards/DashboardComponent.js", "w") as f:
        f.write(dashboard_component)
    
    # Common Components
    loading_screen = '''/**
 * Loading Screen Component
 * Shows loading state with branded content
 */

import React from 'react';
import { View, ActivityIndicator, StyleSheet } from 'react-native';
import { Text } from 'react-native-elements';
import { useSelector } from 'react-redux';

const LoadingScreen = ({ message = 'Loading...', size = 'large' }) => {
  const { theme } = useSelector((state) => state.settings);

  return (
    <View style={[styles.container, { backgroundColor: theme.backgroundColor }]}>
      <View style={styles.content}>
        <ActivityIndicator size={size} color={theme.primaryColor} />
        <Text h4 style={[styles.message, { color: theme.textColor }]}>
          {message}
        </Text>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  content: {
    alignItems: 'center',
  },
  message: {
    marginTop: 16,
  },
});

export default LoadingScreen;
'''
    
    with open("mobile_app/src/components/common/LoadingScreen.js", "w") as f:
        f.write(loading_screen)
    
    logger.info("Component layer generated")

def generate_screens():
    """Generate main app screens"""
    # Login Screen
    login_screen = '''/**
 * Login Screen
 * User authentication and login form
 */

import React, { useState } from 'react';
import { View, StyleSheet, KeyboardAvoidingView, Platform, Alert } from 'react-native';
import { Text, Input, Button, Card, SocialIcon } from 'react-native-elements';
import { useDispatch, useSelector } from 'react-redux';
import { LinearGradient } from 'expo-linear-gradient';
import { useNavigation } from '@react-navigation/native';
import { loginUser } from '../../store/slices/authSlice';
import { colors } from '../../utils/theme';

const LoginScreen = () => {
  const dispatch = useDispatch();
  const navigation = useNavigation();
  const { isLoading, error } = useSelector((state) => state.auth);

  const [formData, setFormData] = useState({
    email: '',
    password: '',
  });

  const [validationErrors, setValidationErrors] = useState({});

  const validateForm = () => {
    const errors = {};

    if (!formData.email) {
      errors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      errors.email = 'Please enter a valid email';
    }

    if (!formData.password) {
      errors.password = 'Password is required';
    } else if (formData.password.length < 6) {
      errors.password = 'Password must be at least 6 characters';
    }

    setValidationErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleLogin = async () => {
    if (!validateForm()) {
      return;
    }

    try {
      await dispatch(loginUser({
        email: formData.email,
        password: formData.password
      })).unwrap();
      
      Alert.alert('Success', 'Login successful!');
    } catch (error) {
      Alert.alert('Login Failed', error);
    }
  };

  const handleSocialLogin = (provider) => {
    Alert.alert('Coming Soon', `${provider} login will be available soon!`);
  };

  return (
    <KeyboardAvoidingView
      style={styles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <LinearGradient
        colors={colors.gradient}
        style={styles.gradient}
      >
        <View style={styles.content}>
          <View style={styles.header}>
            <Text h1 style={styles.logo}>
              PowerPy
            </Text>
            <Text h4 style={styles.subtitle}>
              Business Intelligence Platform
            </Text>
          </View>

          <Card containerStyle={styles.card}>
            <Input
              placeholder="Email"
              leftIcon={{ type: 'material', name: 'email', color: colors.primary }}
              value={formData.email}
              onChangeText={(text) => setFormData({ ...formData, email: text })}
              errorMessage={validationErrors.email}
              autoCapitalize="none"
              keyboardType="email-address"
            />

            <Input
              placeholder="Password"
              leftIcon={{ type: 'material', name: 'lock', color: colors.primary }}
              value={formData.password}
              onChangeText={(text) => setFormData({ ...formData, password: text })}
              errorMessage={validationErrors.password}
              secureTextEntry
            />

            <Button
              title="Login"
              onPress={handleLogin}
              loading={isLoading}
              buttonStyle={styles.loginButton}
              containerStyle={styles.buttonContainer}
            />

            <Button
              title="Forgot Password?"
              type="clear"
              onPress={() => navigation.navigate('ForgotPassword')}
              titleStyle={styles.forgotPassword}
            />
          </Card>

          <View style={styles.socialContainer}>
            <Text style={styles.orText}>Or continue with</Text>
            
            <View style={styles.socialButtons}>
              <SocialIcon
                title="Google"
                button
                type="google"
                onPress={() => handleSocialLogin('Google')}
                style={styles.socialButton}
              />
              
              <SocialIcon
                title="Microsoft"
                button
                type="microsoft"
                onPress={() => handleSocialLogin('Microsoft')}
                style={styles.socialButton}
              />
            </View>
          </View>

          <View style={styles.footer}>
            <Text style={styles.footerText}>
              Don't have an account?{' '}
              <Text
                style={styles.signUpLink}
                onPress={() => navigation.navigate('Register')}
              >
                Sign up
              </Text>
            </Text>
          </View>
        </View>
      </LinearGradient>
    </KeyboardAvoidingView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  gradient: {
    flex: 1,
  },
  content: {
    flex: 1,
    justifyContent: 'center',
    paddingHorizontal: 32,
  },
  header: {
    alignItems: 'center',
    marginBottom: 32,
  },
  logo: {
    color: 'white',
    fontWeight: 'bold',
    marginBottom: 8,
  },
  subtitle: {
    color: 'white',
    textAlign: 'center',
  },
  card: {
    borderRadius: 12,
    elevation: 8,
    shadowOffset: {
      width: 0,
      height: 4,
    },
    shadowOpacity: 0.3,
    shadowRadius: 8,
  },
  buttonContainer: {
    marginTop: 16,
  },
  loginButton: {
    borderRadius: 8,
    height: 50,
  },
  forgotPassword: {
    color: colors.primary,
  },
  socialContainer: {
    alignItems: 'center',
    marginTop: 24,
  },
  orText: {
    color: 'white',
    marginBottom: 16,
  },
  socialButtons: {
    flexDirection: 'row',
    justifyContent: 'center',
  },
  socialButton: {
    borderRadius: 8,
    marginHorizontal: 8,
  },
  footer: {
    alignItems: 'center',
    marginTop: 32,
  },
  footerText: {
    color: 'white',
    textAlign: 'center',
  },
  signUpLink: {
    color: colors.primary,
    fontWeight: 'bold',
  },
});

export default LoginScreen;
'''
    
    with open("mobile_app/src/screens/auth/LoginScreen.js", "w") as f:
        f.write(login_screen)
    
    # Dashboard Screen
    dashboard_screen = '''/**
 * Dashboard Screen
 * Main dashboard view with charts and analytics
 */

import React, { useEffect } from 'react';
import { View, StyleSheet } from 'react-native';
import { useSelector, useDispatch } from 'react-redux';
import DashboardComponent from '../../components/dashboards/DashboardComponent';

const DashboardScreen = ({ navigation }) => {
  const dispatch = useDispatch();

  // Auto-refresh dashboard data every 30 seconds
  useEffect(() => {
    const interval = setInterval(() => {
      // Trigger data refresh if needed
    }, 30000);

    return () => clearInterval(interval);
  }, []);

  return (
    <View style={styles.container}>
      <DashboardComponent navigation={navigation} />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
});

export default DashboardScreen;
'''
    
    with open("mobile_app/src/screens/dashboards/DashboardScreen.js", "w") as f:
        f.write(dashboard_screen)
    
    logger.info("Screen components generated")

def generate_utils():
    """Generate utility files and configuration"""
    # Theme Configuration
    theme_config = '''/**
 * Theme Configuration
 * Global theme and styling configuration for the app
 */

export const colors = {
  primary: '#4A90E2',
  secondary: '#50C878',
  accent: '#FF6B6B',
  background: '#F8F9FA',
  surface: '#FFFFFF',
  error: '#DC3545',
  warning: '#FFC107',
  info: '#17A2B8',
  success: '#28A745',
  
  // Text colors
  text: '#212529',
  textSecondary: '#6C757D',
  textLight: '#ADB5BD',
  
  // Border and divider
  border: '#DEE2E6',
  divider: '#E9ECEF',
  
  // Gradient
  gradient: ['#4A90E2', '#357ABD'],
  
  // Chart colors
  chart: {
    primary: '#4A90E2',
    secondary: '#50C878',
    tertiary: '#FF6B6B',
    quaternary: '#FFC107',
    quinary: '#17A2B8',
  }
};

export const spacing = {
  xs: 4,
  sm: 8,
  md: 16,
  lg: 24,
  xl: 32,
  xxl: 48,
};

export const typography = {
  h1: {
    fontSize: 32,
    fontWeight: 'bold',
    lineHeight: 40,
  },
  h2: {
    fontSize: 24,
    fontWeight: 'bold',
    lineHeight: 32,
  },
  h3: {
    fontSize: 20,
    fontWeight: '600',
    lineHeight: 28,
  },
  h4: {
    fontSize: 18,
    fontWeight: '600',
    lineHeight: 24,
  },
  body: {
    fontSize: 16,
    fontWeight: 'normal',
    lineHeight: 24,
  },
  caption: {
    fontSize: 14,
    fontWeight: 'normal',
    lineHeight: 20,
  },
  small: {
    fontSize: 12,
    fontWeight: 'normal',
    lineHeight: 16,
  },
};

export const borderRadius = {
  sm: 4,
  md: 8,
  lg: 12,
  xl: 16,
  round: 999,
};

export const elevation = {
  sm: {
    elevation: 2,
    shadowOffset: {
      width: 0,
      height: 1,
    },
    shadowOpacity: 0.22,
    shadowRadius: 2.22,
  },
  md: {
    elevation: 4,
    shadowOffset: {
      width: 0,
      height: 2,
    },
    shadowOpacity: 0.23,
    shadowRadius: 2.62,
  },
  lg: {
    elevation: 8,
    shadowOffset: {
      width: 0,
      height: 4,
    },
    shadowOpacity: 0.3,
    shadowRadius: 4.65,
  },
};

// Theme presets
export const lightTheme = {
  colors: {
    ...colors,
    background: '#FFFFFF',
    surface: '#F8F9FA',
    text: '#212529',
    textSecondary: '#6C757D',
    cardBackground: '#FFFFFF',
    primaryColor: '#4A90E2',
  },
  spacing,
  typography,
  borderRadius,
  elevation,
};

export const darkTheme = {
  colors: {
    ...colors,
    primary: '#64B5F6',
    secondary: '#81C784',
    background: '#121212',
    surface: '#1E1E1E',
    text: '#FFFFFF',
    textSecondary: '#B0B0B0',
    cardBackground: '#2C2C2C',
    primaryColor: '#64B5F6',
  },
  spacing,
  typography,
  borderRadius,
  elevation,
};
'''
    
    with open("mobile_app/src/utils/theme.js", "w") as f:
        f.write(theme_config)
    
    # Constants
    constants = '''/**
 * Application Constants
 * Global constants used throughout the app
 */

// API Configuration
export const API_CONFIG = {
  BASE_URL: 'https://api.powerpy.com/v1',
  TIMEOUT: 30000,
  RETRY_ATTEMPTS: 3,
  RETRY_DELAY: 1000,
};

// Authentication
export const AUTH_CONFIG = {
  TOKEN_KEY: 'accessToken',
  REFRESH_TOKEN_KEY: 'refreshToken',
  USER_KEY: 'user',
  SESSION_TIMEOUT: 3600000, // 1 hour in milliseconds
};

// Storage Keys
export const STORAGE_KEYS = {
  USER_PREFERENCES: 'userPreferences',
  CACHED_DATA: 'cachedData',
  OFFLINE_QUEUE: 'offlineQueue',
  THEME: 'theme',
  LANGUAGE: 'language',
};

// Chart Configuration
export const CHART_CONFIG = {
  ANIMATION_DURATION: 300,
  COLORS: [
    '#4A90E2',
    '#50C878',
    '#FF6B6B',
    '#FFC107',
    '#17A2B8',
    '#9C27B0',
    '#FF9800',
    '#607D8B',
  ],
  DEFAULTS: {
    height: 220,
    width: 320,
    decimalPlaces: 2,
    format: 'dd/MM',
  },
};

// Date Formats
export const DATE_FORMATS = {
  SHORT: 'MMM DD',
  MEDIUM: 'MMM DD, YYYY',
  LONG: 'MMMM DD, YYYY',
  TIME: 'HH:mm',
  DATETIME: 'MMM DD, YYYY HH:mm',
};

// File Upload
export const UPLOAD_CONFIG = {
  MAX_FILE_SIZE: 10 * 1024 * 1024, // 10MB
  ALLOWED_TYPES: ['image/jpeg', 'image/png', 'image/gif', 'application/pdf'],
  CHUNK_SIZE: 1024 * 1024, // 1MB
};

// Push Notifications
export const NOTIFICATION_CONFIG = {
  CHANNEL_ID: 'powerpy_channel',
  IMPORTANCE: 'high',
  SOUND: 'default',
};

// Error Messages
export const ERROR_MESSAGES = {
  NETWORK_ERROR: 'Network error. Please check your connection.',
  SERVER_ERROR: 'Server error. Please try again later.',
  UNAUTHORIZED: 'You are not authorized to perform this action.',
  FORBIDDEN: 'Access denied.',
  NOT_FOUND: 'The requested resource was not found.',
  TIMEOUT: 'Request timeout. Please try again.',
  VALIDATION_ERROR: 'Please check your input and try again.',
  UNKNOWN_ERROR: 'An unexpected error occurred. Please try again.',
};

// Success Messages
export const SUCCESS_MESSAGES = {
  LOGIN_SUCCESS: 'Login successful!',
  LOGOUT_SUCCESS: 'Logged out successfully!',
  DATA_SAVED: 'Data saved successfully!',
  FILE_UPLOADED: 'File uploaded successfully!',
  PASSWORD_CHANGED: 'Password changed successfully!',
  PROFILE_UPDATED: 'Profile updated successfully!',
};

// Validation Rules
export const VALIDATION_RULES = {
  EMAIL: /^[A-Z0-9._%+-]+@[A-Z0-9.-]+\\.[A-Z]{2,}$/i,
  PASSWORD_MIN_LENGTH: 8,
  PHONE: /^\\+?[1-9]\\d{1,14}$/,
  USERNAME: /^[a-zA-Z0-9_]{3,20}$/,
};

// Screen Names (for navigation)
export const SCREENS = {
  LOGIN: 'Login',
  REGISTER: 'Register',
  FORGOT_PASSWORD: 'ForgotPassword',
  DASHBOARD: 'Dashboard',
  CHART: 'Chart',
  REPORTS: 'Reports',
  SETTINGS: 'Settings',
  PROFILE: 'Profile',
};

// Animation Durations
export const ANIMATION_DURATION = {
  FAST: 200,
  MEDIUM: 300,
  SLOW: 500,
};

// Layout Dimensions
export const LAYOUT = {
  HEADER_HEIGHT: 60,
  TAB_BAR_HEIGHT: 60,
  DRAWER_WIDTH: 300,
  BORDER_RADIUS: 8,
  CARD_PADDING: 16,
};

// Feature Flags
export const FEATURES = {
  OFFLINE_MODE: true,
  PUSH_NOTIFICATIONS: true,
  SOCIAL_LOGIN: false,
  BIOMETRIC_AUTH: true,
  DARK_MODE: true,
  ANALYTICS: true,
};
'''
    
    with open("mobile_app/src/utils/constants.js", "w") as f:
        f.write(constants)
    
    logger.info("Utility files generated")

def generate_ios_config():
    """Generate iOS specific configuration files"""
    # Info.plist for iOS
    info_plist = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleDevelopmentRegion</key>
    <string>en</string>
    <key>CFBundleDisplayName</key>
    <string>PowerPy</string>
    <key>CFBundleExecutable</key>
    <string>$(EXECUTABLE_NAME)</string>
    <key>CFBundleIdentifier</key>
    <string>$(PRODUCT_BUNDLE_IDENTIFIER)</string>
    <key>CFBundleInfoDictionaryVersion</key>
    <string>6.0</string>
    <key>CFBundleName</key>
    <string>$(PRODUCT_NAME)</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>CFBundleShortVersionString</key>
    <string>$(MARKETING_VERSION)</string>
    <key>CFBundleSignature</key>
    <string>????</string>
    <key>CFBundleVersion</key>
    <string>$(CURRENT_PROJECT_VERSION)</string>
    <key>LSRequiresIPhoneOS</key>
    <true/>
    <key>NSAppTransportSecurity</key>
    <dict>
        <key>NSAllowsArbitraryLoads</key>
        <false/>
        <key>NSExceptionDomains</key>
        <dict>
            <key>api.powerpy.com</key>
            <dict>
                <key>NSExceptionRequiresForwardSecrecy</key>
                <false/>
                <key>NSExceptionMinimumTLSVersion</key>
                <string>TLSv1.0</string>
                <key>NSIncludesSubdomains</key>
                <true/>
                <key>NSThirdPartyExceptionRequiresForwardSecrecy</key>
                <false/>
            </dict>
        </dict>
    </dict>
    <key>NSLocationWhenInUseUsageDescription</key>
    <string>This app needs location access to show relevant data based on your location.</string>
    <key>NSPhotoLibraryUsageDescription</key>
    <string>This app needs photo library access to upload images for your dashboards.</string>
    <key>NSUserNotificationsUsageDescription</key>
    <string>This app needs notification access to send you important updates and alerts.</string>
    <key>UILaunchStoryboardName</key>
    <string>LaunchScreen</string>
    <key>UIRequiredDeviceCapabilities</key>
    <array>
        <string>armv7</string>
    </array>
    <key>UISupportedInterfaceOrientations</key>
    <array>
        <string>UIInterfaceOrientationPortrait</string>
        <string>UIInterfaceOrientationLandscapeLeft</string>
        <string>UIInterfaceOrientationLandscapeRight</string>
    </array>
    <key>UISupportedInterfaceOrientations~ipad</key>
    <array>
        <string>UIInterfaceOrientationPortrait</string>
        <string>UIInterfaceOrientationPortraitUpsideDown</string>
        <string>UIInterfaceOrientationLandscapeLeft</string>
        <string>UIInterfaceOrientationLandscapeRight</string>
    </array>
    <key>UIViewControllerBasedStatusBarAppearance</key>
    <false/>
    <key>LSApplicationCategoryType</key>
    <string>public.app-category.business</string>
    <key>NSFaceIDUsageDescription</key>
    <string>Use Face ID to quickly and securely access your business intelligence data.</string>
</dict>
</plist>
'''
    
    with open("mobile_app/ios/PowerPy/Info.plist", "w") as f:
        f.write(info_plist)
    
    logger.info("iOS configuration files generated")

def generate_android_config():
    """Generate Android specific configuration files"""
    # AndroidManifest.xml
    android_manifest = '''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:tools="http://schemas.android.com/tools">

    <!-- Permissions -->
    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
    <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
    <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />
    <uses-permission android:name="android.permission.CAMERA" />
    <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" />
    <uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" />
    <uses-permission android:name="android.permission.USE_BIOMETRIC" />
    <uses-permission android:name="android.permission.USE_FINGERPRINT" />
    <uses-permission android:name="com.google.android.c2dm.permission.RECEIVE" />
    <uses-permission android:name="android.permission.VIBRATE" />
    <uses-permission android:name="android.permission.WAKE_LOCK" />
    <uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED" />

    <application
        android:name=".MainApplication"
        android:label="@string/app_name"
        android:icon="@mipmap/ic_launcher"
        android:roundIcon="@mipmap/ic_launcher_round"
        android:allowBackup="false"
        android:theme="@style/AppTheme"
        android:usesCleartextTraffic="true"
        android:requestLegacyExternalStorage="true"
        tools:targetApi="28">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:launchMode="singleTop"
            android:theme="@style/LaunchTheme"
            android:windowSoftInputMode="adjustResize"
            android:screenOrientation="portrait">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>

            <!-- Deep linking -->
            <intent-filter android:autoVerify="true">
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.BROWSABLE" />
                <data android:scheme="powerpy" />
            </intent-filter>
        </activity>

        <!-- Firebase Cloud Messaging -->
        <service
            android:name=".services.MessagingService"
            android:exported="false">
            <intent-filter>
                <action android:name="com.google.firebase.MESSAGING_EVENT" />
            </intent-filter>
        </service>

        <!-- Biometric authentication -->
        <activity
            android:name=".BiometricActivity"
            android:exported="false"
            android:theme="@style/Theme.AppCompat.Light.NoActionBar" />

        <!-- File provider for sharing -->
        <provider
            android:name="androidx.core.content.FileProvider"
            android:authorities="${applicationId}.fileprovider"
            android:exported="false"
            android:grantUriPermissions="true">
            <meta-data
                android:name="android.support.FILE_PROVIDER_PATHS"
                android:resource="@xml/file_paths" />
        </provider>

        <!-- Splash screen activity -->
        <activity
            android:name=".SplashActivity"
            android:exported="false"
            android:theme="@style/SplashTheme" />
    </application>

    <!-- Play Services -->
    <uses-feature
        android:name="android.hardware.camera"
        android:required="false" />
    <uses-feature
        android:name="android.hardware.camera.autofocus"
        android:required="false" />
    <uses-feature
        android:name="android.hardware.location"
        android:required="false" />
    <uses-feature
        android:name="android.hardware.location.gps"
        android:required="false" />
    <uses-feature
        android:name="android.hardware.location.network"
        android:required="false" />

</manifest>
'''
    
    with open("mobile_app/android/app/src/main/AndroidManifest.xml", "w") as f:
        f.write(android_manifest)
    
    # Build.gradle for Android
    build_gradle = '''apply plugin: "com.android.application"
apply plugin: "com.facebook.react"

import com.android.build.OutputFile

project.ext.react = [
    enableHermes: true,
    entryFile: "index.js",
    iconDirs: ["../../node_modules/react-native-vector-icons/Fonts"],
]

apply from: "../../node_modules/@react-native-community/cli-platform-android/native_modules.gradle"; applyNativeModulesAppBuildGradle(project)

android {
    compileSdkVersion rootProject.ext.compileSdkVersion
    namespace "com.powerpy"

    defaultConfig {
        applicationId "com.powerpy"
        minSdkVersion rootProject.ext.minSdkVersion
        targetSdkVersion rootProject.ext.targetSdkVersion
        versionCode 1
        versionName "1.0.0"
        multiDexEnabled true
        testInstrumentationRunner "androidx.test.runner.AndroidJUnitRunner"
    }

    signingConfigs {
        debug {
            storeFile file('debug.keystore')
            storePassword 'android'
            keyAlias 'androiddebugkey'
            keyPassword 'android'
        }
        release {
            if (project.hasProperty('MYAPP_RELEASE_STORE_FILE')) {
                storeFile file(MYAPP_RELEASE_STORE_FILE)
                storePassword MYAPP_RELEASE_STORE_PASSWORD
                keyAlias MYAPP_RELEASE_KEY_ALIAS
                keyPassword MYAPP_RELEASE_KEY_PASSWORD
            }
        }
    }

    splits {
        abi {
            reset()
            enable enableSeparateBuildPerCPUArchitecture
            universalApk false
            include "armeabi-v7a", "x86", "arm64-v8a", "x86_64"
        }
    }

    buildTypes {
        debug {
            signingConfig signingConfigs.debug
        }
        release {
            minifyEnabled enableProguardInReleaseBuilds
            proguardFiles getDefaultProguardFile("proguard-android.txt"), "proguard-rules.pro"
            signingConfig signingConfigs.release
        }
    }

    applicationVariants.all { variant ->
        variant.outputs.each { output ->
            def versionCodes = ["armeabi-v7a": 1, "x86": 2, "arm64-v8a": 3, "x86_64": 4]
            def abi = output.getFilter(OutputFile.ABI)
            if (abi != null) {
                output.versionCodeOverride =
                    defaultConfig.versionCode * 1000 + versionCodes.get(abi)
            }
        }
    }
}

dependencies {
    implementation fileTree(dir: "libs", include: ["*.jar"])
    implementation "com.facebook.react:react-native:+"
    implementation 'androidx.appcompat:appcompat:1.4.1'
    implementation 'androidx.swiperefreshlayout:swiperefreshlayout:1.0.0'
    implementation 'androidx.core:core:1.7.0'
    implementation 'androidx.biometric:biometric:1.0.0'
    implementation 'com.google.android.material:material:1.4.0'
    
    // Firebase
    implementation 'com.google.firebase:firebase-analytics:20.1.0'
    implementation 'com.google.firebase:firebase-messaging:23.0.0'
    
    // Network
    implementation 'com.squareup.okhttp3:okhttp:4.9.1'
    implementation 'com.squareup.okhttp3:logging-interceptor:4.9.1'
    
    // Image loading
    implementation 'com.github.bumptech.glide:glide:4.12.0'
    
    // Database
    implementation 'androidx.room:room-runtime:2.3.0'
    annotationProcessor 'androidx.room:room-compiler:2.3.0'
    
    // Testing
    testImplementation 'junit:junit:4.13.2'
    androidTestImplementation 'androidx.test.ext:junit:1.1.3'
    androidTestImplementation 'androidx.test.espresso:espresso-core:3.4.0'
}

task copyDownloadableDepsToLibs(type: Copy) {
    from configurations.implementation
    into 'libs'
}

apply plugin: 'com.google.gms.google-services'
'''
    
    with open("mobile_app/android/app/build.gradle", "w") as f:
        f.write(build_gradle)
    
    logger.info("Android configuration files generated")

def generate_readme():
    """Generate README for mobile app"""
    readme_content = '''# PowerPy Mobile App

A native mobile application for the PowerPy Business Intelligence Platform, built with React Native for iOS and Android.

## Features

- **Dashboard Visualization**: View and interact with business intelligence dashboards
- **Chart Analysis**: Interactive charts with drill-down capabilities
- **Offline Support**: Access cached data and charts when offline
- **Real-time Updates**: Push notifications and live data updates
- **Biometric Authentication**: Secure login with Face ID and Touch ID
- **Responsive Design**: Optimized for various screen sizes and orientations
- **Push Notifications**: Stay updated with important alerts and insights

## Technology Stack

- **Framework**: React Native 0.72.7
- **Navigation**: React Navigation v6
- **State Management**: Redux Toolkit with Redux Persist
- **Charts**: Victory Native, React Native Chart Kit
- **UI Components**: React Native Elements
- **Animations**: React Native Reanimated
- **Maps**: React Native Maps
- **Notifications**: React Native Push Notification
- **Storage**: AsyncStorage with encryption
- **Charts Library**: Victory Native, React Native SVG

## Installation

### Prerequisites

- Node.js 16+ and npm/yarn
- React Native CLI
- Android Studio (for Android development)
- Xcode (for iOS development)
- CocoaPods (for iOS dependencies)

### Setup

1. Clone the repository and navigate to the mobile app directory:
```bash
cd mobile_app
```

2. Install dependencies:
```bash
npm install
# or
yarn install
```

3. For iOS, install CocoaPods dependencies:
```bash
cd ios
pod install
cd ..
```

4. Configure environment variables:
Create a `.env` file in the root directory:
```env
API_BASE_URL=https://api.powerpy.com/v1
ENVIRONMENT=development
ENABLE_OFFLINE=true
ENABLE_PUSH_NOTIFICATIONS=true
```

## Development

### Running the App

#### iOS
```bash
npm run ios
# or
react-native run-ios
```

#### Android
```bash
npm run android
# or
react-native run-android
```

#### Metro Bundler
```bash
npm start
# or
react-native start
```

### Project Structure

```
mobile_app/
├── src/
│   ├── components/         # Reusable UI components
│   │   ├── charts/        # Chart components
│   │   ├── dashboards/    # Dashboard components
│   │   ├── auth/         # Authentication components
│   │   └── common/       # Shared components
│   ├── screens/          # Screen components
│   │   ├── auth/         # Authentication screens
│   │   ├── dashboards/   # Dashboard screens
│   │   ├── charts/       # Chart screens
│   │   └── settings/     # Settings screens
│   ├── navigation/       # Navigation configuration
│   ├── services/         # API services and utilities
│   │   ├── api/          # API calls
│   │   ├── auth/         # Authentication service
│   │   ├── data/         # Data management
│   │   └── offline/      # Offline functionality
│   ├── store/            # Redux store and slices
│   ├── utils/            # Utility functions
│   ├── assets/           # Images, fonts, icons
│   └── types/            # TypeScript type definitions
├── ios/                  # iOS native code
├── android/              # Android native code
└── __tests__/            # Test files
```

## Key Components

### Dashboard Component
- Displays multiple charts and widgets
- Supports swipe gestures and pinch-to-zoom
- Real-time data updates
- Offline caching

### Chart Components
- Line charts for trends
- Bar charts for comparisons
- Pie charts for distributions
- Contribution graphs for activity
- Interactive data points

### Authentication
- Email/password login
- Biometric authentication (Face ID/Touch ID)
- Social login (Google, Microsoft)
- Session management

### Offline Support
- Local data caching
- Offline queue for actions
- Background sync when online
- Conflict resolution

## Configuration

### Environment Configuration
- API endpoints
- Feature flags
- Analytics configuration
- Push notification settings

### Build Configuration
- iOS: Configure bundle identifier, signing certificates
- Android: Configure package name, signing keys
- CodePush for over-the-air updates

## Testing

### Unit Tests
```bash
npm test
```

### E2E Tests
```bash
npm run test:e2e
```

### iOS Testing
```bash
npm run test:ios
```

### Android Testing
```bash
npm run test:android
```

## Deployment

### iOS App Store
1. Update version and build numbers
2. Configure signing certificates
3. Archive and upload to App Store Connect
4. Submit for review

### Google Play Store
1. Update version and build numbers
2. Generate signed APK/AAB
3. Upload to Google Play Console
4. Submit for review

### Over-the-Air Updates (CodePush)
```bash
# Android
npm run codepush:android

# iOS
npm run codepush:ios
```

## Performance Optimization

- Image optimization and caching
- List virtualization for large datasets
- Code splitting and lazy loading
- Memory management for charts
- Network request optimization

## Security Features

- Biometric authentication
- Secure token storage
- Certificate pinning for API calls
- App transport security
- Runtime application self-protection (RASP)

## Troubleshooting

### Common Issues

1. **Metro bundler issues**:
   ```bash
   npm start --reset-cache
   ```

2. **iOS build issues**:
   ```bash
   cd ios && pod deintegrate && pod install
   ```

3. **Android build issues**:
   ```bash
   cd android && ./gradlew clean
   ```

4. **Charts not rendering**:
   - Check if React Native SVG is properly linked
   - Verify chart data format
   - Check for memory issues with large datasets

## Contributing

1. Follow the existing code style
2. Write tests for new features
3. Update documentation
4. Test on both iOS and Android
5. Follow the pull request process

## License

MIT License - see LICENSE file for details.

## Support

For support and questions:
- Email: support@powerpy.com
- Documentation: https://docs.powerpy.com/mobile
- Issues: https://github.com/powerpy/mobile-app/issues
'''
    
    with open("mobile_app/README.md", "w") as f:
        f.write(readme_content)
    
    logger.info("Mobile app README generated")

def generate_mobile_app_files():
    """Generate complete mobile application structure and files"""
    logger.info("Starting PowerPy Mobile App generation...")
    
    try:
        # Generate directory structure
        generate_mobile_app_structure()
        
        # Generate configuration files
        generate_package_json()
        generate_main_app()
        
        # Generate navigation
        generate_navigation()
        
        # Generate Redux store
        generate_redux_store()
        
        # Generate services
        generate_services()
        
        # Generate components
        generate_components()
        
        # Generate screens
        generate_screens()
        
        # Generate utilities
        generate_utils()
        
        # Generate platform-specific files
        generate_ios_config()
        generate_android_config()
        
        # Generate documentation
        generate_readme()
        
        logger.info("PowerPy Mobile App generation completed successfully!")
        logger.info("Files created in mobile_app/ directory")
        
        return True
        
    except Exception as e:
        logger.error(f"Mobile app generation failed: {str(e)}")
        return False

if __name__ == "__main__":
    success = generate_mobile_app_files()
    if success:
        print("\n🎉 PowerPy Mobile App generated successfully!")
        print("\nNext steps:")
        print("1. Navigate to mobile_app/ directory")
        print("2. Install dependencies: npm install")
        print("3. Follow the README.md for detailed setup instructions")
        print("4. Configure environment variables")
        print("5. Run the app: npm run ios or npm run android")
    else:
        print("\n❌ Mobile app generation failed. Please check the logs.")