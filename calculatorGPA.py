import heapq
import asyncio
from huggingface_hub import InferenceClient

#  API CONFIGURATION
HF_TOKEN = "المفتاح معايا منك ليه"

# 1. KNOWLEDGE BASE from sis courses plan and gu website

UR_COURSES_LIST = [
    {"name": "Law and Human Rights", "credits": 2},
    {"name": "Climate Change", "credits": 2},
    {"name": "Research and Analysis Skills", "credits": 2},
    {"name": "Communication Skills", "credits": 2},
    {"name": "Critical Thinking", "credits": 2},
    {"name": "Arabic Language", "credits": 2},
    {"name": "Innovation and Entrepreneurship", "credits": 2}
]

# my courses plan based on my sis as an AIE student
ai_engineering_program = {
    "Semester 1": [
        {"code": "MEC011", "name": "Engineering Drawing (1)", "prereqs": [], "type": "Core"},
        {"code": "CSE014", "name": "Structured Programming", "prereqs": [], "type": "Core"},
        {"code": "PHY111", "name": "Physics I", "prereqs": [], "type": "Core"},
        {"code": "MAT114", "name": "Calculus I", "prereqs": [], "type": "Core"},
        {"code": "MAT123", "name": "Mechanics", "prereqs": [], "type": "Core"},
        {"code": "UC1", "name": "University Requirement (1)", "prereqs": [], "type": "UR"},
        {"code": "UE1", "name": "Elective University (1)", "prereqs": [], "type": "Elective"},
    ],
    "Semester 2": [
        {"code": "CSE015", "name": "Object Oriented Programming", "prereqs": ["CSE014"], "type": "Core"},
        {"code": "PHY211", "name": "Physics II", "prereqs": ["PHY111"], "type": "Core"},
        {"code": "MAT131", "name": "Statistics", "prereqs": [], "type": "Core"},
        {"code": "MAT112", "name": "Mathematics II", "prereqs": [], "type": "Core"},
        {"code": "CSE113", "name": "Electric Circuits", "prereqs": ["PHY111"], "type": "Core"},
        {"code": "UC2", "name": "University Requirement (2)", "prereqs": [], "type": "UR"},
    ],
    "Semester 3": [
        {"code": "AIE111", "name": "Artificial Intelligence", "prereqs": [], "type": "Core"},
        {"code": "CSE111", "name": "Data Structures", "prereqs": ["CSE015"], "type": "Core"},
        {"code": "CSE131", "name": "Logic Design", "prereqs": [], "type": "Core"},
        {"code": "ELE212", "name": "Electrical Measurements", "prereqs": ["CSE113"], "type": "Core"},
        {"code": "MAT313", "name": "Diff. Equations", "prereqs": [], "type": "Core"},
        {"code": "UC3", "name": "University Requirement (3)", "prereqs": [], "type": "UR"},
    ],
    "Semester 4": [
        {"code": "AIE121", "name": "Machine Learning", "prereqs": ["AIE111"], "type": "Core"},
        {"code": "CSE112", "name": "Design & Analysis of Algorithms", "prereqs": ["CSE111"], "type": "Core"},
        {"code": "CSE132", "name": "Computer Arch.", "prereqs": ["CSE131"], "type": "Core"},
        {"code": "CSE315", "name": "Discrete Mathematics", "prereqs": [], "type": "Core"},
        {"code": "ELE437", "name": "Digital Signal Processing", "prereqs": ["CSE113", "MAT313"], "type": "Core"},
        {"code": "UC4", "name": "University Requirement (4)", "prereqs": [], "type": "UR"},
    ],
    "Semester 5": [
        {"code": "AIE231", "name": "Neural Networks", "prereqs": ["AIE121"], "type": "Core"},
        {"code": "AIE241", "name": "Natural Language Processing", "prereqs": ["AIE121"], "type": "Core"},
        {"code": "CSE233", "name": "Operating Systems", "prereqs": [], "type": "Core"},
        {"code": "CSE261", "name": "Computer Networks", "prereqs": [], "type": "Core"},
        {"code": "CSE281", "name": "Image Processing", "prereqs": [], "type": "Core"},
        {"code": "UE2", "name": "Elective University (2)", "prereqs": [], "type": "Elective"},
    ],
    "Semester 6": [
        {"code": "AIE212", "name": "Knowledge-Based Systems", "prereqs": ["AIE111"], "type": "Core"},
        {"code": "AIE213", "name": "Optimization Techniques", "prereqs": ["MAT112"], "type": "Core"},
        {"code": "AIE291", "name": "Field Training 1", "prereqs": [], "type": "Core"},
        {"code": "CSE221", "name": "Database Systems", "prereqs": [], "type": "Core"},
        {"code": "CSE272", "name": "Embedded Systems", "prereqs": ["CSE132"], "type": "Core"},
        {"code": "CSE383", "name": "Computer Vision", "prereqs": ["CSE281"], "type": "Core"},
        {"code": "UC5", "name": "University Requirement (5)", "prereqs": [], "type": "UR"},
    ],
    "Semester 7": [
        {"code": "AIE314", "name": "AI-Based Programming", "prereqs": ["AIE212"], "type": "Core"},
        {"code": "AIE322", "name": "Advanced Machine Learning", "prereqs": ["AIE121"], "type": "Core"},
        {"code": "E1", "name": "Elective Course (1)", "prereqs": [], "type": "Elective"},
        {"code": "E2", "name": "Elective Course (2)", "prereqs": [], "type": "Elective"},
        {"code": "UC6", "name": "University Requirement (6)", "prereqs": [], "type": "UR"},
    ],
    "Semester 8": [
        {"code": "AIE323", "name": "Data Mining", "prereqs": ["AIE121"], "type": "Core"},
        {"code": "AIE332", "name": "Deep Learning", "prereqs": ["AIE231"], "type": "Core"},
        {"code": "AIE351", "name": "Robotics Design", "prereqs": ["AIE111"], "type": "Core"},
        {"code": "AIE392", "name": "Field Training 2", "prereqs": [], "type": "Core"},
        {"code": "E1", "name": "Elective Course (1)", "prereqs": [], "type": "Elective"},
        {"code": "E2", "name": "Elective Course (2)", "prereqs": [], "type": "Elective"},
    ],
    "Semester 9": [
        {"code": "AIE425", "name": "Intelligent Recommender Systems", "prereqs": ["AIE323"], "type": "Core"},
        {"code": "AIE493", "name": "Graduation Project 1", "prereqs": [], "type": "Core"},
        {"code": "E2", "name": "Elective Course (2)", "prereqs": [], "type": "Elective"},
        {"code": "UC7", "name": "University Requirement (7)", "prereqs": [], "type": "UR"},
    ],
    "Semester 10": [
        {"code": "AIE424", "name": "Intelligent Decision Support Systems", "prereqs": ["AIE323"], "type": "Core"},
        {"code": "AIE494", "name": "Graduation Project 2", "prereqs": [], "type": "Core"},
        {"code": "E2", "name": "Elective Course (2)", "prereqs": [], "type": "Elective"},
        {"code": "UE3", "name": "Elective University (3)", "prereqs": [], "type": "Elective"},
    ],
}

# data Initialization
courses_db = {}
course_dependency_map = {}
course_semester_map = {}

for sem_name, courses in ai_engineering_program.items():
    sem_idx = int(sem_name.split()[1])
    for c in courses:
        courses_db[c['code']] = {
            'name': c['name'],
            'prereqs': c['prereqs'],
            'credits': 3,
            'difficulty': 3,
            'type': c.get('type', 'Core')
        }
        course_dependency_map[c['code']] = []
        course_semester_map[c['code']] = sem_idx


hard_courses = ['MAT114', 'MAT112', 'PHY111', 'CSE111', 'AIE111', 'CSE112', 'AIE121']
easy_courses = ['MEC011']
for code in hard_courses:
    if code in courses_db: courses_db[code]['difficulty'] = 5
for code in easy_courses:
    if code in courses_db: courses_db[code]['difficulty'] = 1

for code, data in courses_db.items():
    for pre in data['prereqs']:
        if pre in courses_db:
            course_dependency_map[pre].append(code)


# 2. core (main logic: gpa, grade points, chain impact, gpa status, allowed credits):


GRADE_POINTS = {
    'A+': 4.0, 'A': 4.0, 'A-': 3.7,
    'B+': 3.3, 'B': 3.0, 'B-': 2.7,
    'C+': 2.3, 'C': 2.0, 'C-': 1.7,
    'D+': 1.3, 'D': 1.0,
    'F': 0.0
}

POINTS_TO_GRADE = {v: k for k, v in GRADE_POINTS.items()}
def get_grade_name(points):
    for name, p in GRADE_POINTS.items():
        if points == p: return name
    return str(points)

def calculate_chain_impact(course_code, memo=None):
    if memo is None: memo = {}
    if course_code in memo: return memo[course_code]
    impact = 0
    if course_code in course_dependency_map:
        children = course_dependency_map[course_code]
        for child in children:
            impact += 1 + calculate_chain_impact(child, memo)
    memo[course_code] = impact
    return impact

course_impact_scores = {code: calculate_chain_impact(code) for code in courses_db}

class AcademicAgent:
    def __init__(self, history, finished_sem_index):
        self.history = history
        self.finished_sem_index = finished_sem_index
        self.gpa = 0.0
        self.credits_completed = 0
        self._calculate_status()

    def _calculate_status(self):
        total_points = 0
        total_credits = 0
        for code, data in self.history.items():
            cr = data['credits']
            grade = data['grade']
            if grade >= 1.0:
                self.credits_completed += cr
            total_points += grade * cr
            total_credits += cr

        if total_credits > 0:
            self.gpa = total_points / total_credits
        else:
            self.gpa = 0.0

    def get_max_allowed_credits(self, is_summer):
        if is_summer:
            return 9 # Summer Limit
        if self.gpa < 2.0:
            return 14 # Probation
        return 18 # Normal

    def recommend_courses(self, strategy, is_summer):
        eligible_courses = []
        next_sem_idx = self.finished_sem_index + 1

        for code, details in courses_db.items():
            if code in self.history and self.history[code]['grade'] >= 1.0:
                continue

            course_sem = course_semester_map.get(code, 99)

            if is_summer:
                # Summer: only catch-up ( no future courses )
                if course_sem > self.finished_sem_index:
                    continue
            else:
                # normal Past + Next Semester
                if course_sem > next_sem_idx:
                    continue

            prereqs_met = True
            for pre in details['prereqs']:
                if pre not in self.history or self.history[pre]['grade'] < 1.0:
                    prereqs_met = False
                    break

            if prereqs_met:
                eligible_courses.append(code)

        scored_courses = []
        for code in eligible_courses:
            score = 0
            is_retake = (code in self.history and self.history[code]['grade'] < 1.0)
            chain_len = course_impact_scores.get(code, 0)
            difficulty = courses_db[code]['difficulty']

            if strategy == 'mix':
                if is_retake: score += 10000 if chain_len > 0 else 1000
                else: score += 5000 + (chain_len * 100) if chain_len > 0 else (500 - difficulty * 10)
            elif strategy == 'raise_gpa':
                if is_retake: score += 5000
                score += (10 - difficulty) * 100
            elif strategy == 'graduate_fast':
                if is_retake: score += 5000
                score += chain_len * 500

            heapq.heappush(scored_courses, (-score, code))

        max_credits = self.get_max_allowed_credits(is_summer)
        selected_schedule = []
        current_credits = 0

        while scored_courses and current_credits < max_credits:
            score, code = heapq.heappop(scored_courses)
            cr = courses_db[code]['credits']
            if 'UC' in code: cr = 2

            if current_credits + cr <= max_credits:
                selected_schedule.append(code)
                current_credits += cr

        return selected_schedule, current_credits, max_credits


# 3. INTERACTIVE INPUT FUNCTIONS

def get_grade_input(course_name):
    while True:
        g = input(f"   Grade for {course_name} (A+..F or N): ").strip().upper()
        if g == 'N': return None
        if g in GRADE_POINTS: return GRADE_POINTS[g]
        print("    Invalid. Try again.")

def handle_ur_input(history, added_keys_this_sem):
    while True:
        print("\n   --- Select UR Course ---")
        for idx, ur in enumerate(UR_COURSES_LIST):
            is_taken = any(h_data.get('name') == ur['name'] for h_data in history.values())
            if not is_taken:
                print(f"   {idx+1}. {ur['name']} ({ur['credits']} hrs)")
        print("   0. Done / No more URs")
        try:
            choice = int(input("   Choose number: "))
            if choice == 0: break
            if 1 <= choice <= len(UR_COURSES_LIST):
                selected = UR_COURSES_LIST[choice-1]
                if any(h_data.get('name') == selected['name'] for h_data in history.values()):
                      print("    You already added this course.")
                      continue
                grade = get_grade_input(selected['name'])
                if grade is not None:
                    code_key = f"UR_{len(history)+1}"
                    history[code_key] = {'grade': grade, 'credits': selected['credits'], 'name': selected['name']}
                    added_keys_this_sem.append(code_key)
                    print("    Added.")
                more = input("   Did you take *another* UR this semester? (y/n): ").lower()
                if more != 'y': break
            else:
                print("    Invalid number.")
        except ValueError:
            print("    Please enter a number.")

def execute_elective_addition(history, added_keys_this_sem):
    while True:
        print("\n   --- Enter Elective Details ---")
        name = input("   Elective Name: ")
        try:
            crs = int(input("   Credit Hours: "))
            grade = get_grade_input(name)
            if grade is not None:
                code_key = f"ELEC_{len(history)+1}"
                history[code_key] = {'grade': grade, 'credits': crs, 'name': name}
                added_keys_this_sem.append(code_key)
                print("    Elective Added.")
        except ValueError:
            print("    Invalid credit hours.")

        again = input("   Did you take *another* elective? (y/n): ").lower().strip()
        if again != 'y': break

def review_semester_data(sem_name, history, sem_keys):
    if not sem_keys: return

    while True:
        print(f"\n --- Review: {sem_name} Summary ---")
        print("   ID  | Course Name                    | Grade")
        print("   --- | ---------------------------- | -----")

        valid_keys = []
        for i, key in enumerate(sem_keys):
            if key in history:
                data = history[key]
                grade_display = get_grade_name(data['grade'])
                print(f"   {i+1}.  | {data['name'][:28]:<28} | {grade_display}")
                valid_keys.append(key)

        print("\n   Choose an option:")
        print("   0.  Move to Next Semester (Confirm)")
        print("   #. Enter Number (1, 2...) to Edit")

        choice = input("   > ")

        if choice == '0':
            print("    Semester Confirmed.")
            break

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(valid_keys):
                key_to_edit = valid_keys[idx]
                course_data = history[key_to_edit]
                print(f"    Editing: {course_data['name']}")
                new_grade = get_grade_input(course_data['name'])
                if new_grade is not None:
                    history[key_to_edit]['grade'] = new_grade
                    print("    Updated.")
                else:
                    print("    Removed.")
                    del history[key_to_edit]
            else:
                print("    Invalid number.")
        except ValueError:
            print("    Invalid input.")


# the smart search and matching for the courses

def find_course_code_smart(user_input, history):
    user_input = user_input.strip().upper()

    # 1. here we check if its exactly a code (case insensitive)
    if user_input in courses_db:
        return user_input, courses_db[user_input]['name']

    # 2. check if it matches a word in core course names
    for code, data in courses_db.items():
        if user_input in data['name'].upper():
            return code, data['name']

    # 3. check university requirements ( the URs )
    for ur in UR_COURSES_LIST:
        if user_input in ur['name'].upper():
            # Find the first UCx that is NOT in history
            for i in range(1, 8): # UC1 to UC7
                uc_code = f"UC{i}"
                if uc_code not in history:
                    return uc_code, ur['name']

    return None, None


# summer logic updated status

def handle_summer_logic(history):
    print("\n" + "="*40)
    print(" SUMMER COURSES CHECK")
    print("="*40)

    ans = input("Did you take any Summer courses during your study? (yes/no): ").strip().lower()
    if ans not in ['yes', 'y']:
        return

    try:
        count = int(input("How many summers did you take? "))
    except ValueError:
        print("Invalid number. Skipping summer.")
        return

    for i in range(count):
        print(f"\n--- Summer #{i+1} Details ---")

        # 1. asking about when the user took the summer semster
        input("Where did you get it? (e.g., 'After 1 and 2'): ")

        # 2. the programm asking the user to input (code OR Name)
        print("\nPlease enter the Courses you took (Code OR Name).")
        print("Example: 'Mechanics', 'CSE014', 'Arabic', 'Drawing'")
        print("Separate them by COMMA or SPACE (e.g. mechanics, arabic): ")

        raw_input = input("   > ").upper().replace(',', ' ')
        inputs = raw_input.split()

        added_summer_keys = []

        for item in inputs:
            if len(item) < 3 and item not in courses_db:
                continue

            found_code, found_name = find_course_code_smart(item, history)

            if found_code:
                if found_code in history:
                    print(f"   ℹ {found_name} is already recorded.")
                    continue

                print(f"    Found: {found_name} ({found_code})")
                grade = get_grade_input(found_name)

                if grade is not None:
                    credits = 3
                    if 'UC' in found_code: credits = 2
                    elif found_code in courses_db: credits = courses_db[found_code]['credits']

                    history[found_code] = {
                        'grade': grade,
                        'credits': credits,
                        'name': found_name
                    }
                    added_summer_keys.append(found_code)
            else:
                print(f"    Could not identify course from '{item}'. Try entering its Code.")

        # 3. the programm asking about elecative courses
        elec_ans = input("Did you take any Electives in this summer? (y/n): ").lower()
        if elec_ans == 'y':
            execute_elective_addition(history, added_summer_keys)

        print(f" Recorded {len(added_summer_keys)} courses for Summer #{i+1}.")

def get_user_history():
    print("\n Let's calculate your current status.")
    try:
        sem_num_target = int(input("How many REGULAR semesters did you finish? (e.g. 4): "))
    except:
        sem_num_target = 1

    history = {}

    # heres the summer logic we used
    handle_summer_logic(history)


    print("\n" + "="*40)
    print(" REGULAR SEMESTERS ENTRY")
    print("="*40)

    actual_sem_finished = 0

    for i in range(1, sem_num_target + 1):
        sem_key = f"Semester {i}"
        added_keys_this_semester = []
        actual_sem_finished = i

        if sem_key in ai_engineering_program:
            print(f"\n --- {sem_key} ---")

            for course in ai_engineering_program[sem_key]:
                # we check here if the course is taken in summer
                if course['code'] in history:
                    print(f"    Skipping {course['code']} ({course['name']}) - Already taken in Summer/Earlier.")
                    continue
                # done

                c_type = course.get('type', 'Core')

                if c_type == 'UR':
                    print(f"\nDid you take a University Requirement (UR) in this slot? ({course['code']})")
                    ans = input("   (y/n): ").lower().strip()
                    if ans == 'y':
                        handle_ur_input(history, added_keys_this_semester)

                elif c_type == 'Elective':
                    print(f"\nDid you take an Elective in this slot? ({course['code']})")
                    ans = input("   (y/n): ").lower().strip()
                    if ans == 'y':
                        execute_elective_addition(history, added_keys_this_semester)

                else: # Core
                    grade = get_grade_input(course['name'])
                    if grade is not None:
                        history[course['code']] = {
                            'grade': grade,
                            'credits': 3,
                            'name': course['name']
                        }
                        added_keys_this_semester.append(course['code'])

            # the extra check for the user input :)
            print(f"\n Any other courses (outside plan) for {sem_key}?")
            extra = input("   (y/n): ").lower()
            if extra == 'y':
                execute_elective_addition(history, added_keys_this_semester)

        # review code
        if added_keys_this_semester:
            review_semester_data(sem_key, history, added_keys_this_semester)

        #  early exit check point :) (User Feature)
        if i < sem_num_target:
            print(f"\n Checkpoint: You finished {sem_key}.")
            print(f"   Next is Semester {i+1}. Do you want to continue entering data?")
            print(f"   (Press Enter to Continue, or type 'STOP' if you are actually done)")
            stop_choice = input("   > ").strip().upper()
            if stop_choice == 'STOP':
                print("    Stopping data entry here.")
                break

    return history, actual_sem_finished

# Ai function
def get_ai_advice(student_name, gpa, schedule, strategy, is_summer):
    print(" Connecting to Hugging Face (might take a few seconds)...")
    try:
        client = InferenceClient(token=HF_TOKEN)

        courses_text = ""
        for code in schedule:
            if code in courses_db: c_name = courses_db[code]['name']
            else: c_name = "Course"
            is_f = (code in agent.history and agent.history[code]['grade'] < 1.0)
            retake_txt = " (Retake)" if is_f else ""
            courses_text += f"- {code}: {c_name}{retake_txt}\n"

        sem_type = "SUMMER SEMESTER" if is_summer else "NORMAL SEMESTER"

        # advisor prompt
        messages = [
            {
                "role": "user",
                "content": f"""
You are an expert Academic Advisor. Your task is to analyze the student's schedule and provide direct guidance.

Context:
- GPA: {gpa:.2f} (Needs improvement if low)
- Strategy: {strategy}
- Semester: {sem_type}
- Courses:
{courses_text}

Instructions:
1. Do NOT generate a conversation or dialogue.
2. Speak directly TO the student (use "You").
3. Follow this exact format:

*  RISK ANALYSIS: [Identify critical/retake courses and specific warnings]
*  GPA STRATEGY: [Specific grades to target based on strategy]
*  EXECUTION: [One actionable time-management tip]

Tone: Professional, direct, but encouraging.
"""
            }
        ]

        #  Using Zephyr (The working model)
        response = client.chat_completion(
            messages=messages,
            model="HuggingFaceH4/zephyr-7b-beta",
            max_tokens=500,
            temperature=0.7
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"\n AI Advice Unavailable.\nError: {str(e)}"


# 4. MAIN EXECUTION
if __name__ == "__main__":
    print("\n" + "="*60)
    print(f" Galala University - AI Academic Advisor")
    print("="*60)

    # Note: student_name is used in the prompt context but not printed in the advice
    student_name = input("Enter your name: ")

    # 1. Get Data
    history_data, finished_sem_idx = get_user_history()

    # 2. Agent
    agent = AcademicAgent(history_data, finished_sem_idx)

    print("\n" + "-"*60)
    print(f" Calculated GPA: {agent.gpa:.2f}")
    if agent.gpa < 2.0:
        print(" Status: Probation (GPA < 2.0)")
    else:
        print(" Status: Good Standing")
    print("-"*60)

    # 3. Choose Semester Mode
    print("\n Which semester are you registering for?")
    print("   1. Normal/Upcoming Semester (Standard Plan)")
    print("   2. Summer Semester (Catch-up / Max 9 Hours)")
    sem_choice = input("   > ")
    is_summer = (sem_choice == '2')

    # 4. Choose Strategy
    selected_strategy = 'mix'
    if not is_summer:
        print("\n Select your Goal:")
        print("   1. Raise GPA")
        print("   2. Graduate on Time")
        print("   3. Mix Strategy (Recommended)")
        choice = input("   > ")
        strategy_map = {'1': 'raise_gpa', '2': 'graduate_fast', '3': 'mix'}
        selected_strategy = strategy_map.get(choice, 'mix')
    else:
        print("\n Summer Mode Selected: Prioritizing Retakes & Catch-up.")
        selected_strategy = 'mix'

    print(f"\n Analyzing schedule...")

    # 5. Recommend
    schedule, credits, limit = agent.recommend_courses(selected_strategy, is_summer)

    print(f"\n Recommended Schedule ({'SUMMER' if is_summer else 'NORMAL'}):")
    if not schedule:
        print("   (No eligible courses found to register based on these constraints)")

    for code in schedule:
        name = courses_db[code]['name']
        is_retake = code in history_data and history_data[code]['grade'] < 1.0
        chain = course_impact_scores.get(code, 0)

        tags = []
        if is_retake: tags.append(" Retake")
        if chain > 2: tags.append(" Critical")
        tag_str = f"[{' | '.join(tags)}]" if tags else ""

        print(f"    {code}: {name} {tag_str}")

    print(f"\n Total Credits: {credits} / {limit}")

    print("\n Asking AI Advisor (Hugging Face)...")
    print(get_ai_advice(student_name, agent.gpa, schedule, selected_strategy, is_summer))
    print("="*60)