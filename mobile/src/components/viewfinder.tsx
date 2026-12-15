import * as React from 'react';
import { View, type ViewProps } from 'react-native';

import { cn } from '@/lib/utils';

// The LeafWise signature: camera viewfinder corner marks. Used only around the
// leaf (home frame, photo preview, the photo on a result), nowhere else.
const CORNER = 'absolute h-7 w-7 border-foreground';

export function Viewfinder({ className, children, inset = 0, ...props }: ViewProps & { inset?: number }) {
  return (
    <View className={cn('relative', className)} {...props}>
      {children}
      <View pointerEvents="none" className="absolute inset-0" style={{ margin: inset }}>
        <View className={cn(CORNER, 'left-0 top-0 rounded-tl-md border-l-4 border-t-4')} />
        <View className={cn(CORNER, 'right-0 top-0 rounded-tr-md border-r-4 border-t-4')} />
        <View className={cn(CORNER, 'bottom-0 left-0 rounded-bl-md border-b-4 border-l-4')} />
        <View className={cn(CORNER, 'bottom-0 right-0 rounded-br-md border-b-4 border-r-4')} />
      </View>
    </View>
  );
}
