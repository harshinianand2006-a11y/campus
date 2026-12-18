
from langchain.tools import tool
from database import get_connection


# TOOL 1: COURSE SEARCH
@tool
def search_courses(keyword: str) -> str:
    """Search available courses using a course name or keyword."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT course_id, course_name, description,
               duration, min_cgpa
        FROM courses
        WHERE course_name LIKE ?
        OR description LIKE ?
    """, (f"%{keyword}%", f"%{keyword}%"))

    results = cursor.fetchall()
    conn.close()

    if not results:
        return "No matching courses found."

    response = "Available Courses:\n"

    for course in results:
        response += f"""
        Course ID: {course[0]}
        Course Name: {course[1]}
        Description: {course[2]}
        Duration: {course[3]}
        Minimum CGPA: {course[4]}
        """

    return response


# TOOL 2: ELIGIBILITY CHECK
@tool
def check_eligibility(
    course_name: str,
    branch: str,
    cgpa: float,
    backlogs: int
) -> str:
    """Check student eligibility based on course criteria, branch, CGPA and backlogs."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT course_name, min_cgpa,
               allowed_branches, max_backlogs
        FROM courses
        WHERE course_name LIKE ?
    """, (f"%{course_name}%",))

    course = cursor.fetchone()
    conn.close()

    if not course:
        return "Course not found."

    name, min_cgpa, branches, max_backlogs = course

    allowed_branches = [
        b.strip().upper()
        for b in branches.split(",")
    ]

    student_branch = branch.strip().upper()

    if student_branch not in allowed_branches:
        return f"Not eligible. Allowed branches: {branches}"

    if cgpa < min_cgpa:
        return f"Not eligible. Minimum CGPA required: {min_cgpa}"

    if backlogs > max_backlogs:
        return f"Not eligible. Maximum backlogs allowed: {max_backlogs}"

    return f"""
    ELIGIBLE!

    Course: {name}
    Branch: {student_branch}
    CGPA: {cgpa}
    Backlogs: {backlogs}

    All eligibility criteria are satisfied.
    """


# TOOL 3: SUPPORT TICKET
@tool
def create_support_ticket(
    student_name: str,
    email: str,
    issue: str
) -> str:
    """Create a student support ticket and return the generated ticket ID."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO tickets
        (student_name, email, issue)
        VALUES (?, ?, ?)
    """, (student_name, email, issue))

    ticket_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return f"""
    SUPPORT TICKET CREATED!

    Ticket ID: {ticket_id}
    Student: {student_name}
    Email: {email}
    Issue: {issue}
    Status: Open
    """
