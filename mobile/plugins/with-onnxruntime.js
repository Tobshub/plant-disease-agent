// Local Expo config plugin for onnxruntime-react-native 1.24.3.
//
// Linking: mobile/react-native.config.js makes Expo autolinking pick the package up
// (Gradle project, MainApplication registration and CocoaPod). The package's own
// app.plugin.js is not used: in 1.24.3 it never registers OnnxruntimePackage, and its
// Podfile line would duplicate the autolinked pod.
//
// This plugin adds what autolinking cannot:
// 1. Pins com.microsoft.onnxruntime:onnxruntime-android to the JS package version.
//    The package's build.gradle asks for "latest.integration", which drifts.
// 2. Limits Android ABIs to real phones (drops x86 emulator libraries).
const { createRunOncePlugin, withProjectBuildGradle, withGradleProperties } = require('expo/config-plugins');
const { mergeContents } = require('@expo/config-plugins/build/utils/generateCode');

const ortPkg = require('onnxruntime-react-native/package.json');

function withOrtVersionPin(config, version) {
  return withProjectBuildGradle(config, (cfg) => {
    cfg.modResults.contents = mergeContents({
      src: cfg.modResults.contents,
      newSrc: [
        'allprojects {',
        '  configurations.all {',
        '    resolutionStrategy.eachDependency { details ->',
        "      if (details.requested.group == 'com.microsoft.onnxruntime' && details.requested.name == 'onnxruntime-android') {",
        `        details.useVersion('${version}')`,
        "        details.because('LeafWise: match onnxruntime-react-native JS version')",
        '      }',
        '    }',
        '  }',
        '}',
        '',
        '// Gradle 9 removed VersionNumber from the default imports, and',
        '// onnxruntime-react-native 1.24.3 still calls VersionNumber.parse in its',
        '// dependencies block. Give that subproject the class back.',
        'subprojects { p ->',
        "  if (p.name == 'onnxruntime-react-native') {",
        '    p.ext.VersionNumber = org.gradle.util.internal.VersionNumber',
        '  }',
        '}',
      ].join('\n'),
      tag: 'leafwise-onnxruntime-pin',
      anchor: /^allprojects \{/m,
      offset: 0,
      comment: '//',
    }).contents;
    return cfg;
  });
}

function withAbis(config, abis) {
  return withGradleProperties(config, (cfg) => {
    cfg.modResults = cfg.modResults.filter((p) => !(p.type === 'property' && p.key === 'reactNativeArchitectures'));
    cfg.modResults.push({ type: 'property', key: 'reactNativeArchitectures', value: abis.join(',') });
    return cfg;
  });
}

function withOnnxruntime(config, props = {}) {
  config = withOrtVersionPin(config, props.androidVersion ?? ortPkg.version);
  if (props.abis?.length) config = withAbis(config, props.abis);
  return config;
}

module.exports = createRunOncePlugin(withOnnxruntime, 'leafwise-with-onnxruntime', '1.0.0');
