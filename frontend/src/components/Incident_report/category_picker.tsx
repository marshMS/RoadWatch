
import { View, Text, Pressable } from "react-native";

const categories = [
    "Pothole",
    "Road Damage",
    "Waterlogging",
    "Broken Streetlight",
    "Other",
];

type CategoryPickerProps = {
    selectedCategory: string;
    onSelectCategory: (category: string) => void;
};

export default function CategoryPicker({
    selectedCategory,
    onSelectCategory,
}: CategoryPickerProps) {
    return (
        <View>
            <Text className="mb-3 text-lg font-semibold text-white">
                Incident Category
            </Text>

            <View className="flex-row flex-wrap gap-2">
                {categories.map((category) => (
                    <Pressable
                        key={category}
                        onPress={() => onSelectCategory(category)}
                        className={`rounded-full border px-4 py-3 ${
                            selectedCategory === category
                                ? "border-blue-500 bg-blue-600"
                                : "border-gray-700 bg-gray-800"
                        }`}
                    >
                        <Text className="font-medium text-white">
                            {category}
                        </Text>
                    </Pressable>
                ))}
            </View>
        </View>
    );
}
