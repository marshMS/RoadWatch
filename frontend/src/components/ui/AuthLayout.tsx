import type { ReactNode } from 'react';
import { Text, View } from 'react-native';

import AppLogo from '@/components/ui/AppLogo';
import Screen from '@/components/ui/Screen';

type Props = {
  title: string;
  subtitle?: string;
  children: ReactNode;
  /** Secondary links under the form, e.g. "Already have an account? Log in" */
  footer?: ReactNode;
};

/** Shared layout for Login, Sign up and Forgot password — CLAUDE.md §4.5 "Auth screens" */
export default function AuthLayout({ title, subtitle, children, footer }: Props) {
  return (
    <Screen keyboard contentClassName="justify-center px-4 py-8">
      {/* Phone-width column, centred on the screen; scrolls when the form is taller than the screen */}
      <View className="w-full max-w-md self-center gap-4">
        <View className="items-center gap-4">
          <AppLogo />
          <View className="items-center gap-1">
            <Text accessibilityRole="header" className="text-center text-title-l font-extrabold text-navy">
              {title}
            </Text>
            {subtitle ? <Text className="text-center text-body text-muted">{subtitle}</Text> : null}
          </View>
        </View>
        {children}
        {footer}
      </View>
    </Screen>
  );
}
