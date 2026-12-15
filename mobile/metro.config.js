const { getDefaultConfig } = require('expo/metro-config');
const { withNativeWind } = require('nativewind/metro');

const config = getDefaultConfig(__dirname);
// The on-device model ships inside the app as an asset
config.resolver.assetExts.push('onnx');

module.exports = withNativeWind(config, { input: './global.css', inlineRem: 16 });
