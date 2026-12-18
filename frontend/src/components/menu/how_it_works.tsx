import { Text, View } from "react-native";

import SectionTitle from "@/components/menu/section_title";

// The steps, in order. Each one gets a number in a circle.
const STEPS = [
  "Turn on your phone's GPS.",
  "Take a picture of the incident.",
  "Send the report.",
];

/** The "How RoadWatch works" section: three numbered steps in a card */
export default function HowItWorks() {
  return (
    <View className="gap-3">
      <SectionTitle title="How RoadWatch works" />

      <View className="gap-4 rounded-btn bg-card p-4">
        {STEPS.map((step, index) => (
          <View key={step} className="flex-row items-center gap-3">
            <View className="h-8 w-8 items-center justify-center rounded-full bg-action-tint">
              {/* index starts at 0, so we add 1 to show 1, 2, 3 */}
              <Text className="text-small font-bold text-action">{index + 1}</Text>
            </View>
            <Text className="flex-1 text-body text-ink">{step}</Text>
          </View>
        ))}
      </View>
    </View>
  );
}
