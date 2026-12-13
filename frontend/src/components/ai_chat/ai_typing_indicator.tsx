import { useEffect, useRef } from "react";
import { Animated, Text, View } from "react-native";
import { Sparkles } from "lucide-react-native";

import { colors } from "@/theme/colors";

export default function AITypingIndicator() {
    const dots = useRef([
        new Animated.Value(0),
        new Animated.Value(0),
        new Animated.Value(0),
    ]).current;

    useEffect(() => {
        const animateDot = (dot: Animated.Value) =>
            Animated.timing(dot, {
                toValue: 1,
                duration: 300,
                useNativeDriver: true,
            });

        const resetDot = (dot: Animated.Value) =>
            Animated.timing(dot, {
                toValue: 0,
                duration: 300,
                useNativeDriver: true,
            });

        const animation = Animated.loop(
            Animated.sequence([
                Animated.stagger(150, dots.map(animateDot)),
                Animated.stagger(150, dots.map(resetDot)),
            ])
        );

        animation.start();

        return () => animation.stop();
    }, [dots]);

    return (
        <View className="mb-3 ml-4 self-start">
            <View className="flex-row items-center rounded-2xl rounded-tl-sm border border-line bg-card px-4 py-3">
                <Sparkles size={17} color={colors.action} />

                <Text className="ml-2 text-small text-muted">
                    Finding relevant road insights
                </Text>

                <View className="ml-3 flex-row items-center gap-1">
                    {dots.map((dot, index) => (
                        <Animated.View
                            key={index}
                            style={{
                                width: 6,
                                height: 6,
                                borderRadius: 3,
                                backgroundColor: colors.action,
                                opacity: dot.interpolate({
                                    inputRange: [0, 1],
                                    outputRange: [0.35, 1],
                                }),
                                transform: [
                                    {
                                        translateY: dot.interpolate({
                                            inputRange: [0, 1],
                                            outputRange: [0, -5],
                                        }),
                                    },
                                ],
                            }}
                        />
                    ))}
                </View>
            </View>
        </View>
    );
}