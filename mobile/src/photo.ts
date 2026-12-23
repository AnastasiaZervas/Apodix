// Shrink a photo on the phone before it is sent.
//
// Phone cameras give 12 MP and more; a receipt reads as well at 2,400 px on the long side, the same
// limit the server applies (backend/app/api/reader.py, clean_photo). Shrinking here sends a few hundred
// KB through WireGuard instead of several MB, and re-encoding leaves the camera's EXIF (location,
// device) behind. The server still shrinks and strips whatever arrives: this is the first line, not the
// only one.
import { ImageManipulator, SaveFormat } from "expo-image-manipulator";

export const MAX_SIDE = 2400;
export const JPEG_QUALITY = 0.85;

export type Picked = { uri: string; width: number; height: number };

/** The new size for a photo of width x height, or null when it is small enough already. */
export function targetSize(width: number, height: number, maxSide = MAX_SIDE): { width: number } | { height: number } | null {
  if (!(width > 0 && height > 0) || Math.max(width, height) <= maxSide) return null;
  return width >= height ? { width: maxSide } : { height: maxSide }; // the other side follows the aspect
}

/** The URI of the photo to upload: a smaller JPEG copy, or the original when it is small already. */
export async function preparePhoto(photo: Picked): Promise<string> {
  const size = targetSize(photo.width, photo.height);
  const context = ImageManipulator.manipulate(photo.uri);
  if (size) context.resize(size);
  const image = await context.renderAsync();
  const saved = await image.saveAsync({ compress: JPEG_QUALITY, format: SaveFormat.JPEG });
  return saved.uri;
}
