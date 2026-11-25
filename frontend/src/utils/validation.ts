const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const BD_PHONE_RE = /^01\d{9}$/;

export const MIN_PASSWORD_LENGTH = 8;

export function validateEmail(email: string): string | undefined {
  if (!email.trim()) return 'Email is required.';
  if (!EMAIL_RE.test(email.trim())) return 'Enter a valid email address.';
  return undefined;
}

export function validatePassword(password: string): string | undefined {
  if (!password) return 'Password is required.';
  if (password.length < MIN_PASSWORD_LENGTH) {
    return `Password must be at least ${MIN_PASSWORD_LENGTH} characters.`;
  }
  return undefined;
}

/** Optional Bangladeshi mobile number: 11 digits starting with 01 */
export function validateBdPhone(phone: string): string | undefined {
  if (!phone.trim()) return undefined;
  if (!BD_PHONE_RE.test(phone.trim())) return 'Enter an 11-digit number like 01XXXXXXXXX.';
  return undefined;
}

/** Drops keys whose value is undefined so `Object.keys(errors).length` means "has errors" */
export function compactErrors<K extends string>(
  errors: Partial<Record<K, string | undefined>>,
): Partial<Record<K, string>> {
  const result: Partial<Record<K, string>> = {};
  for (const key of Object.keys(errors) as K[]) {
    const value = errors[key];
    if (value) result[key] = value;
  }
  return result;
}
