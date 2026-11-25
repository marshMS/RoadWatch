import { Pressable, Text, View } from "react-native";
import { SvgXml } from "react-native-svg";

import { CATEGORIES } from "@/components/map/categories";
import { colors } from "@/theme/colors";

type Props = {
    selected: string;
    error?: string;
    onSelect: (category: string) => void;
};

/** The same categories, colours and icons as the map pins */
export default function CategoryPicker({ selected, error, onSelect }: Props) {
    return (
        <View className="gap-2">
            <Text className="text-small font-bold text-ink">What&apos;s the problem?</Text>

            <View className="flex-row flex-wrap justify-between gap-y-3">
                {CATEGORIES.map((category) => {
                    const isSelected = category.slug === selected;
                    return (
                        <Pressable
                            key={category.slug}
                            accessibilityRole="radio"
                            accessibilityState={{ checked: isSelected }}
                            onPress={() => onSelect(category.slug)}
                            className={`w-[48%] items-center gap-2 rounded-btn border-[1.5px] p-3 ${
                                isSelected ? "border-action bg-action-tint" : "border-field bg-card"
                            }`}
                        >
                            <View
                                className="h-10 w-10 items-center justify-center rounded-field"
                                style={{ backgroundColor: category.color }}
                            >
                                <SvgXml xml={category.icon} width={22} height={22} color={colors.white} />
                            </View>
                            <Text className="text-center text-small font-bold text-ink">
                                {category.label}
                            </Text>
                        </Pressable>
                    );
                })}
            </View>

            {error ? <Text className="text-caption text-danger-ink">{error}</Text> : null}
        </View>
    );
}
