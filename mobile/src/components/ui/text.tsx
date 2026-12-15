import { Slot } from '@rn-primitives/slot';
import { cva, type VariantProps } from 'class-variance-authority';
import * as React from 'react';
import { Platform, Text as RNText, type Role } from 'react-native';

import { cn } from '@/lib/utils';

// React Native Reusables' Text, re-tuned to the LeafWise type scale (DESIGN.md).
// Weights come from separate font files, so variants pick a family, never fontWeight.
const textVariants = cva(cn('font-sans text-body text-foreground', Platform.select({ web: 'select-text' })), {
  variants: {
    variant: {
      default: '',
      display: 'font-sans-medium text-display',
      title: 'font-sans-medium text-title',
      heading: 'font-sans-semibold text-lead',
      lead: 'text-lead text-muted-foreground',
      label: 'font-sans-medium text-body',
      caption: 'text-caption text-muted-foreground',
      figure: 'font-sans-medium text-figure',
    },
  },
  defaultVariants: { variant: 'default' },
});

type TextVariantProps = VariantProps<typeof textVariants>;
type TextVariant = NonNullable<TextVariantProps['variant']>;

const ROLE: Partial<Record<TextVariant, Role>> = { display: 'heading', title: 'heading', heading: 'heading' };
const ARIA_LEVEL: Partial<Record<TextVariant, string>> = { display: '1', title: '1', heading: '2' };

const TextClassContext = React.createContext<string | undefined>(undefined);

function Text({
  className,
  asChild = false,
  variant = 'default',
  ...props
}: React.ComponentProps<typeof RNText> & TextVariantProps & { asChild?: boolean }) {
  const textClass = React.useContext(TextClassContext);
  const Component = asChild ? Slot : RNText;
  return (
    <Component
      className={cn(textVariants({ variant }), textClass, className)}
      role={variant ? ROLE[variant] : undefined}
      aria-level={variant ? ARIA_LEVEL[variant] : undefined}
      {...props}
    />
  );
}

export { Text, TextClassContext };
