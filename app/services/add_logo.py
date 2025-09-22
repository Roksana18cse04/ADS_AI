from PIL import Image
import requests
from io import BytesIO

def load_image_from_url(url):
    headers = {
        "User-Agent": "Mozilla/5.0",  # Mimics a browser request
    }
    response = requests.get(url, headers= headers)
    content_type = response.headers.get("Content-Type", "")
    if response.status_code == 200 and "image" in content_type:
        return Image.open(BytesIO(response.content)).convert("RGBA")
    else:
        raise Exception(f"Failed to load image: {url}\nContent-Type: {content_type}")

def insert_logo(bg_url, logo_url):
    bg_image = load_image_from_url(bg_url)
    logo_image = load_image_from_url(logo_url)

    # Resize and paste
    logo_size = (200, 200)
    logo_image = logo_image.resize(logo_size)

    bg_width, bg_height = bg_image.size
    # logo_position = (bg_width - logo_size[0] - 20, bg_height - logo_size[1] - 20)
    logo_position = (bg_width - logo_size[0] - 40, 40)

    bg_image.paste(logo_image, logo_position, logo_image)
    return bg_image

if __name__=="__main__":
    # Load background and logo
    bg_url = "https://images.unsplash.com/photo-1503264116251-35a269479413"
    logo_url = "https://upload.wikimedia.org/wikipedia/commons/thumb/e/ea/Van_Gogh_-_Starry_Night_-_Google_Art_Project.jpg/1513px-Van_Gogh_-_Starry_Night_-_Google_Art_Project.jpg"
    res = insert_logo(bg_url, logo_url)
    res.save("final_poster.png")
    print("Image saved as final_poster.png")

