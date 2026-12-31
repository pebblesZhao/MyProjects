import mss
from PIL import Image



def get_screenshot():
    "returns <'PIL.Image.Image'>"
    sct = mss.MSS() # creates an instace of the mss class
    sc1 = sct.grab(sct.monitors[1]) # screncapture from primary monitor

    # sc1 are raw pixel files, not image files
    sc1 = Image.frombytes(
        "RGB", # color mode
        sc1.size, # image size
        sc1.rgb # actual rgb data
    )

    # sc1 = sc1.resize((640, 360)) # you can resize the image without saving it to disk

    return sc1 

if __name__ == "__main__":
    print(type(get_screenshot()))
