import csv
import pytest
import config
from main import 읽기, 정제, 수면시간_변환, 결과_내보내기


설정 = config.설정()


def 데이터(시간):
    return [{"날짜": "2026-03-03", "구분": "밤잠", "시간": 시간}]


# 1. 정상적인 정수 데이터
def test_normal_value():
    남김, 버림 = 정제(데이터("8"), 설정)
    assert 남김 == [("2026-03-03", "밤잠", 8)]
    assert sum(버림.values()) == 0


# 2. 빈칸 데이터
def test_empty_value():
    남김, 버림 = 정제(데이터(""), 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


# 3. 잘못된 숫자
def test_invalid_number():
    남김, 버림 = 정제(데이터("abc"), 설정)
    assert 남김 == []
    assert 버림["숫자가 아님"] == 1


# 4. 최댓값 24시간
def test_maximum_value():
    남김, 버림 = 정제(데이터("24"), 설정)
    assert 남김[0][2] == 24
    assert sum(버림.values()) == 0


# 5. 허용 범위를 벗어난 데이터
def test_out_of_range():
    남김, 버림 = 정제(데이터("25") + 데이터("-1"), 설정)
    assert 남김 == []
    assert 버림["범위 밖"] == 2


# 6. 일반적인 수면시간 변환
def test_sleep_duration():
    assert 수면시간_변환("14:30~17:30") == 3
    남김, 버림 = 정제(데이터("14:30~17:30"), 설정)
    assert 남김[0][2] == 3
    assert sum(버림.values()) == 0


# 7. 자정을 넘어가는 수면시간
def test_midnight():
    assert 수면시간_변환("23:30~05:30") == 6
    assert 수면시간_변환("22:30~01:30") == 3


# 8. 잘못된 시각 처리
def test_invalid_time():
    with pytest.raises(ValueError):
        수면시간_변환("25:30~05:30")

    남김, 버림 = 정제(데이터("25:30~05:30"), 설정)
    assert 남김 == []
    assert 버림["숫자가 아님"] == 1


# 9. 존재하지 않는 파일 처리
def test_missing_file(tmp_path):
    with pytest.raises(RuntimeError):
        읽기(tmp_path / "없는파일.csv")


# 10. CSV 파일 생성 확인
def test_export_file(tmp_path):
    경로 = tmp_path / "result.csv"
    남김 = [("2026-03-03", "밤잠", 8)]

    결과_내보내기(남김, 설정, 경로)

    assert 경로.exists()
    assert 경로.read_bytes().startswith(b"\xef\xbb\xbf")


# 11. CSV 분석 결과 확인
def test_export_content(tmp_path):
    경로 = tmp_path / "result.csv"

    남김 = [
        ("2026-03-03", "밤잠", 8),
        ("2026-03-04", "밤잠", 6),
        ("2026-03-05", "낮잠", 2)
    ]

    결과_내보내기(남김, 설정, 경로)

    with open(경로, encoding="utf-8-sig") as f:
        결과 = list(csv.DictReader(f))

    assert len(결과) == 2
    assert 결과[0]["분류"] == "밤잠"
    assert float(결과[0]["합계"]) == 14
    assert int(결과[0]["건수"]) == 2
    assert float(결과[0]["최댓값"]) == 8
    assert float(결과[0]["평균"]) == 7
    assert 결과[0]["단위"] == "시간"

    assert 결과[1]["분류"] == "낮잠"
    assert float(결과[1]["합계"]) == 2
    assert int(결과[1]["건수"]) == 1
    assert float(결과[1]["최댓값"]) == 2
    assert float(결과[1]["평균"]) == 2


# 12. 분석할 데이터가 없는 경우
def test_export_empty(tmp_path):
    경로 = tmp_path / "result.csv"

    결과_내보내기([], 설정, 경로)

    with open(경로, encoding="utf-8-sig") as f:
        결과 = list(csv.reader(f))

    assert 결과 == [
        ["분류", "합계", "건수", "최댓값", "평균", "단위"]
    ]