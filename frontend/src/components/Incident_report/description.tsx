
import { View, Text, TextInput } from "react-native";

type DescriptionInputProps = {
    description: string;
    onChangeDescription: (value: string) => void;
};

export default function DescriptionInput({
    description,
    onChangeDescription,
}: DescriptionInputProps) {
    return (
        <View>
            <Text className="mb-3 text-lg font-semibold text-white">
                Description
            </Text>

            <TextInput
                value={description}
                onChangeText={onChangeDescription}
                placeholder="Describe the road problem..."
                placeholderTextColor="#9CA3AF"
                multiline
                textAlignVertical="top"
                maxLength={500}
                className="min-h-32 rounded-xl border border-gray-700 bg-gray-800 p-4 text-white"
            />

            <Text className="mt-2 text-right text-sm text-gray-400">
                {description.length}/500
            </Text>
        </View>
    );
}
