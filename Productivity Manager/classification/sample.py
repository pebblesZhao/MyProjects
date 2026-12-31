


'''
This is a sample and a placeholder
It will serve the purpose of mimicking the actual classifier which will be implemented later
'''

sample = {
    "1": "School",
    "2": "Social Media and Communication",
    "3": "Entertainment",
    "4": "Other"
}

def get_curr_class(image):
    menu = '''
--------------------------------Please enter an example Mode: 
                                    (1) School
                                    (2) Social Media and Communication
                                    (3) Entertainment  
                                    (4) Other                                  
'''

    print(menu)
    try: 
        curr_mode = sample[input()]
    except KeyError:
        curr_mode = "School"
    curr_activity = 'TEST'
    return (curr_mode,curr_activity)


