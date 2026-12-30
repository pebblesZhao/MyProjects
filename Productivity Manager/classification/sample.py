


'''
This is a sample and a placeholder
It will serve the purpose of mimicking the actual classifier which will be implemented later
'''

def get_curr_class(image):
    menu = '''
--------------------------------Please enter a category
                                    Productive: 
                                        Interactive School Portal, 
                                        Subject Website, 
                                        Student Learning Space, 
                                        Video Tutorial,
                                        School Notes

                                    Unproductive: 
                                        Gaming, 
                                        Reddit, 
                                        Whatsapp, 
                                        Discord, 
                                        Explicit Material, 
                                        Entertainment Video
'''
    print(menu)
    curr_class = input()
    # print(f">{curr_class}")
    return curr_class


