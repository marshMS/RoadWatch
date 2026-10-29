import type { Status } from '@/lib/types';

// Same palette as the web admin, so both feel like one product
export const colors = {
  navy: '#143a5c',
  blue: '#1d5fbf',
  blueSoft: '#cde2fb',
  background: '#f8fafc',
  card: '#fdfdfe',
  border: '#e2e8f0',
  text: '#1e293b',
  loud: '#0f172a',
  quiet: '#5b6b80',
  good: '#15803d',
  bad: '#b42318',
  white: '#ffffff',
};

export const statusColors: Record<Status, string> = {
  unconfirmed: '#b45309',
  confirmed: '#1d4ed8',
  resolved: '#15803d',
  expired: '#7c3aed',
};

export const space = { xs: 4, sm: 8, md: 12, lg: 16, xl: 24 };

export const radius = { control: 8, card: 12 };
