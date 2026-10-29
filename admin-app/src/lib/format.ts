const MINUTE = 60;
const HOUR = 60 * MINUTE;
const DAY = 24 * HOUR;

const plural = (count: number, unit: string) => `${count} ${unit}${count === 1 ? '' : 's'}`;

export function timeAgo(iso: string, now = Date.now()): string {
  const seconds = Math.max(0, Math.round((now - new Date(iso).getTime()) / 1000));
  if (seconds < MINUTE) return 'just now';
  if (seconds < HOUR) return `${plural(Math.floor(seconds / MINUTE), 'minute')} ago`;
  if (seconds < DAY) return `${plural(Math.floor(seconds / HOUR), 'hour')} ago`;
  return `${plural(Math.floor(seconds / DAY), 'day')} ago`;
}

export const percent = (value: number | null) => (value === null ? 'No data yet' : `${value}%`);
