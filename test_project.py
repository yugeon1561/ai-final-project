import pytest
import config
from main import 읽기, 정제, 수면시간_변환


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