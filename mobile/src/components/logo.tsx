import Svg, { Path } from 'react-native-svg';

import { COLORS } from '@/lib/theme';

// The LeafWise mark: a leaf with a checkmark (same path as landing/public/favicon.svg).
export function LogoMark({ size = 32, color = COLORS.primary }: { size?: number; color?: string }) {
  return (
    <Svg width={size} height={size} viewBox="0 0 32 32" accessibilityLabel="LeafWise">
      <Path
        fill={color}
        fillRule="evenodd"
        d="M16 1.5C10.4 6.8 4.5 12 4.5 19.5c0 6.2 4.8 10 9.7 10.6L14 32h4l-.2-1.9c4.9-.6 9.7-4.4 9.7-10.6C27.5 12 21.6 6.8 16 1.5zM8 12.2h16v2.6H8zm4.2 6.2 3.6 3.6 6.4-7.2 2.4 2.1-8.8 10-6-6z"
      />
    </Svg>
  );
}
