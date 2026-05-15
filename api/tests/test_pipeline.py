import io
from pathlib import Path


def build_sample_csv() -> bytes:
    return """学生姓名,学号/工号,院系,专业,班级,课程音视频(40%),章节测验(20%),作业(25%),考试(15%),综合成绩,任务完成数,视频观看时长,课程视频进度
学生A,20240001,信息工程学院,软件技术,软件技术2401,35,16,22,12,85,18/20,260分钟,18/20
学生B,20240002,信息工程学院,软件技术,软件技术2401,30,14,20,11,75,15/20,210分钟,16/20
学生C,20240003,信息工程学院,软件技术,软件技术2401,38,18,23,13,92,20/20,320分钟,20/20
""".encode("utf-8")


def test_pipeline_end_to_end(client, app_paths: dict[str, Path]) -> None:
    upload_response = client.post(
        "/api/upload",
        files={"file": ("sample.csv", io.BytesIO(build_sample_csv()), "text/csv")},
    )
    assert upload_response.status_code == 200
    payload = upload_response.json()
    file_id = payload["file_id"]

    saved_csv = app_paths["data_dir"] / f"{file_id}.csv"
    assert saved_csv.exists()

    analyze_response = client.post(f"/api/analyze?file_id={file_id}")
    assert analyze_response.status_code == 200
    analyze_payload = analyze_response.json()
    assert analyze_payload["class_stats"]["average_score"] > 0
    assert analyze_payload["visualization_urls"]["task_completion"].startswith(f"/static/{file_id}/")
    assert (app_paths["static_dir"] / file_id / "task_completion.png").exists()

    cluster_response = client.post(f"/api/cluster?file_id={file_id}")
    assert cluster_response.status_code == 200
    cluster_payload = cluster_response.json()
    assert len(cluster_payload["cluster_summary"]) == 3
    assert (app_paths["data_dir"] / f"{file_id}_clustered.csv").exists()
    assert (app_paths["static_dir"] / file_id / "task_vs_score_clusters.png").exists()

    student_report = client.get(f"/api/report/student/20240001?file_id={file_id}")
    assert student_report.status_code == 200
    student_path = app_paths["downloads_dir"] / file_id / Path(student_report.json()["report_url"]).name
    assert student_path.exists()

    teacher_report = client.get(f"/api/report/teacher/软件技术2401?file_id={file_id}")
    assert teacher_report.status_code == 200
    teacher_path = app_paths["downloads_dir"] / file_id / Path(teacher_report.json()["report_url"]).name
    assert teacher_path.exists()

    admin_report = client.get(f"/api/report/admin?file_id={file_id}")
    assert admin_report.status_code == 200
    admin_path = app_paths["downloads_dir"] / file_id / Path(admin_report.json()["report_url"]).name
    assert admin_path.exists()


def test_upload_rejects_invalid_extension(client) -> None:
    response = client.post(
        "/api/upload",
        files={"file": ("sample.txt", io.BytesIO(b"not-supported"), "text/plain")},
    )
    assert response.status_code == 400
    assert "不支持的文件格式" in response.json()["detail"]


def test_upload_rejects_missing_required_columns(client) -> None:
    broken_csv = "学生姓名,学号/工号\n学生A,20240001\n".encode("utf-8")
    response = client.post(
        "/api/upload",
        files={"file": ("broken.csv", io.BytesIO(broken_csv), "text/csv")},
    )
    assert response.status_code == 400
    assert "缺少必要字段" in response.json()["detail"]
