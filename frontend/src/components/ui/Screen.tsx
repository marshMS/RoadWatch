import type { ReactNode } from 'react';
import { KeyboardAvoidingView, ScrollView, View } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

type Props = {
  children: ReactNode;
  /** false for map screens and fixed layouts that manage their own scrolling */
  scroll?: boolean;
  /** true for forms, so the keyboard doesn't cover the inputs */
  keyboard?: boolean;
  /** Overrides the default content padding/gaps */
  contentClassName?: string;
  /** Fixed bar above the content (e.g. <AppBar />); it doesn't scroll */
  header?: ReactNode;
};

export default function Screen({
  children,
  scroll = true,
  keyboard = false,
  contentClassName = 'px-4 py-4 gap-3',
  header,
}: Props) {
  const content = scroll ? (
    <ScrollView contentContainerClassName={`grow ${contentClassName}`} keyboardShouldPersistTaps="handled">
      {children}
    </ScrollView>
  ) : (
    <View className={`flex-1 ${contentClassName}`}>{children}</View>
  );

  return (
    <View className="flex-1 bg-surface">
      {header}
      {keyboard ? (
        // 'padding' on both platforms: Android is always edge-to-edge (Expo SDK 54+),
        // so the window no longer resizes and 'height' leaves the inputs under the keyboard
        <KeyboardAvoidingView style={{ flex: 1 }} behavior="padding">
          {content}
        </KeyboardAvoidingView>
      ) : (
        content
      )}
    </View>
  );
}
