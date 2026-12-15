import type { Icon as SolarIcon, IconProps as SolarIconProps } from '@solar-icons/react-native/lib/types';
import { cssInterop } from 'nativewind';
import * as React from 'react';

import { TextClassContext } from '@/components/ui/text';
import { cn } from '@/lib/utils';

// React Native Reusables' Icon wrapper, adapted from lucide to Solar icons.
// Import icons one by one, e.g. import { CameraIcon } from '@solar-icons/react-native/linear/camera'.
type IconProps = SolarIconProps & { as: SolarIcon; className?: string };

function IconImpl({ as: IconComponent, ...props }: IconProps) {
  return <IconComponent {...props} />;
}

cssInterop(IconImpl, {
  className: {
    target: 'style',
    nativeStyleToProp: {
      color: 'color',
      height: 'size',
      width: 'size',
    },
  },
});

/** One size and one stroke across the app: 24 px, 1.75 stroke. */
function Icon({ as: IconComponent, className, size = 24, strokeWidth = 1.75, ...props }: IconProps) {
  const textClass = React.useContext(TextClassContext);
  return (
    <IconImpl
      as={IconComponent}
      className={cn('text-foreground', textClass, className)}
      size={size}
      strokeWidth={strokeWidth}
      isolated
      {...props}
    />
  );
}

export { Icon };
