import { Text, View } from "react-native";
import { Mail, Phone } from "lucide-react-native";

import { colors } from "@/theme/colors";

type Props = {
  name: string;  // e.g. "Rahim Uddin"
  email: string; // e.g. "rahim@example.com"
  phone: string; // e.g. "01712345678"
};

/** The logged-in user's card: a round avatar with their initials, their name, email and phone */
export default function ProfileCard({ name, email, phone }: Props) {
  // "Rahim Uddin" -> "RU"
  const initials = name
    .split(" ")
    .filter((word) => word.length > 0)
    .slice(0, 2)
    .map((word) => word[0].toUpperCase())
    .join("");

  return (
    <View className="gap-4 rounded-btn bg-card p-4">
      {/* Avatar and name */}
      <View className="flex-row items-center gap-3">
        <View className="h-14 w-14 items-center justify-center rounded-full bg-navy">
          <Text className="text-title-m font-bold text-white">{initials}</Text>
        </View>
        <Text className="flex-1 text-title-m font-bold text-ink">{name}</Text>
      </View>

      {/* Contact details */}
      <View className="gap-2">
        <View className="flex-row items-center gap-2">
          <Mail size={18} color={colors.muted} />
          <Text className="text-body text-muted">{email}</Text>
        </View>
        {/* Only show the phone line if the user has a phone number */}
        {phone ? (
          <View className="flex-row items-center gap-2">
            <Phone size={18} color={colors.muted} />
            <Text className="text-body text-muted">{phone}</Text>
          </View>
        ) : null}
      </View>
    </View>
  );
}
