import Svg, { G, Path } from 'react-native-svg';

import { COLORS } from '@/lib/theme';

// The LeafWise mark: a leaf inside camera viewfinder corners (same geometry as landing/public/favicon.svg).
export function LogoMark({ size = 32, color = COLORS.primary }: { size?: number; color?: string }) {
  return (
    <Svg width={size} height={size} viewBox="0 0 32 32" accessibilityLabel="LeafWise">
      <G fill="none" stroke={color} strokeWidth={3.4} strokeLinecap="square">
        <Path d="M5 12.5V5h7.5" />
        <Path d="M19.5 5H27v7.5" />
        <Path d="M27 19.5V27h-7.5" />
        <Path d="M12.5 27H5v-7.5" />
      </G>
      <Path fill={color} d="M23.8 7.42c-9.62 0-15.6 4.42-15.6 10.92 0 3.77 2.6 6.24 6.37 6.24 6.37 0 9.23-8.06 9.23-17.16z" />
    </Svg>
  );
}
