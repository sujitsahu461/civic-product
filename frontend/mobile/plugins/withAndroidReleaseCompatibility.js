const { withGradleProperties } = require('expo/config-plugins');

// The optimized build crashed in WorkManager database initialization on API 36.
// Keep these settings across Expo prebuilds until a minified cold start is verified.
module.exports = function withAndroidReleaseCompatibility(config) {
  return withGradleProperties(config, (mod) => {
    for (const key of ['android.enableMinifyInReleaseBuilds', 'android.enableShrinkResourcesInReleaseBuilds']) {
      const entry = mod.modResults.find((item) => item.type === 'property' && item.key === key);
      if (entry) entry.value = 'false';
      else mod.modResults.push({ type: 'property', key, value: 'false' });
    }
    return mod;
  });
};
