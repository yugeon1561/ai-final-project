# -*- coding: utf-8 -*-
"""기록 CSV를 읽어 분석하고 결과를 저장하는 프로그램."""

import csv
import re
import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    try:
        with open(경로, encoding="utf-8") as f:
            for 행 in csv.DictReader(f):
                행들.append(행)
    except (OSError, UnicodeError) as e:
        raise RuntimeError(f"파일 읽기 오류: {경로}") from e
    return 행들


def 수면시간_변환(원값):
    if not re.fullmatch(r"[0-9]{2}:[0-9]{2}~[0-9]{2}:[0-9]{2}", 원값):
        raise ValueError("잘못된 시간 형식")

    시작, 종료 = 원값.split("~")
    시작시, 시작분 = map(int, 시작.split(":"))
    종료시, 종료분 = map(int, 종료.split(":"))

    if not (0 <= 시작시 < 24 and 0 <= 종료시 < 24
            and 0 <= 시작분 < 60 and 0 <= 종료분 < 60):
        raise ValueError("잘못된 시각")

    시작시간 = 시작시 * 60 + 시작분
    종료시간 = 종료시 * 60 + 종료분

    차이 = (종료시간 - 시작시간) % 1440
    return 차이 / 60


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            if 설정["이름"] == "수면기록" and "~" in 원값:
                값 = 수면시간_변환(원값.strip())
            else:
                값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 분류별_통계(남김):
    """분류별 합계, 건수, 최댓값을 계산한다."""
    합계 = {}
    건수 = {}
    최대 = {}

    for 날짜, 분류, 값 in 남김:
        합계[분류] = 합계.get(분류, 0) + 값
        건수[분류] = 건수.get(분류, 0) + 1
        최대[분류] = max(최대.get(분류, 값), 값)

    return 합계, 건수, 최대


def 통계_출력(제목, 통계, 단위):
    """분류별 통계를 내림차순으로 출력한다."""
    print()
    print(제목)

    for 분류 in sorted(통계, key=lambda k: -통계[k]):
        print("  %-12s %10s %s" % (
            분류, format(통계[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    단위 = 설정["단위"]
    합계, 건수, 최대 = 분류별_통계(남김)

    통계_출력("[분류별 합계]", 합계, 단위)
    통계_출력("[분류별 건수]", 건수, "건")
    통계_출력("[분류별 최댓값]", 최대, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 += 값
        print("전체 평균: %.1f %s" % (
            전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 결과_내보내기(남김, 설정, 경로="result.csv"):
    """분류별 분석 결과를 CSV 파일로 저장한다."""
    합계, 건수, 최대 = 분류별_통계(남김)

    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        작성기 = csv.writer(f)

        작성기.writerow([
            "분류", "합계", "건수", "최댓값", "평균", "단위"
        ])

        for 분류 in sorted(합계, key=lambda k: -합계[k]):
            평균 = 합계[분류] / 건수[분류]

            작성기.writerow([
                분류,
                합계[분류],
                건수[분류],
                최대[분류],
                round(평균, 2),
                설정["단위"]
            ])


def main():
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)

    결과_내보내기(남김, 설정)
    print("\n분석 결과 저장 완료: result.csv")


if __name__ == "__main__":
    main()