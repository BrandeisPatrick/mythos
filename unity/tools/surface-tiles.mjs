// Bake the first mip of game/surface.js's detail array. Row zero samples at v=0.
import path from 'node:path';
import sharp from 'sharp';

const side = 256, width = side * 4, plane = width * width;
const slope = delta => 128 + Math.max(-127, Math.min(127, delta / 8 * (127 * 4 * side / 512)));

export async function surfaceTiles() {
  const file = path.resolve(import.meta.dirname, '../../assets/surface/detail_256.webp');
  const { data, info } = await sharp(file).extractChannel(0).raw().toBuffer({ resolveWithObject: true });
  if (info.width !== width || info.height !== 3 * width || info.channels !== 1)
    throw new Error('Expected three grids of 4 × 4 surface tiles in ' + file);

  const tiles = Buffer.alloc(16 * (side / 2) ** 2 * 4);
  const height = new Float32Array(side * side);
  const rgba = new Uint8Array(side * side * 4);
  let out = 0;
  for (let layer = 0; layer < 16; layer++) {
    // The high four bits of the part code index the sheet in row order.
    const origin = (layer % 4) * side + (layer >> 2) * side * width;
    for (let y = 0; y < side; y++) for (let x = 0; x < side; x++) {
      const src = origin + y * width + x, i = y * side + x;
      height[i] = data[src] / 255;
      rgba[i * 4 + 2] = data[src + plane];
      rgba[i * 4 + 3] = data[src + 2 * plane];
    }

    // Wrap the Sobel kernel within each tile, including at the four corners.
    for (let y = 0; y < side; y++) {
      const up = ((y + side - 1) % side) * side, row = y * side, down = ((y + 1) % side) * side;
      for (let x = 0; x < side; x++) {
        const l = (x + side - 1) % side, r = (x + 1) % side, i = (row + x) * 4;
        rgba[i] = slope(height[up+r] + 2*height[row+r] + height[down+r]
                      - height[up+l] - 2*height[row+l] - height[down+l]);
        rgba[i+1] = slope(height[down+l] + 2*height[down+x] + height[down+r]
                        - height[up+l] - 2*height[up+x] - height[up+r]);
      }
    }

    // Average each 2 × 2 block in linear space after encoding both derivatives.
    for (let y = 0; y < side; y += 2) for (let x = 0; x < side; x += 2) {
      const top = (y * side + x) * 4, bottom = top + side * 4;
      for (let c = 0; c < 4; c++)
        tiles[out++] = Math.round((rgba[top+c] + rgba[top+4+c] + rgba[bottom+c] + rgba[bottom+4+c]) / 4);
    }
  }
  return tiles;
}
