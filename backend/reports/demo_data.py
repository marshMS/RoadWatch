"""Reference data for the seed_demo_data command."""

CATEGORIES = [
    ("waterlogging", "Waterlogging"),
    ("road_digging", "Road Digging"),
    ("pothole", "Pothole"),
    ("blocked_road", "Blocked Road"),
    ("broken_drainage", "Broken Drainage"),
    ("construction_debris", "Construction Debris"),
    ("damaged_surface", "Damaged Surface"),
    ("accident_obstruction", "Accident Obstruction"),
]

# Problems that need a crew to fix; the rest clear on their own
REPAIRABLE = {"road_digging", "pothole", "broken_drainage", "damaged_surface"}

# Problems that usually fade without anyone reporting them fixed
SELF_CLEARING = {"waterlogging", "blocked_road", "accident_obstruction", "construction_debris"}

# AI mix-ups that look plausible from a single photo
LOOKALIKES = {
    "waterlogging": "broken_drainage",
    "broken_drainage": "waterlogging",
    "pothole": "damaged_surface",
    "damaged_surface": "pothole",
    "road_digging": "construction_debris",
    "construction_debris": "road_digging",
    "blocked_road": "accident_obstruction",
    "accident_obstruction": "blocked_road",
}

# (place, latitude, longitude)
PLACES = [
    ("Mirpur 10 Roundabout", 23.8069, 90.3687),
    ("Kazipara, Rokeya Sarani", 23.7972, 90.3735),
    ("Shyamoli Square", 23.7746, 90.3654),
    ("Agargaon Taltola", 23.7781, 90.3800),
    ("Farmgate", 23.7577, 90.3897),
    ("Karwan Bazar", 23.7511, 90.3934),
    ("Tejgaon Industrial Area", 23.7639, 90.3925),
    ("Mohammadpur Town Hall", 23.7598, 90.3626),
    ("Dhanmondi Road 27", 23.7536, 90.3740),
    ("Science Lab Crossing", 23.7389, 90.3836),
    ("New Market", 23.7337, 90.3847),
    ("Moghbazar Crossing", 23.7490, 90.4060),
    ("Malibagh Rail Gate", 23.7509, 90.4143),
    ("Shantinagar", 23.7397, 90.4142),
    ("Motijheel Shapla Chattar", 23.7330, 90.4172),
    ("Jatrabari Crossing", 23.7104, 90.4347),
    ("Rampura Bridge", 23.7614, 90.4205),
    ("Badda Link Road", 23.7802, 90.4264),
    ("Notun Bazar", 23.7974, 90.4235),
    ("Bashundhara Gate", 23.8136, 90.4246),
    ("Kuril Flyover", 23.8184, 90.4202),
    ("Gulshan 1 Circle", 23.7806, 90.4167),
    ("Banani Road 11", 23.7937, 90.4066),
    ("Mohakhali Bus Terminal", 23.7781, 90.4006),
    ("Uttara Sector 7", 23.8697, 90.3933),
]

# Places north of this latitude fall under Dhaka North City Corporation
DNCC_SOUTH_EDGE = 23.765

CITIZENS = [
    ("fazly.rahman", "Fazly", "Rahman"),
    ("sadia.islam", "Sadia", "Islam"),
    ("rafi.ahmed", "Rafi", "Ahmed"),
    ("tanvir.hasan", "Tanvir", "Hasan"),
    ("mahin.chowdhury", "Mahin", "Chowdhury"),
    ("farhana.akter", "Farhana", "Akter"),
    ("imran.kabir", "Imran", "Kabir"),
    ("tasnim.sultana", "Tasnim", "Sultana"),
    ("rakib.hossain", "Rakib", "Hossain"),
    ("sumaiya.rahman", "Sumaiya", "Rahman"),
    ("shakil.ahmed", "Shakil", "Ahmed"),
    ("nabila.haque", "Nabila", "Haque"),
    ("ayon.das", "Ayon", "Das"),
    ("jannat.ara", "Jannat", "Ara"),
]

MODERATORS = [
    ("nusrat.jahan", "Nusrat", "Jahan"),
    ("arif.hossain", "Arif", "Hossain"),
]

DESCRIPTIONS = {
    "waterlogging": [
        "Knee-deep water in front of the bus stand, rickshaws turning back.",
        "Water up to the tyre rims after last night's rain.",
        "Whole lane flooded near the mosque, can't walk through.",
        "Cars stalling in the water, traffic backed up to the next signal.",
        "",
    ],
    "road_digging": [
        "WASA has dug up half the road, only one lane open.",
        "Trench left open with no barrier or warning sign.",
        "Road cut for a gas line, mud everywhere.",
        "Digging work stopped midway, pit full of rainwater.",
        "",
    ],
    "pothole": [
        "Big pothole right at the turn, bikes are swerving.",
        "Deep pothole full of water, very hard to see at night.",
        "Two potholes side by side in the left lane.",
        "Rickshaw overturned here this morning because of the hole.",
        "",
    ],
    "blocked_road": [
        "Broken-down truck blocking the left lane.",
        "Road closed for a procession, traffic diverted.",
        "Bamboo barricade across the road, no one knows why.",
        "",
    ],
    "broken_drainage": [
        "Drain cover missing on the footpath, open hole.",
        "Drain overflowing onto the road, smells terrible.",
        "Manhole lid broken, someone put a branch in it as a warning.",
        "",
    ],
    "construction_debris": [
        "Sand and bricks dumped on half the road.",
        "Building materials piled on the footpath, people walking on the road.",
        "Rod and cement bags left outside the site since yesterday.",
        "",
    ],
    "damaged_surface": [
        "Road surface broken up after the rain, very bumpy.",
        "Carpeting peeled off, loose gravel everywhere.",
        "Uneven patchwork, buses slowing right down.",
        "",
    ],
    "accident_obstruction": [
        "Bus and CNG collided, police on site.",
        "Overturned pickup blocking the intersection.",
        "Motorbike accident, crowd gathered in the middle of the road.",
        "",
    ],
}

CONFIRM_NOTES = [
    "Photo checked, clearly matches the location.",
    "Several reports nearby with consistent photos.",
    "Verified against an earlier report from the same spot.",
    "Clear photo, category and severity look right.",
]

RESOLVE_NOTES = {
    "waterlogging": "Water drained after pumping; residents confirm the road is clear.",
    "road_digging": "Trench filled and road resurfaced.",
    "pothole": "Pothole patched; road is smooth again.",
    "blocked_road": "Vehicle removed, both lanes open.",
    "broken_drainage": "Drain cover replaced.",
    "construction_debris": "Site cleared the debris after a notice.",
    "damaged_surface": "Stretch re-carpeted.",
    "accident_obstruction": "Vehicles towed, traffic moving normally.",
}

EXPIRE_NOTE = "No new reports for 6 hours, marked expired automatically."

REJECTION_NOTES = [
    "The photo shows a parked truck that moved within 10 minutes. Temporary parking isn't a road blockage.",
    "The photo is too dark to see the road. Please retake it in daylight or with the flash on.",
    "This photo was already submitted with an earlier report.",
    "The photo doesn't show a road problem.",
    "The location is more than 2 km from where the photo was taken.",
    "Duplicate of a report you sent a few minutes earlier.",
]

# (stage, note) steps per repairable category; {agency} is DNCC, DSCC or WASA
REPAIR_STEPS = {
    "road_digging": [
        ("planned", "{agency} asked to refill the trench."),
        ("in_progress", "{agency} crew refilling and compacting."),
        ("done", "Road resurfaced by {agency}."),
    ],
    "pothole": [
        ("planned", "Added to {agency} patching list."),
        ("in_progress", "{agency} crew on site with bitumen."),
        ("done", "Pothole patched by {agency}."),
    ],
    "broken_drainage": [
        ("planned", "{agency} notified about the missing cover."),
        ("in_progress", "{agency} team measuring for a new cover."),
        ("done", "New drain cover fitted by {agency}."),
    ],
    "damaged_surface": [
        ("planned", "{agency} scheduled re-carpeting."),
        ("in_progress", "{agency} re-carpeting the stretch."),
        ("done", "Re-carpeting finished by {agency}."),
    ],
}

# Relative weights when picking a category; Dhaka floods a lot
CATEGORY_WEIGHTS = {
    "waterlogging": 6,
    "road_digging": 4,
    "pothole": 4,
    "blocked_road": 2,
    "broken_drainage": 3,
    "construction_debris": 2,
    "damaged_surface": 3,
    "accident_obstruction": 1,
}

# (low, medium, high) weights per category
SEVERITY_WEIGHTS = {
    "waterlogging": (1, 3, 4),
    "road_digging": (1, 3, 2),
    "pothole": (2, 4, 1),
    "blocked_road": (1, 2, 3),
    "broken_drainage": (2, 3, 1),
    "construction_debris": (3, 3, 1),
    "damaged_surface": (3, 3, 1),
    "accident_obstruction": (0, 2, 4),
}
