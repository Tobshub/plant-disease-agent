import type { ConfigContext, ExpoConfig } from 'expo/config';

// App id chosen by the owner on 2026-12-15, based on the EAS org tobshub-ltds-organization.
const BUNDLE_ID = process.env.LEAFWISE_BUNDLE_ID ?? 'com.tobshubltdsorganization.leafwise';

export default ({ config }: ConfigContext): ExpoConfig => ({
  ...config,
  name: 'LeafWise',
  slug: 'leafwise',
  scheme: 'leafwise',
  version: '1.0.0',
  orientation: 'portrait',
  icon: './assets/images/icon.png',
  userInterfaceStyle: 'light',
  backgroundColor: '#FFFFFF',
  ios: {
    bundleIdentifier: BUNDLE_ID,
    buildNumber: '1',
    supportsTablet: false,
    infoPlist: {
      ITSAppUsesNonExemptEncryption: false,
    },
    privacyManifests: {
      NSPrivacyTracking: false,
      NSPrivacyTrackingDomains: [],
      NSPrivacyCollectedDataTypes: [],
    },
  },
  android: {
    package: BUNDLE_ID,
    versionCode: 1,
    adaptiveIcon: {
      foregroundImage: './assets/images/adaptive-icon.png',
      monochromeImage: './assets/images/adaptive-icon-mono.png',
      backgroundColor: '#1D5C38',
    },
    // The photo picker uses the system picker; only the camera needs a runtime permission.
    permissions: ['android.permission.CAMERA'],
    blockedPermissions: [
      'android.permission.RECORD_AUDIO',
      'android.permission.READ_EXTERNAL_STORAGE',
      'android.permission.WRITE_EXTERNAL_STORAGE',
      'android.permission.SYSTEM_ALERT_WINDOW',
    ],
    predictiveBackGestureEnabled: false,
  },
  web: {
    favicon: './assets/images/favicon.png',
    bundler: 'metro',
    output: 'single',
  },
  plugins: [
    'expo-router',
    'expo-asset',
    'expo-localization',
    'expo-image',
    [
      'expo-font',
      {
        fonts: [
          './assets/fonts/LeafWise-Regular.ttf',
          './assets/fonts/LeafWise-Medium.ttf',
          './assets/fonts/LeafWise-SemiBold.ttf',
        ],
      },
    ],
    [
      'expo-splash-screen',
      {
        image: './assets/images/splash-icon.png',
        imageWidth: 120,
        backgroundColor: '#FFFFFF',
        resizeMode: 'contain',
      },
    ],
    [
      'expo-image-picker',
      {
        cameraPermission: 'LeafWise uses the camera to photograph a leaf. The photo is checked on this phone and is not uploaded.',
        photosPermission: 'LeafWise opens a leaf photo you choose. The photo is checked on this phone and is not uploaded.',
        microphonePermission: false,
      },
    ],
    // Pins the native onnxruntime version and ABIs; linking is fixed in react-native.config.js
    ['./plugins/with-onnxruntime', { androidVersion: '1.24.3', abis: ['armeabi-v7a', 'arm64-v8a'] }],
  ],
  experiments: {
    typedRoutes: true,
  },
  extra: {
    eas: {
      // EAS project @tobshub-ltds-organization/leafwise
      projectId: process.env.EAS_PROJECT_ID ?? 'a74a2e12-1fb2-461f-a871-05c9d157a3c8',
    },
  },
});
