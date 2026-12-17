import { useCallback, useState } from "react";
import { ActivityIndicator, FlatList, Pressable, RefreshControl, Text, View } from "react-native";
import { useFocusEffect, useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { Camera } from "lucide-react-native";

import { getFeed } from "@/api/incidents";
import PostCard from "@/components/feed/post_card";
import { useAuth } from "@/context/AuthContext";
import { FeedPost } from "@/types/incident";
import { colors } from "@/theme/colors";
import { getErrorMessage } from "@/utils/errors";

/** The first page of the app: the newest reports as a feed, newest first */
export default function FeedScreen() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const { isAuthenticated } = useAuth();

  const [posts, setPosts] = useState<FeedPost[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    try {
      setPosts(await getFeed());
      setError(null);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  // Load every time the feed is shown, so a new or resolved report shows straight away
  useFocusEffect(
    useCallback(() => {
      load();
    }, [])
  );

  // Pull down to refresh
  async function refresh() {
    setRefreshing(true);
    await load();
    setRefreshing(false);
  }

  // Reporting and resolving need an account, so logged-out users log in first
  function needLogin(path: "/camera" | `/resolve/${number}`) {
    router.push(isAuthenticated ? path : "/login");
  }

  function showOnMap(post: FeedPost) {
    router.push({
      pathname: "/map",
      params: { focus: String(post.id), lat: String(post.latitude), lng: String(post.longitude) },
    });
  }

  return (
    <View className="flex-1 bg-disabled-bg">
      {/* Top bar */}
      <View className="bg-white px-4 pb-2" style={{ paddingTop: insets.top + 8 }}>
        <Text className="text-3xl font-extrabold text-action">RoadWatch</Text>
      </View>

      {loading ? (
        <View className="flex-1 items-center justify-center">
          <ActivityIndicator size="large" color={colors.action} />
        </View>
      ) : (
        <FlatList
          data={posts}
          keyExtractor={(post) => String(post.id)}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={refresh} colors={[colors.action]} />}
          // The "Report a road problem" box at the top, like "What's on your mind?"
          ListHeaderComponent={
            <View className="mb-2 flex-row items-center bg-white px-4 py-3">
              <Pressable
                onPress={() => needLogin("/camera")}
                className="h-11 flex-1 justify-center rounded-full border border-field bg-surface px-4 active:bg-action-tint"
              >
                <Text className="text-body text-muted">Report a road problem…</Text>
              </Pressable>
              <Pressable
                accessibilityRole="button"
                accessibilityLabel="Take a photo"
                onPress={() => needLogin("/camera")}
                className="ml-2 h-11 w-11 items-center justify-center"
              >
                <Camera size={24} color={colors.success} />
              </Pressable>
            </View>
          }
          ListEmptyComponent={
            <Text className="p-6 text-center text-body text-muted">
              {error ?? "No open reports right now."}
            </Text>
          }
          renderItem={({ item }) => (
            <PostCard
              post={item}
              onOpen={() => router.push(`/incident/${item.id}`)}
              onShowMap={() => showOnMap(item)}
              onResolve={() => needLogin(`/resolve/${item.id}`)}
            />
          )}
        />
      )}
    </View>
  );
}