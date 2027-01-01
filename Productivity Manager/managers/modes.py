


mode_productivity = {

    "School": True,
    "Study": True,
    "Development_and_Programming": True,
    "Research_and_Learning": True,
    "Productivity_Tools": True,
    "Music": True,

    "Gaming": False,
    "Social_Media_and_Communication": False,
    "Entertainment": False,
    "Other": False
}


mode_activity = {
    "School": [
        "Interactive_School_Portal",
        "School_Email",
        "Nurture"
    ],

    "Study": [
        "Subject_Website",
        "Video_Tutorial",
        "School_Notes",
        "Student_Learning_Space",
        "Chatgpt_Assistance"
    ],


    "Development and Programming": [
        "VS_Code",
        "Jupyter_Notebook",
        "Python_IDE",
        "GitHub",
        "Stack_Overflow",
        "Chatgpt_for_code",
        "Terminal"
    ],

    "Research and Learning": [
        "Google_Scholar",
        "Educational_Article",
        "Online_Textbook",
        "Wikipedia",
        "Research_Paper",
        "News"
    ],

    "Productivity Tools": [
        "Google_Docs",
        "Google_Sheets",
        "Google_Slides",
        "Google_Drive",
        "OneNote",
        "PDF_Reader",
        "Calculator",
        "File_Explorer",
        "Settings",
        "Calender"
    ],

    "Music": [
        "Songsterr",
        "Spotify",
    ],


    "Gaming": [
        "Azur_Lane",
        "Game_Launcher"
    ],

    "Social Media and Communication": [
        "Reddit",
        "WhatsApp",
        "Discord",
        "Instagram",
        "TikTok",
        "Facebook"
    ],

    "Entertainment": [
        "Entertainment_Video",
        "Streaming_Service",
        "Anime",
        "Movies",
        "Explicit_Material"
    ],

    "Other": [
        "Unrecognised_Activity",
        "New_Tab",
        "Desktop"
    ]
}

activity_mode = {
    activity: mode
    for mode, activities in mode_activity.items()
    for activity in activities
}

# print(activity_mode.keys())
