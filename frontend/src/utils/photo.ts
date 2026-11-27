import * as ImageManipulator from 'expo-image-manipulator';

/** Makes a smaller copy of a photo so it uploads quickly. Returns the copy's uri. */
export async function shrinkPhoto(uri: string) {
  const photo = await ImageManipulator.manipulateAsync(uri, [{ resize: { width: 1280 } }], {
    compress: 0.7,
    format: ImageManipulator.SaveFormat.JPEG,
  });
  return photo.uri;
}
