import { Pressable, Text } from "react-native";

type SubmitButtonProps = {
    disabled: boolean;
    onPress: () => void;
};

export default function SubmitButton({
    disabled,
    onPress,
}: SubmitButtonProps) {
    return (
        <Pressable
            onPress={onPress}
            disabled={disabled}
            className={`items-center rounded-xl p-4 ${
                disabled ? "bg-gray-700" : "bg-blue-600"
            }`}
        >
            <Text className="font-bold text-white">
                Submit Incident Report
            </Text>
        </Pressable>
    );
}
