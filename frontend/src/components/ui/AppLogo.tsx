import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { View } from 'react-native';

import { colors } from '@/theme/colors';

/** 48 px app mark used on the auth screens. Placeholder until the real logo asset exists. */
export default function AppLogo() {
  return (
    <View
      accessible
      accessibilityRole="image"
      accessibilityLabel="RoadWatch Dhaka logo"
      className="h-12 w-12 items-center justify-center rounded-btn bg-navy">
      <MaterialCommunityIcons name="road-variant" size={28} color={colors.white} />
    </View>
  );
}
