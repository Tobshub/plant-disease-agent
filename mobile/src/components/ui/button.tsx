import { cva, type VariantProps } from 'class-variance-authority';
import { Platform, Pressable } from 'react-native';

import { TextClassContext } from '@/components/ui/text';
import { cn } from '@/lib/utils';

// React Native Reusables' Button, sized for thumbs and gloves: 56 dp tall by default.
const buttonVariants = cva(
  cn(
    'group shrink-0 flex-row items-center justify-center gap-3 rounded-lg',
    Platform.select({
      web: 'outline-none transition-colors focus-visible:ring-4 focus-visible:ring-ring/40 disabled:pointer-events-none',
    }),
  ),
  {
    variants: {
      variant: {
        default: cn('bg-primary active:opacity-90', Platform.select({ web: 'hover:bg-primary/90' })),
        outline: cn(
          'border-2 border-foreground bg-background active:bg-secondary',
          Platform.select({ web: 'hover:bg-secondary' }),
        ),
        secondary: cn('bg-secondary active:bg-border', Platform.select({ web: 'hover:bg-border/60' })),
        ghost: cn('active:bg-secondary', Platform.select({ web: 'hover:bg-secondary' })),
        link: '',
      },
      size: {
        default: 'h-14 px-5',
        sm: 'h-12 px-4',
        icon: 'h-12 w-12',
      },
    },
    defaultVariants: { variant: 'default', size: 'default' },
  },
);

const buttonTextVariants = cva(cn('font-sans-semibold text-lead text-foreground', Platform.select({ web: 'pointer-events-none' })), {
  variants: {
    variant: {
      default: 'text-primary-foreground',
      outline: '',
      secondary: 'text-secondary-foreground',
      ghost: '',
      link: 'text-primary underline',
    },
    size: { default: '', sm: 'text-body', icon: '' },
  },
  defaultVariants: { variant: 'default', size: 'default' },
});

type ButtonProps = React.ComponentProps<typeof Pressable> & VariantProps<typeof buttonVariants>;

function Button({ className, variant, size, ...props }: ButtonProps) {
  return (
    <TextClassContext.Provider value={buttonTextVariants({ variant, size })}>
      <Pressable
        className={cn(props.disabled && 'opacity-50', buttonVariants({ variant, size }), className)}
        role="button"
        {...props}
      />
    </TextClassContext.Provider>
  );
}

export { Button, buttonTextVariants, buttonVariants };
export type { ButtonProps };
