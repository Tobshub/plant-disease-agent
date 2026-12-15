// onnxruntime-react-native 1.24.3 ships no react-native.config.js, so Expo autolinking
// skips it and the native module is never registered ("Cannot read property 'install'
// of null"). This is the same config microsoft/onnxruntime PR #28266 adds to the package
// (merged 2026-04-30, not yet released). Delete this block once a release includes it.
module.exports = {
  dependencies: {
    'onnxruntime-react-native': {
      platforms: {
        android: {
          packageImportPath: 'import ai.onnxruntime.reactnative.OnnxruntimePackage;',
          packageInstance: 'new OnnxruntimePackage()',
        },
        ios: {},
      },
    },
  },
};
