# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

주의
    이 코드는 어딘가 고장나 있습니다. 어디가 왜 고장났는지 찾는 것이
    13주차의 첫 번째 일입니다. 고치기 전에 「명세」부터 복원하세요.
"""
import csv
import sys

import config
import statistics


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들

def _시간범위_파싱(텍스트):
    """'01:30~03:30' 같은 시간 범위를 (경과시간, 시작분, 종료분)으로 바꾼다."""
    시작, 종료 = [부분.strip() for 부분 in 텍스트.split("~", 1)]

    def _분변환(시각):
        시, 분 = 시각.split(":", 1)
        return int(시) * 60 + int(분)

    시작분 = _분변환(시작)
    종료분 = _분변환(종료)
    if 종료분 < 시작분:
        종료분 += 24 * 60

    경과시간 = (종료분 - 시작분) / 60.0
    return 경과시간, 시작분, 종료분

def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    유효값 = []
    for 행 in 행들:
        원값 = (행.get(설정["수치열"]) or "").strip()
        if not 원값:
            continue
        if "~" in 원값:
            try:
                값, _, _ = _시간범위_파싱(원값)
                유효값.append(값)
            except (ValueError, TypeError):
                continue
        else:
            try:
                유효값.append(float(원값))
            except ValueError:
                continue

    중앙값 = float(statistics.median(유효값)) if 유효값 else 0.0

    for 행 in 행들:
        분류 = (행.get(설정["분류열"]) or "").strip()
        날짜 = (행.get(설정["날짜열"]) or "").strip()
        원값 = (행.get(설정["수치열"]) or "").strip()

        if 원값 == "":
            값 = 중앙값
        elif "~" in 원값:
            try:
                값, 시작분수, 종료분수 = _시간범위_파싱(원값)
                if 시작분수 >= 18 * 60 or 시작분수 < 6 * 60 or 종료분수 <= 6 * 60:
                    분류 = "밤잠"
            except (ValueError, TypeError):
                버림["숫자가 아님"] += 1
                continue
        else:
            try:
                값 = float(원값)
            except ValueError:
                버림["숫자가 아님"] += 1
                continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((날짜, 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별로 [합계, 건수, 최댓값] 을 한 번에 구한다."""
    합계 = {}
    건수 = {}
    최대 = {}

    for 날짜, 분류, 값 in 남김:
        if 분류 not in 합계:
            합계[분류] = 0
            건수[분류] = 0
            최대[분류] = 값

        합계[분류] = 합계[분류] + 값
        건수[분류] = 건수[분류] + 1
        if 값 > 최대[분류]:
            최대[분류] = 값

    return {"합계": 합계, "건수": 건수, "최댓값": 최대}


def 표_찍기(제목, 표, 단위):
    """분류별 숫자 하나를 큰 값부터 줄 세워 찍는다."""
    print()
    print(제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]

<<<<<<< HEAD
    print()
    print("[분류별 합계]")
    합계 = {}
    for _, 분류, 값 in 남김:
        합계[분류] = 합계.get(분류, 0) + 값
    for 분류 in sorted(합계, key=lambda k: -합계[k]):
        print("  %-12s %10s %s" % (분류, format(round(합계[분류], 2), ","), 단위))

    print()
    print("[분류별 건수]")
    건수 = {}
    for _, 분류, _ in 남김:
        건수[분류] = 건수.get(분류, 0) + 1
    for 분류 in sorted(건수, key=lambda k: -건수[k]):
        print("  %-12s %10s 건" % (분류, format(건수[분류], ",")))

    print()
    print("[분류별 최댓값]")
    최대 = {}
    for _, 분류, 값 in 남김:
        if 분류 not in 최대 or 값 > 최대[분류]:
            최대[분류] = 값
    for 분류 in sorted(최대, key=lambda k: -최대[k]):
        print("  %-12s %10s %s" % (분류, format(round(최대[분류], 2), ","), 단위))
=======
    결과 = 묶기(남김)
    합계 = 결과["합계"]
    건수 = 결과["건수"]
    최대 = 결과["최댓값"]

    표_찍기("[분류별 합계]", 합계, 단위)
    표_찍기("[분류별 건수]", 건수, "건")
    표_찍기("[분류별 최댓값]", 최대, 단위)
>>>>>>> f4ff637e705e80df864bdac8fa205e551d0e483f

    print()
    if 남김:
        전체합 = sum(값 for _, _, 값 in 남김)
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 설정_불러오기(도메인명=None):
    """인자 또는 config 기본값으로 설정을 가져온다."""
    if 도메인명 and hasattr(config, "DOMAINS") and 도메인명 in config.DOMAINS:
        return config.DOMAINS[도메인명]
    return config.설정()

def 내보내기(남김, 경로="결과.csv"):
    합계 = {}
    for 행 in 남김:
        구분 = 행[1]
        합계[구분] = 합계.get(구분, 0) + 행[2]
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)
        쓰기.writerow(["분류", "합계"])
        for 분류, 값 in sorted(합계.items(), key=lambda x: -x[1]):
            쓰기.writerow([분류, 값])

def 찾기(남김, 구분명):
    일치 = [행 for 행 in 남김 if 행[1] == 구분명]
    if not 일치:
        print(f"[검색: {구분명}] 결과 없음")
        return
    합계 = sum(행[2] for 행 in 일치)
    print(f"[검색: {구분명}] {len(일치)}건 · 합계: {합계}")


def main(도메인명=None):
    선택_도메인 = 도메인명 if 도메인명 is not None else (sys.argv[1] if len(sys.argv) >= 2 else None)
    설정 = 설정_불러오기(선택_도메인)
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)
    검색어 = sys.argv[2] if len(sys.argv) >= 3 else "밤잠"
    찾기(남김, 검색어)
    내보내기(남김)



if __name__ == "__main__":
<<<<<<< HEAD
    main()
=======
    main()




>>>>>>> f4ff637e705e80df864bdac8fa205e551d0e483f
