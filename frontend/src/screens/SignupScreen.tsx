import { useRouter } from 'expo-router';
import { isAxiosError } from 'axios';
import { useState } from 'react';

import SignupForm, { type SignupErrors, type SignupValues } from '@/components/signup/SignupForm';
import AuthLayout from '@/components/ui/AuthLayout';
import AuthSwitchLink from '@/components/ui/AuthSwitchLink';
import Banner from '@/components/ui/Banner';
import { useAuth } from '@/context/AuthContext';
import { compactErrors, validateBdPhone, validateEmail, validatePassword } from '@/utils/validation';

const EMPTY_VALUES: SignupValues = { full_name: '', email: '', phone: '', password: '', re_password: '' };

function validate(values: SignupValues): SignupErrors {
  return compactErrors<keyof SignupValues>({
    full_name: values.full_name.trim() ? undefined : 'Full name is required.',
    email: validateEmail(values.email),
    phone: validateBdPhone(values.phone),
    password: validatePassword(values.password),
    re_password: !values.re_password
      ? 'Please confirm your password.'
      : values.re_password !== values.password
        ? "Passwords don't match."
        : undefined,
  });
}

export default function SignupScreen() {
  const router = useRouter();
  const { register, login } = useAuth();

  const [values, setValues] = useState<SignupValues>(EMPTY_VALUES);
  const [errors, setErrors] = useState<SignupErrors>({});
  const [formError, setFormError] = useState<string>();
  const [loading, setLoading] = useState(false);

  const goToLogin = () => {
    if (router.canGoBack()) router.back();
    else router.replace('/login');
  };

  const handleChange = (field: keyof SignupValues, value: string) => {
    setValues((prev) => ({ ...prev, [field]: value }));
    setErrors((prev) => ({ ...prev, [field]: undefined }));
  };

  const handleSubmit = async () => {
    const nextErrors = validate(values);
    setErrors(nextErrors);
    setFormError(undefined);
    if (Object.keys(nextErrors).length > 0) return;

    setLoading(true);
    try {
      await register({ ...values, full_name: values.full_name.trim(), phone: values.phone.trim() });
    } catch (error) {
      // Django answers like {"email": ["user with this email already exists."]}: show the first message
      const data: unknown = isAxiosError(error) ? error.response?.data : undefined;
      const first = data && typeof data === 'object' ? Object.values(data).flat()[0] : undefined;
      setFormError(typeof first === 'string' ? first : "Couldn't reach the server. Please try again.");
      setLoading(false);
      return;
    }

    // Accounts are active straight away, so log in and let the navigator open Home
    try {
      await login(values.email, values.password);
    } catch {
      // The account exists; if the automatic login fails, let the user log in by hand
      setLoading(false);
      router.replace('/login');
    }
  };

  return (
    <AuthLayout
      title="Create account"
      subtitle="Join RoadWatch to report road issues near you."
      footer={<AuthSwitchLink prompt="Already have an account?" actionLabel="Log in" onPress={goToLogin} />}>
      <SignupForm
        values={values}
        errors={errors}
        loading={loading}
        banner={formError ? <Banner variant="error" message={formError} /> : null}
        onChange={handleChange}
        onSubmit={handleSubmit}
      />
    </AuthLayout>
  );
}
