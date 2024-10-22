from ArabicOcr import arabicocr
import requests, os
from bs4 import BeautifulSoup

# Split
do_f1 = True
# OCR
do_f2 = True
# Translate
do_f3 = True

import json

with open('app/Dict.json', 'r', encoding='utf-8') as DictJsonFile:
    Dict = json.load(DictJsonFile)

# print(type(Dict))
# Get the absolute path to the directory where the script is located
script_dir = os.path.dirname(os.path.abspath(__file__))

def f1():
    # Split input image into 3 parts (top, middle, bottom).
    # import os
    from PIL import Image, ImageOps, ImageEnhance

    # # Directory containing the input images
    # input_image_path = "../uploads/input.jpg"
    # output_image_path = "scanned_input.jpg"

    ############
    # Directory containing the input images
    input_image_path = os.path.join(script_dir, 'uploads', 'input.jpg')
    output_image_path = os.path.join(script_dir, 'scanned_input.jpg')

    # Load the image
    try:
        image = Image.open(input_image_path)
        
        # Correct the orientation if needed
        image = ImageOps.exif_transpose(image)
        
        # Convert the image to grayscale (black & white)
        image = image.convert("L")
        
        # Enhance the contrast
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(1.75)  # Increase the contrast.

        
        # Continue processing the image...
    except FileNotFoundError:
        print(f"File not found: {input_image_path}")
        # Handle the error or exit the script
    ############
    # image = Image.open(input_image_path)

    # Get image dimensions
    width, height = image.size

    # Calculate the height of each part
    part_height = height // 3

    # Split the image into three parts
    top_part    = image.crop((0, 0, width, part_height))
    middle_part = image.crop((0, part_height, width, part_height * 2))
    bottom_part = image.crop((0, part_height * 2, width, height))

    # Generate output file paths
    top_part_path    = "input_1.jpg"
    middle_part_path = "input_2.jpg"
    bottom_part_path = "input_3.jpg"

    # Save the parts
    top_part.save(top_part_path)
    middle_part.save(middle_part_path)
    bottom_part.save(bottom_part_path)

    # print("input image splitted into three parts successfully!")
    print("Input image converted to B&W, enhanced, and split into three parts successfully!")


    # done splitting.


def f2():
    # Now scan the input image (scan the splitted for more accuracy)

    # Function to perform OCR on images and collect words
    def ocr_images(input_paths):
        words = []
        for path in input_paths:
            out_image = 'out_' + path.split('/')[-1]  # Output image path based on input image name
            results = arabicocr.arabic_ocr(path, out_image)
            for result in results:
                words.append(result[1])
        return ' '.join(words)  # Joining all words into a single string

    # List of input image paths
    input_paths = ['input_1.jpg', 'input_2.jpg', 'input_3.jpg']

    # Perform OCR and collect words as a single string
    ocr_text = ocr_images(input_paths)

    # Save the OCR text to a .txt file
    output_file = 'ocr_results.txt'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(ocr_text)

    # print(f'OCR results saved to {output_file}')


# put page number from main2.py
# found_page = 1


def clean_text(raw_text):
    # Use BeautifulSoup to remove HTML tags
    soup = BeautifulSoup(raw_text, 'html.parser')

    # Remove <sup> tags with foot notes
    for sup_tag in soup.find_all('sup', {'foot_note': True}):
        sup_tag.decompose()

    cleaned_text = soup.get_text(separator=' ', strip=True)
    return cleaned_text


#!#


# 3- Fetch translation by page number
def f3(found_page):
    # Replace 'YOUR_API_URL' with the actual API URL
    api_url = "https://api.quran.com/api/v4/verses/by_page/"

    try:
        # page_number = int(input("Enter the page number: "))

        # Here assign the page number
        page_number = found_page

        # Include language and translations in the API URL
        api_url += f"{page_number}?language=en&translations=20"

        fetch_and_display_translation(api_url, page_number)

    except requests.exceptions.HTTPError as e:
        print(f"HTTP Error: {e}")
    except ValueError:
        print("Invalid page number. Please enter a valid integer.")
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")

def fetch_and_display_translation(api_url, page_number):
    try:
        response = requests.get(api_url)
        response.raise_for_status()

        data = response.json()
        translation_text = ''

        # Loop through all verses
        for verse in data["verses"]:
            # Extract translation text for each word
            translations = [translations["text"] for translations in verse["translations"]]
            verse_text = clean_text(' '.join(translations))

            # print(f"{verse_text} ({verse['verse_number']})")

            translation_text += f"{verse_text} ({verse['verse_number']})\n"

        with open("translation.txt", "w", encoding='utf-8') as f:
            f.write(translation_text)

    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")




# SVM - support vector machine

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import SVC


def find_page_by_text(input_text, page_text_dict):
    # Prepare data
    pages = list(page_text_dict.keys())
    texts = list(page_text_dict.values())

    # Feature extraction
    tfidf_vectorizer = TfidfVectorizer()
    X = tfidf_vectorizer.fit_transform(texts)

    # Model training
    svm_classifier = SVC(kernel='linear')
    svm_classifier.fit(X, pages)

    # Predict
    predicted_page = svm_classifier.predict(tfidf_vectorizer.transform([input_text]))

    return predicted_page[0] if predicted_page else None





def ML_main():
    if do_f1:
        # print('\nf1()\n')
        f1()

    if do_f2:
        # print('\nf2()\n')
        f2()

    # here run main2 (ML)
    # found_page = find_page_by_text(scanned_words, Dict)
    # if found_page:
    #     if do_f3:
    #         print(found_page)
    #         f3(found_page)
    #     # print("SVM Page is:", found_page)
    # else:
    #     # print("No page found containing a best match to text")
    #     return "Error while detecting page, try again.."

    #remove input.jpg when done

    # if do_f3:
    #     print('\nf3()\n')
    #     f3()

def tr():
    with open('ocr_results.txt', 'r', encoding='utf-8') as file:
        scanned_words = file.read()

    global found_page
    found_page = find_page_by_text(scanned_words, Dict)
    if found_page:
        if do_f3:
            print('\n\nPredicted Page: ', found_page, end='\n\n\n')
            f3(found_page)
        # print("SVM Page is:", found_page)
    else:
        # print("No page found containing a best match to text")
        return "Error while detecting page, try again.."

def retFP():
    return found_page

# # main driver
# if __name__ == "__main__":
#     main()
