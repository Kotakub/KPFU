import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import math
import random

# Bresenham circle points (radius 3, 16 points)
BRESENHAM_CIRCLE = [
    (0, 3),
    (1, 3),
    (2, 2),
    (3, 1),
    (3, 0),
    (3, -1),
    (2, -2),
    (1, -3),
    (0, -3),
    (-1, -3),
    (-2, -2),
    (-3, -1),
    (-3, 0),
    (-3, 1),
    (-2, 2),
    (-1, 3),
]


def generate_test_pattern(descriptor_size=256, patch_size=31):
    """Generate test pattern for BRIEF descriptor"""
    random.seed(42)
    test_pattern = []

    for i in range(descriptor_size):
        # Generate point pairs with normal distribution approximation
        x1 = int(random.gauss(0, patch_size / 5))
        y1 = int(random.gauss(0, patch_size / 5))
        x2 = int(random.gauss(0, patch_size / 5))
        y2 = int(random.gauss(0, patch_size / 5))

        # Clip to patch boundaries
        x1 = max(min(x1, patch_size // 2), -patch_size // 2)
        y1 = max(min(y1, patch_size // 2), -patch_size // 2)
        x2 = max(min(x2, patch_size // 2), -patch_size // 2)
        y2 = max(min(y2, patch_size // 2), -patch_size // 2)

        test_pattern.append(((x1, y1), (x2, y2)))

    return test_pattern


def compute_harris_response(image, keypoints, k=0.04, window_size=5):
    """Compute Harris response for keypoints"""
    # Sobel operators for gradients
    sobel_x = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]])
    sobel_y = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]])

    # Compute gradients
    Ix = convolve2d(image, sobel_x)
    Iy = convolve2d(image, sobel_y)

    # Create Gaussian kernel
    gaussian_kernel = create_gaussian_kernel(window_size, 1.5)

    harris_responses = []
    filtered_keypoints = []

    for x, y in keypoints:
        if (
            x < window_size // 2
            or x >= image.shape[1] - window_size // 2
            or y < window_size // 2
            or y >= image.shape[0] - window_size // 2
        ):
            continue

        # Compute structure tensor components
        Ix2 = 0
        Iy2 = 0
        IxIy = 0

        for i in range(-window_size // 2, window_size // 2 + 1):
            for j in range(-window_size // 2, window_size // 2 + 1):
                weight = gaussian_kernel[i + window_size // 2, j + window_size // 2]
                Ix2 += weight * Ix[y + j, x + i] ** 2
                Iy2 += weight * Iy[y + j, x + i] ** 2
                IxIy += weight * Ix[y + j, x + i] * Iy[y + j, x + i]

        # Compute Harris response
        det = Ix2 * Iy2 - IxIy**2
        trace = Ix2 + Iy2
        R = det - k * trace**2

        harris_responses.append((x, y, R))

    return harris_responses


def filter_keypoints_harris(
    harris_responses, method="top_n", n_points=500, threshold=0.1
):
    """Filter keypoints using Harris response"""
    if method == "top_n":
        # Sort by Harris response and take top N
        harris_responses.sort(key=lambda x: x[2], reverse=True)
        return [(x, y) for x, y, r in harris_responses[:n_points]]

    elif method == "threshold":
        # Filter by threshold
        max_response = max(r for _, _, r in harris_responses)
        return [(x, y) for x, y, r in harris_responses if r > threshold * max_response]

    elif method == "grid":
        # Grid-based filtering
        grid_size = 8
        cells = {}

        for x, y, r in harris_responses:
            cell_x, cell_y = x // (256 // grid_size), y // (256 // grid_size)
            cell_key = (cell_x, cell_y)

            if cell_key not in cells:
                cells[cell_key] = []
            cells[cell_key].append((x, y, r))

        filtered = []
        for cell_points in cells.values():
            cell_points.sort(key=lambda x: x[2], reverse=True)
            filtered.extend(
                [
                    (x, y)
                    for x, y, r in cell_points[: n_points // (grid_size * grid_size)]
                ]
            )

        return filtered


def compute_orientation(image, keypoints, patch_size=31):
    """Compute orientation using image moments"""
    oriented_keypoints = []

    for x, y in keypoints:
        if (
            x < patch_size // 2
            or x >= image.shape[1] - patch_size // 2
            or y < patch_size // 2
            or y >= image.shape[0] - patch_size // 2
        ):
            continue

        # Compute moments in circular region
        m01 = 0
        m10 = 0

        for i in range(-patch_size // 2, patch_size // 2 + 1):
            for j in range(-patch_size // 2, patch_size // 2 + 1):
                if i**2 + j**2 <= (patch_size // 2) ** 2:  # Circular region
                    intensity = image[y + j, x + i]
                    m10 += i * intensity
                    m01 += j * intensity

        # Compute orientation
        angle = math.atan2(m01, m10)  # atan2(m01, m10)
        oriented_keypoints.append((x, y, angle))

    return oriented_keypoints


def compute_brief_descriptor(image, oriented_keypoints, test_pattern, patch_size=31):
    """Compute BRIEF descriptor for oriented keypoints"""
    descriptors = []
    final_keypoints = []

    # Pre-smooth image with Gaussian
    smoothed_image = gaussian_blur(image, kernel_size=5, sigma=1.0)

    # Precompute rotated test patterns for 30 orientations
    angles = [2 * math.pi * i / 30 for i in range(30)]
    rotated_patterns = {}

    for angle in angles:
        rotated_pattern = []
        for (x1, y1), (x2, y2) in test_pattern:
            # Rotate points
            x1_rot = x1 * math.cos(angle) - y1 * math.sin(angle)
            y1_rot = x1 * math.sin(angle) + y1 * math.cos(angle)
            x2_rot = x2 * math.cos(angle) - y2 * math.sin(angle)
            y2_rot = x2 * math.sin(angle) + y2 * math.cos(angle)

            rotated_pattern.append(
                (
                    (int(round(x1_rot)), int(round(y1_rot))),
                    (int(round(x2_rot)), int(round(y2_rot))),
                )
            )
        rotated_patterns[angle] = rotated_pattern

    for x, y, angle in oriented_keypoints:
        if (
            x < patch_size // 2
            or x >= image.shape[1] - patch_size // 2
            or y < patch_size // 2
            or y >= image.shape[0] - patch_size // 2
        ):
            continue

        # Find closest precomputed angle
        closest_angle = min(angles, key=lambda a: abs(a - angle))
        pattern = rotated_patterns[closest_angle]

        # Build descriptor
        descriptor = 0
        for i, ((x1, y1), (x2, y2)) in enumerate(pattern):
            if i >= len(test_pattern):
                break

            intensity1 = smoothed_image[y + y1, x + x1]
            intensity2 = smoothed_image[y + y2, x + x2]

            if intensity1 < intensity2:
                descriptor |= 1 << i

        descriptors.append(descriptor)
        final_keypoints.append((x, y, angle))

    return final_keypoints, descriptors


def convolve2d(image, kernel):
    """2D convolution implementation"""
    kernel = np.flipud(np.fliplr(kernel))  # Rotate kernel 180 degrees
    pad_height = kernel.shape[0] // 2
    pad_width = kernel.shape[1] // 2

    padded = np.pad(
        image, ((pad_height, pad_height), (pad_width, pad_width)), mode="reflect"
    )
    output = np.zeros_like(image)

    for i in range(image.shape[0]):
        for j in range(image.shape[1]):
            output[i, j] = np.sum(
                kernel * padded[i : i + kernel.shape[0], j : j + kernel.shape[1]]
            )

    return output


def create_gaussian_kernel(size, sigma):
    """Create Gaussian kernel"""
    kernel = np.zeros((size, size))
    center = size // 2

    for i in range(size):
        for j in range(size):
            x, y = i - center, j - center
            kernel[i, j] = math.exp(-(x**2 + y**2) / (2 * sigma**2))

    return kernel / np.sum(kernel)


def gaussian_blur(image, kernel_size=5, sigma=1.0):
    """Apply Gaussian blur to image"""
    kernel = create_gaussian_kernel(kernel_size, sigma)
    return convolve2d(image, kernel)


def draw_keypoints(image, keypoints, color=(255, 0, 0), radius=3):
    """Draw keypoints on image"""
    if len(image.shape) == 2:
        result = np.stack([image, image, image], axis=-1)
    else:
        result = image.copy()

    for x, y, angle in keypoints:
        # Draw circle
        for i in range(-radius, radius + 1):
            for j in range(-radius, radius + 1):
                if i**2 + j**2 <= radius**2:
                    if 0 <= y + j < result.shape[0] and 0 <= x + i < result.shape[1]:
                        result[y + j, x + i] = color

        # Draw orientation line
        line_length = 10
        end_x = int(x + line_length * math.cos(angle))
        end_y = int(y + line_length * math.sin(angle))

        # Simple line drawing
        steps = max(abs(end_x - x), abs(end_y - y))
        if steps > 0:
            for t in range(steps + 1):
                px = int(x + (end_x - x) * t / steps)
                py = int(y + (end_y - y) * t / steps)
                if 0 <= py < result.shape[0] and 0 <= px < result.shape[1]:
                    result[py, px] = color

    return result


def orb_detector(image, n_keypoints=500, fast_threshold=30, harris_k=0.04):
    """Main ORB detector function"""
    # 1. FAST detection
    print("1. FAST detection...")
    fast_keypoints = fast_detector(image, fast_threshold)
    print(f"   Found {len(fast_keypoints)} FAST keypoints")

    # 2. Harris filtering
    print("2. Harris filtering...")
    harris_responses = compute_harris_response(image, fast_keypoints, harris_k)
    filtered_keypoints = filter_keypoints_harris(harris_responses, "top_n", n_keypoints)
    print(f"   Filtered to {len(filtered_keypoints)} keypoints")

    # 3. Orientation computation
    print("3. Orientation computation...")
    oriented_keypoints = compute_orientation(image, filtered_keypoints)
    print(f"   Computed orientation for {len(oriented_keypoints)} keypoints")

    # 4. BRIEF descriptor
    print("4. BRIEF descriptor computation...")
    test_pattern = generate_test_pattern()
    final_keypoints, descriptors = compute_brief_descriptor(
        image, oriented_keypoints, test_pattern
    )
    print(f"   Computed descriptors for {len(final_keypoints)} keypoints")

    return final_keypoints, descriptors


# Main execution
if __name__ == "__main__":
    # Load and convert image
    original_image = np.array(Image.open("4 GRADE/Files/Аудитория.jpg").convert("L"))

    print("=== ORB DETECTOR ===")
    keypoints, descriptors = orb_detector(original_image)

    # Save descriptors
    print(f"Descriptors saved to orb_descriptors.pkl")

    # Visualize results
    result_image = draw_keypoints(original_image, keypoints)

    plt.figure(figsize=(15, 5))

    plt.subplot(1, 3, 1)
    plt.imshow(original_image, cmap="gray")
    plt.title("Original Image")
    plt.axis("off")

    plt.subplot(1, 3, 2)
    plt.imshow(result_image)
    plt.title(f"ORB Keypoints ({len(keypoints)} points)")
    plt.axis("off")

    plt.subplot(1, 3, 3)
    # Show descriptor visualization (first 16x16 bits)
    if len(descriptors) > 0:
        desc_vis = np.zeros((16, 16))
        for i in range(min(256, len(bin(descriptors[0]) - 2))):
            if descriptors[0] & (1 << i):
                desc_vis[i // 16, i % 16] = 1
        plt.imshow(desc_vis, cmap="gray")
        plt.title("First Descriptor (16x16)")
    plt.axis("off")

    plt.tight_layout()
    plt.show()
