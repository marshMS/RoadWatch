import {Pressable, View} from "react-native";

type CaptureButtonProps = {
    onPress: () => void;
};

export default function CaptureButton({onPress}: CaptureButtonProps){
    return (
        <Pressable className="items-center justify-center p-3" onPress={onPress}>
            <View className="h-16 w-16 rounded-full border-4 border-white bg-white">

            </View>
        </Pressable>
    )

}
