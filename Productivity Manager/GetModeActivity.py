


from classification.predict import predict
# from util.screenshot import get_screenshot
# from util.window_info import getForegroundWindow




# image = get_screenshot()
# (windows_title, process_name) = getForegroundWindow()

def get_curr_mode_activity(image, windows_title, process_name):
    result = predict(
        image=image,
        windows_title=windows_title,
        process_name=process_name
    )

    return result

