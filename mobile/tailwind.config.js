const { hairlineWidth } = require('nativewind/theme');

/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class',
  content: ['./app/**/*.{ts,tsx}', './components/**/*.{ts,tsx}', './src/**/*.{ts,tsx}'],
  presets: [require('nativewind/preset')],
  theme: {
    extend: {
      colors: {
        border: 'hsl(var(--border))',
        input: 'hsl(var(--input))',
        ring: 'hsl(var(--ring))',
        background: 'hsl(var(--background))',
        foreground: 'hsl(var(--foreground))',
        primary: { DEFAULT: 'hsl(var(--primary))', foreground: 'hsl(var(--primary-foreground))' },
        secondary: { DEFAULT: 'hsl(var(--secondary))', foreground: 'hsl(var(--secondary-foreground))' },
        destructive: { DEFAULT: 'hsl(var(--destructive))', foreground: 'hsl(var(--destructive-foreground))' },
        muted: { DEFAULT: 'hsl(var(--muted))', foreground: 'hsl(var(--muted-foreground))' },
        accent: { DEFAULT: 'hsl(var(--accent))', foreground: 'hsl(var(--accent-foreground))' },
        popover: { DEFAULT: 'hsl(var(--popover))', foreground: 'hsl(var(--popover-foreground))' },
        card: { DEFAULT: 'hsl(var(--card))', foreground: 'hsl(var(--card-foreground))' },
        caution: { DEFAULT: 'hsl(var(--caution))', soft: 'hsl(var(--caution-soft))' },
        clear: { DEFAULT: 'hsl(var(--primary))', soft: 'hsl(var(--clear-soft))' },
        refused: { DEFAULT: 'hsl(var(--destructive))', soft: 'hsl(var(--refused-soft))' },
      },
      borderRadius: {
        lg: 'var(--radius)',
        md: 'calc(var(--radius) - 2px)',
        sm: 'calc(var(--radius) - 4px)',
      },
      borderWidth: { hairline: hairlineWidth() },
      fontFamily: {
        sans: ['LeafWise-Regular'],
        'sans-medium': ['LeafWise-Medium'],
        'sans-semibold': ['LeafWise-SemiBold'],
      },
      fontSize: {
        // Sized for reading outdoors on a 360 dp wide phone
        caption: ['15px', { lineHeight: '22px' }],
        body: ['17px', { lineHeight: '26px' }],
        lead: ['19px', { lineHeight: '28px' }],
        title: ['24px', { lineHeight: '30px' }],
        display: ['32px', { lineHeight: '38px' }],
        figure: ['44px', { lineHeight: '48px' }],
      },
    },
  },
  plugins: [require('tailwindcss-animate')],
};
