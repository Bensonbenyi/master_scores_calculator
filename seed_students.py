import random
from typing import List, Dict

from app import app, db, User

# 预置学生基础信息
STUDENTS: List[Dict[str, str]] = [
    {"full_name": "张伟", "student_id": "229202200158", "major": "计算机科学与技术"},
    {"full_name": "李娜", "student_id": "229202300427", "major": "软件工程"},
    {"full_name": "王强", "student_id": "229202400392", "major": "人工智能"},
    {"full_name": "陈静", "student_id": "229202200613", "major": "数字媒体技术"},
    {"full_name": "刘洋", "student_id": "229202300289", "major": "网络安全"},
    {"full_name": "赵敏", "student_id": "229202400761", "major": "软件工程"},
    {"full_name": "黄磊", "student_id": "229202200934", "major": "人工智能"},
    {"full_name": "周婷", "student_id": "229202300518", "major": "数字媒体技术"},
    {"full_name": "吴昊", "student_id": "229202400247", "major": "网络安全"},
    {"full_name": "郑雪", "student_id": "229202300806", "major": "计算机科学与技术"},
]


def scale_scores(scores: Dict[str, float], limit: float) -> Dict[str, float]:
    """按需等比例缩放得分以满足限制。"""
    total = sum(scores.values())
    if total <= limit or total == 0:
        return scores

    factor = limit / total
    return {key: round(value * factor, 3) for key, value in scores.items()}


def generate_academic_talent_scores() -> Dict[str, float]:
    raw_scores = {
        "paper_score": round(random.uniform(0, 4), 3),
        "patent_score": round(random.uniform(0, 2), 3),
        "competition_national_score": round(random.uniform(0, 4), 3),
        "competition_provincial_score": round(random.uniform(0, 1.5), 3),
        "csp_score": round(random.uniform(0, 1.5), 3),
        "innovation_project_score": round(random.uniform(0, 1.5), 3),
    }

    scaled_scores = scale_scores(raw_scores, 12)
    scaled_scores["total"] = round(sum(scaled_scores.values()), 3)
    return scaled_scores


def generate_comprehensive_scores() -> Dict[str, float]:
    honor_score = round(random.uniform(0, 0.3), 3)
    social_work_score = round(random.uniform(0, 2), 3)
    volunteer_hours = random.randint(200, 260)

    volunteer_score = 1
    additional_hours = volunteer_hours - 200
    additional_score = min((additional_hours // 2) * 0.05, 1)
    volunteer_score = round(volunteer_score + additional_score, 3)

    total = min(honor_score + social_work_score + volunteer_score, 8)

    return {
        "honor_score": honor_score,
        "social_work_score": social_work_score,
        "volunteer_score": volunteer_score,
        "volunteer_hours": volunteer_hours,
        "total": round(total, 3),
    }


def upsert_student(student: Dict[str, str]) -> None:
    username = student["student_id"]

    user = User.query.filter_by(username=username).first()
    created = False
    if not user:
        user = User(username=username, role="student")
        user.set_password("123456")
        db.session.add(user)
        created = True

    user.full_name = student["full_name"]
    user.student_id = student["student_id"]
    user.major = student["major"]

    academic_raw_score = round(random.uniform(78, 95), 3)
    academic_weighted = round(academic_raw_score * 0.8, 3)

    academic_talent_scores = generate_academic_talent_scores()
    comprehensive_scores = generate_comprehensive_scores()

    user.academic_score = academic_weighted
    user.academic_talent_score = academic_talent_scores["total"]
    user.comprehensive_score = comprehensive_scores["total"]
    user.final_score = round(
        academic_weighted + academic_talent_scores["total"] + comprehensive_scores["total"],
        3,
    )

    user.paper_score = academic_talent_scores["paper_score"]
    user.patent_score = academic_talent_scores["patent_score"]
    user.competition_national_score = academic_talent_scores["competition_national_score"]
    user.competition_provincial_score = academic_talent_scores["competition_provincial_score"]
    user.csp_score = academic_talent_scores["csp_score"]
    user.innovation_project_score = academic_talent_scores["innovation_project_score"]

    user.honor_score = comprehensive_scores["honor_score"]
    user.social_work_score = comprehensive_scores["social_work_score"]
    user.volunteer_score = comprehensive_scores["volunteer_score"]
    user.volunteer_hours = comprehensive_scores["volunteer_hours"]

    status = "创建" if created else "更新"
    print(f"{status}学生：{user.full_name}（{username}）")


def main() -> None:
    with app.app_context():
        for student in STUDENTS:
            upsert_student(student)
        db.session.commit()
        print("学生数据已保存。")


if __name__ == "__main__":
    main()

