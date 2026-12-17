import { Image, Pressable, Text, View } from "react-native";
import { CircleCheck, Map, Road } from "lucide-react-native";

import CategoryBadge from "@/components/my_reports/category_badge";
import { FeedPost } from "@/types/incident";
import { colors } from "@/theme/colors";
import { timeAgo } from "@/utils/time";

type Props = {
  post: FeedPost;
  onOpen: () => void;     // tap the post: open the incident
  onShowMap: () => void;  // "Open in map"
  onResolve: () => void;  // "Resolve it"
};

/** One report in the home feed, like a post: who (anonymous), when, the text, the photo and two buttons */
export default function PostCard({ post, onOpen, onShowMap, onResolve }: Props) {
  return (
    <View className="mb-2 bg-white">
      <Pressable onPress={onOpen} className="active:opacity-90">
        {/* Top row: title and time on the left, category on the right */}
        <View className="flex-row items-center px-4 pt-3">
          <View
            className="h-12 w-12 items-center justify-center rounded-full bg-action"
            style={{ borderWidth: 1, borderColor: "#d7d7e5", elevation: 6 }}
          >
            <Road size={18} color={colors.white} strokeWidth={2.5} />
          </View>
          <View className="ml-3 flex-1">
            <Text className="text-body font-bold text-ink">{post.title}</Text>
            <Text className="text-caption text-muted">{timeAgo(post.created_at)}</Text>
          </View>
          <CategoryBadge category={post.category} categoryName={post.category_name} />
        </View>

        <Text className="px-4 py-3 text-body text-ink" numberOfLines={4}>
          {post.description}
        </Text>

        {post.photo ? (
          <Image
            source={{ uri: post.photo }}
            className="h-56 w-full bg-disabled-bg"
            accessibilityLabel="Photo of the problem"
          />
        ) : null}
      </Pressable>

      {/* The two buttons under the post */}
      <View className="flex-row border-t border-line">
        <PostButton label="Open in map" onPress={onShowMap} icon={<Map size={18} color={colors.muted} />} />
        <PostButton label="Resolve it" onPress={onResolve} icon={<CircleCheck size={18} color={colors.muted} />} />
      </View>
    </View>
  );
}

type PostButtonProps = {
  label: string;
  onPress: () => void;
  icon: React.ReactNode;
};

function PostButton({ label, onPress, icon }: PostButtonProps) {
  return (
    <Pressable
      accessibilityRole="button"
      onPress={onPress}
      className="h-11 flex-1 flex-row items-center justify-center gap-2 active:bg-surface"
    >
      {icon}
      <Text className="text-small font-bold text-muted">{label}</Text>
    </Pressable>
  );
}