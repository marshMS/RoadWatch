import { useRouter } from 'expo-router';
import { useState } from 'react';
import { Modal, Pressable, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import AppLogo from '@/components/ui/AppLogo';
import Button from '@/components/ui/Button';
import { useAuth } from '@/context/AuthContext';

type Props = {
  visible: boolean;
  onClose: () => void;
};

/** Menu that opens over the map from the left: log in / sign up, or log out */
export default function SidePanel({ visible, onClose }: Props) {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const { user, logout } = useAuth();
  const [loggingOut, setLoggingOut] = useState(false);

  // Close the panel first so it isn't still open when the user comes back to the map
  const goTo = (path: '/login' | '/signup' | '/my-reports') => {
    onClose();
    router.push(path);
  };

  const handleLogout = async () => {
    setLoggingOut(true);
    try {
      await logout();
      onClose();
    } finally {
      setLoggingOut(false);
    }
  };

  return (
    // Android's back button closes the panel
    <Modal visible={visible} transparent animationType="fade" statusBarTranslucent onRequestClose={onClose}>
      <View className="flex-1 flex-row">
        <View
          className="w-72 gap-6 bg-card px-4 shadow-lg"
          style={{ paddingTop: insets.top + 16, paddingBottom: insets.bottom + 16 }}>
          <View className="flex-row items-center gap-3">
            <AppLogo />
            <Text accessibilityRole="header" className="text-title-m font-extrabold text-navy">
              RoadWatch Dhaka
            </Text>
          </View>

          {user ? (
            <View className="gap-4">
              <View className="gap-1">
                <Text className="text-body font-bold text-ink">{user.full_name}</Text>
                <Text className="text-small text-muted">{user.email}</Text>
              </View>
              <Button title="My reports" onPress={() => goTo('/my-reports')} />
              <Button title="Log out" variant="secondary" loading={loggingOut} onPress={handleLogout} />
            </View>
          ) : (
            <View className="gap-3">
              <Text className="text-body text-muted">Log in to report and track road issues.</Text>
              <Button title="Log in" onPress={() => goTo('/login')} />
              <Button title="Create account" variant="secondary" onPress={() => goTo('/signup')} />
            </View>
          )}
        </View>

        {/* Tapping the dimmed map beside the panel closes it */}
        <Pressable accessibilityRole="button" accessibilityLabel="Close menu" onPress={onClose} className="flex-1 bg-black/40" />
      </View>
    </Modal>
  );
}
