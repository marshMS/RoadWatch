import { Text, View } from 'react-native';

import Button from '@/components/ui/Button';

type Props = {
  prompt: string;
  actionLabel: string;
  onPress: () => void;
};

/** "Don't have an account? Create account" style link under the auth forms */
export default function AuthSwitchLink({ prompt, actionLabel, onPress }: Props) {
  return (
    <View className="flex-row flex-wrap items-center justify-center">
      <Text className="text-small text-muted">{prompt}</Text>
      <Button variant="ghost" title={actionLabel} onPress={onPress} />
    </View>
  );
}
