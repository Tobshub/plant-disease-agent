import { clsx, type ClassValue } from 'clsx';
import { extendTailwindMerge } from 'tailwind-merge';

// Teach tailwind-merge the custom type scale and font families, otherwise
// "text-body" would be treated as a colour and dropped next to "text-foreground".
const twMerge = extendTailwindMerge({
  extend: {
    classGroups: {
      'font-size': [{ text: ['caption', 'body', 'lead', 'title', 'display', 'figure'] }],
      'font-family': [{ font: ['sans', 'sans-medium', 'sans-semibold', 'medium', 'semibold'] }],
    },
  },
});

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}
