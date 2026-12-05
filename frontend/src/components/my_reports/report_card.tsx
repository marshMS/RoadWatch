import { Image, Pressable, Text, View } from "react-native";
import { ChevronRight, CircleCheck, MapPin } from "lucide-react-native";

import CategoryBadge from "@/components/my_reports/category_badge";
import { MyReport } from "@/types/incident";
import { colors } from "@/theme/colors";

type Props = {
  report: MyReport;
  onPress: () => void;
};

/** One report in the My reports list: photo on the left, details on the right */
export default function ReportCard({ report, onPress }: Props) {
  return (
    <Pressable
      onPress={onPress}
      className="mb-3 flex-row items-center rounded-2xl bg-white p-3 shadow-sm active:opacity-80"
    >
      {report.photo ? (
        <Image source={{ uri: report.photo }} className="h-20 w-20 rounded-xl bg-disabled-bg" />
      ) : (
        <View className="h-20 w-20 rounded-xl bg-disabled-bg" />
      )}

      <View className="ml-3 flex-1 gap-1.5">
        <View className="flex-row items-center gap-2">
          <CategoryBadge category={report.category} categoryName={report.category_name} />
          {report.resolved ? (
            <View className="flex-row items-center rounded-full bg-success-tint px-2.5 py-1">
              <CircleCheck size={12} color={colors.successInk} />
              <Text className="ml-1 text-caption font-bold text-success-ink">Resolved</Text>
            </View>
          ) : null}
        </View>

        <Text className="text-body font-bold text-ink" numberOfLines={2}>
          {report.title}
        </Text>

        <View className="flex-row items-center">
          <MapPin size={13} color={colors.muted} />
          <Text className="ml-1 text-caption text-muted">
            {report.latitude.toFixed(4)}, {report.longitude.toFixed(4)}
          </Text>
        </View>
      </View>

      <ChevronRight size={20} color={colors.disabled} />
    </Pressable>
  );
}
