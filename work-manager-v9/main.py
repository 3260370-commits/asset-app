# -*- coding: utf-8 -*-
"""
일일업무 & 할일 관리 프로그램 (v4.0.0)
- UI를 Tkinter/ttkbootstrap에서 pywebview 기반 HTML/CSS/JS 대시보드로 전면 교체
  (Python은 SQLite DB와 로직만 담당하고, 화면은 web/dashboard.html이 그림)
- 화면 구성: 오늘 업무 / 전체 조회·관리 / 주간 리포트 / 설정 (4개 탭)
- 업무 로그와 할일을 "tasks" 단일 테이블로 통합 (프로젝트명/업무종류/내용/상태)
- 완료 처리된 항목이 곧 업무일지 기록이 되는 구조
- 시간 입력란은 항목을 선택해도 항상 비워져 있음 (비워두고 저장하면: 새 항목은 저장 시점
  시각, 수정은 원래 저장돼 있던 시간이 그대로 유지됨 - 선택한 항목의 시간이 다른 새 항목에
  잘못 상속되는 문제 방지)
- 이월은 "다음날로 바로 이월"(원클릭) / "날짜 선택 이월"(달력에서 원하는 날짜 선택) 둘 다 지원
- 매일 해야할 일(반복 업무)을 완료하지 않으면, 새로 중복 생성되지 않고 다음날로 그대로
  이월됨 (완료한 경우에만 다음날 새 사본이 생성됨)
- 메뉴 설정 > 프로젝트 관리에서 프로젝트명도 이름변경 가능 (이름변경 시 이미 기록된 모든
  항목의 프로젝트명도 함께 새 이름으로 바뀜, 새 이름이 기존 프로젝트와 같으면 자동으로 병합)
- 메뉴 설정 > 업무종류 관리에서 업무종류 이름을 바꾸거나 삭제 가능
  (이름변경/삭제는 그 값을 쓰는 모든 항목에 함께 적용되고, 삭제해도 항목 자체는 남고
  업무종류만 비워짐. 둘 다 Ctrl+Z로 되돌릴 수 있음)
- 프로젝트명 목록에는 "루틴"/"기타"가 항상 기본값으로 들어있음 (구버전에서 자유 입력만 하고
  등록은 안 됐던 "매일루틴"/"매일 루틴" 데이터도 공백 유무와 무관하게 실행 시 자동으로
  "루틴"으로 통합됨)
- 오늘 업무/할일, 전체 조회/관리 탭 모두 목록에서 Delete 키로 선택 항목 삭제 가능
- 달력 뷰: 날짜별 미완료 항목 개수 + 주요 일정(선택 날짜 하단 패널) + 마감일 항목 패널
  (날짜를 우클릭하면 바로 개인 연차로 등록/해제 가능, 루틴 프로젝트 항목은 배지 집계에서 제외)
  (달력 버튼은 고정된 위젯을 재사용해 클릭/월 이동 시 화면이 깜빡이며 새로고침되는 현상이 없음)
- 연속 빠른 입력: 프로젝트명/업무종류/우선순위는 항상 유지, 내용만 Enter/추가 버튼으로 반복 추가
  (프로젝트명을 고르면 업무종류 목록이 해당 프로젝트에서 실제 사용한 항목으로 좁혀짐)
  (새 프로젝트명을 입력해 저장하면 프로젝트 목록/필터에 즉시 자동 등록됨)
- "추가" 버튼은 편집중이어도 항상 새 항목을 추가하고, "저장" 버튼은 선택한 항목만 수정한다
- 상태 변경/삭제/이월 등 자주 쓰는 버튼을 목록 위쪽에 배치 (아래로 스크롤할 필요 없음)
- 시간 입력란은 숫자만 입력해도 2자리 뒤에 ":"이 자동으로 붙음 (예: "930" -> "09:30")
- 마감일은 YYYY-MM-DD / YYYYMMDD / YYMMDD 자유 입력 + 달력 버튼으로 선택 입력 가능
- 매일 해야할 일(반복 업무)의 기본 프로젝트명은 "루틴"이며, "루틴" 프로젝트 항목은 주간
  리포트/달력 배지에서 자동 제외됨
- 표 헤더(시간/프로젝트명/내용 등)를 클릭하면 그 컬럼 기준으로 오름/내림차순 정렬
- 달력: 오늘 / 주말 / 공휴일(holidays 패키지로 음력 포함 자동 계산) / 개인 연차를 각각 다른 색으로 표시
- 선택한 미완료(진행중/보류) 항목만 이월되는 기능 (선택하지 않으면 이월되지 않음)
- Ctrl+Z(또는 메뉴 "편집 > 실행 취소")로 추가/수정/삭제/상태변경/이월 등을 되돌릴 수 있음
- 전체 조회/관리 탭: 시작일/종료일을 📅 달력 선택으로도 입력 가능, 텍스트/엑셀 파일로 내보내기
- 주간 리포트: 몇 년도 몇 주차인지 표기, 주 이동 시 화면을 비워 다른 주 내용과 헷갈리지 않게 하고,
  리포트 내용은 직접 수정도 가능 (완료/진행중 집계에서 "루틴" 프로젝트는 자동 제외)
- 리스트는 프로젝트명 → 업무종류 순으로 그룹 정렬
- SQLite 로컬 DB, 사용자 데이터 폴더에 고정 저장 (exe 위치와 무관, 업데이트 시 자동 유지)
- UI: 에어비앤비 톤의 카드형 대시보드 디자인 (web/dashboard.html, 순수 HTML/CSS/JS)
"""

import os
import re
import sys
import json
import shutil
import sqlite3
import calendar
import functools
import datetime
from collections import defaultdict
import webview
import holidays as kr_holidays

APP_VERSION = "9.0.0"

# ---------------------------------------------------------------------------
# 경로 / DB 유틸
# ---------------------------------------------------------------------------

def get_base_dir():
    """exe로 패키징된 경우 실행 파일 위치, 아니면 스크립트 위치를 기준 폴더로 사용
    (구버전 DB 자동 이관을 위해서만 사용)"""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def get_resource_path(*parts):
    """번들된 리소스(web/dashboard.html 등)의 실제 경로를 반환한다.
    PyInstaller --onefile로 패키징하면 --add-data로 넣은 파일은 실행 파일 옆이 아니라
    sys._MEIPASS(임시 압축 해제 폴더)에 풀리므로, get_base_dir()과는 다른 기준을 써야 한다."""
    base = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, *parts)


def get_data_dir():
    """exe 위치·이름이 바뀌어도 항상 같은 데이터에 연결되도록 사용자 데이터 폴더에 고정 저장"""
    if sys.platform == "win32":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        data_dir = os.path.join(base, "WorkManager")
    else:
        data_dir = os.path.join(os.path.expanduser("~"), ".work_manager")
    os.makedirs(data_dir, exist_ok=True)
    return data_dir


def migrate_legacy_db_if_needed(new_db_path):
    """v1.1.0 이하는 exe 옆 폴더에 DB를 저장했다. 새 위치에 DB가 없고 옛 위치에 있으면 1회 복사."""
    if os.path.exists(new_db_path):
        return
    legacy_path = os.path.join(get_base_dir(), "work_manager.db")
    if os.path.exists(legacy_path):
        try:
            shutil.copy2(legacy_path, new_db_path)
        except OSError:
            pass


DB_PATH = os.path.join(get_data_dir(), "work_manager.db")
migrate_legacy_db_if_needed(DB_PATH)

PRIORITIES = ["상", "중", "하"]
STATUSES = ["진행중", "완료", "보류"]
PRIORITY_RANK = {"상": 0, "중": 1, "하": 2}
UNASSIGNED = "미지정"
WEEKDAY_NAMES = ["월", "화", "수", "목", "금", "토", "일"]
ROUTINE_PROJECT = "루틴"  # 매일 해야할 일(반복 업무)의 기본 프로젝트명. 주간 리포트/달력 배지에서는 자동 제외된다.
OTHER_PROJECT = "기타"  # 분류하기 애매한 업무를 위한 기본 프로젝트명.
DEFAULT_PROJECTS = [ROUTINE_PROJECT, OTHER_PROJECT]

@functools.lru_cache(maxsize=None)
def get_kr_public_holidays(year):
    """holidays 패키지로 그 해의 한국 공휴일(설날/추석 등 음력 포함, 대체공휴일 포함)을 계산.
    인터넷 연결 없이 계산되며, 결과는 연도별로 캐시된다."""
    return {d.isoformat(): name for d, name in kr_holidays.KR(years=year).items()}


def parse_flexible_date(text):
    """YYYY-MM-DD, YYYY.MM.DD, YYYY/MM/DD, YYYYMMDD, YYMMDD 형식을 모두 허용해 ISO 문자열로 변환.
    빈 문자열이면 None, 형식이 잘못되면 ValueError."""
    s = (text or "").strip()
    if not s:
        return None
    s_norm = s.replace(".", "-").replace("/", "-")
    if re.fullmatch(r"\d{4}-\d{1,2}-\d{1,2}", s_norm):
        y, m, d = [int(p) for p in s_norm.split("-")]
    elif re.fullmatch(r"\d{8}", s_norm):
        y, m, d = int(s_norm[0:4]), int(s_norm[4:6]), int(s_norm[6:8])
    elif re.fullmatch(r"\d{6}", s_norm):
        y, m, d = 2000 + int(s_norm[0:2]), int(s_norm[2:4]), int(s_norm[4:6])
    else:
        raise ValueError("지원하지 않는 날짜 형식")
    return datetime.date(y, m, d).isoformat()


class DB:
    def __init__(self, path=DB_PATH):
        # pywebview는 JS -> Python API 호출을 별도 워커 스레드에서 실행하므로, 연결을 만든
        # 스레드와 실제 사용하는 스레드가 다르다. check_same_thread=False로 허용한다
        # (호출이 겹치지 않게 순차 처리되므로 별도 락 없이도 안전하다).
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._create_tables()
        self._migrate_legacy_tables()
        self._migrate_routine_project_name()

    def _ensure_column(self, table, col, coltype):
        cols = [r[1] for r in self.conn.execute(f"PRAGMA table_info({table})").fetchall()]
        if col not in cols:
            self.conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {coltype}")
            self.conn.commit()

    def _create_tables(self):
        cur = self.conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reg_date TEXT NOT NULL,
                reg_time TEXT NOT NULL,
                project TEXT,
                category TEXT,
                content TEXT NOT NULL,
                priority TEXT NOT NULL DEFAULT '중',
                due_date TEXT,
                status TEXT NOT NULL DEFAULT '진행중',
                memo TEXT,
                created_at TEXT NOT NULL,
                completed_at TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS schedules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sched_date TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS daily_recurring (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project TEXT,
                category TEXT,
                content TEXT NOT NULL,
                priority TEXT NOT NULL DEFAULT '중',
                active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS holidays (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hdate TEXT UNIQUE NOT NULL,
                name TEXT,
                created_at TEXT NOT NULL
            )
        """)
        self.conn.commit()
        # 기존 DB(구버전)에서 새로 추가된 컬럼 보강 - 기존 데이터는 그대로 유지됨
        self._ensure_column("tasks", "recurring_id", "INTEGER")
        self._ensure_column("tasks", "manual_order", "INTEGER")
        # pinned=1 이면 사용자가 그 날짜를 직접 지정한 것이므로 자동 이월이 건드리지 않는다.
        self._ensure_column("tasks", "pinned", "INTEGER NOT NULL DEFAULT 0")
        self._ensure_column("holidays", "leave_type", "TEXT NOT NULL DEFAULT 'custom'")

    def _rescue_stray_table(self, table, backup_name):
        """backup_name(예: logs_legacy_backup)이 이미 있는 상태에서 table이 또 존재하는 경우를 처리한다.
        예전 버전 exe를 실행하면 'CREATE TABLE IF NOT EXISTS'로 인해 빈 테이블이 재생성될 수 있다.
        데이터가 남아있으면 유실 없이 타임스탬프를 붙인 이름으로 보존하고, 비어있으면 그냥 지운다."""
        count = self.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        if count:
            unique_name = f"{backup_name}_{int(datetime.datetime.now().timestamp())}"
            self.conn.execute(f"ALTER TABLE {table} RENAME TO {unique_name}")
        else:
            self.conn.execute(f"DROP TABLE {table}")
        self.conn.commit()

    def _migrate_legacy_tables(self):
        """v1.2.0에서 쓰던 별도의 logs/todos 테이블이 있으면 tasks 테이블로 1회 이관하고
        원본은 이름만 바꿔 백업으로 보존한다 (데이터 유실 없음)."""
        tables = [r[0] for r in self.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()]
        now = datetime.datetime.now().isoformat(timespec="seconds")

        if "logs" in tables and "logs_legacy_backup" not in tables:
            rows = self.conn.execute(
                "SELECT log_date, log_time, project, category, content, created_at FROM logs"
            ).fetchall()
            for log_date, log_time, project, category, content, created_at in rows:
                self.conn.execute(
                    """INSERT INTO tasks
                       (reg_date, reg_time, project, category, content, priority, due_date, status, memo, created_at, completed_at)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (log_date, log_time, project, category, content, "중", None, "완료", None,
                     created_at or now, created_at or now),
                )
            self.conn.execute("ALTER TABLE logs RENAME TO logs_legacy_backup")
            self.conn.commit()
        elif "logs" in tables:
            # logs_legacy_backup이 이미 있는데 logs가 또 있다면(예: 예전 버전 실행으로 빈 테이블이 재생성된 경우)
            # 이름 충돌로 앱이 죽는 것을 막는다. 남은 데이터가 있으면 유실 없이 별도 이름으로 보존한다.
            self._rescue_stray_table("logs", "logs_legacy_backup")

        if "todos" in tables and "todos_legacy_backup" not in tables:
            rows = self.conn.execute(
                "SELECT title, project, priority, due_date, status, memo, created_at, completed_at FROM todos"
            ).fetchall()
            for title, project, priority, due_date, status, memo, created_at, completed_at in rows:
                created_at = created_at or now
                reg_date = due_date or created_at[:10]
                reg_time = created_at[11:16] if len(created_at) >= 16 else "00:00"
                self.conn.execute(
                    """INSERT INTO tasks
                       (reg_date, reg_time, project, category, content, priority, due_date, status, memo, created_at, completed_at)
                       VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (reg_date, reg_time, project, None, title, priority, due_date, status, memo,
                     created_at, completed_at),
                )
            self.conn.execute("ALTER TABLE todos RENAME TO todos_legacy_backup")
            self.conn.commit()
        elif "todos" in tables:
            self._rescue_stray_table("todos", "todos_legacy_backup")
            self.conn.commit()

    def _migrate_routine_project_name(self):
        """이전에 사용자가 직접 만든 '매일루틴'(또는 '매일 루틴' 등 공백 표기가 다른 버전) 프로젝트를
        새 기본값 '루틴'으로 1회 통합하고, 그 프로젝트명 자체는 목록에서 제거한다
        (기존 항목의 데이터는 유실되지 않음). 구버전에서는 프로젝트명을 자유 입력만 하고 projects
        테이블에는 등록되지 않았을 수 있으므로, projects 테이블뿐 아니라 실제 tasks/daily_recurring에
        남아있는 값도 함께 확인하고, 공백 유무와 무관하게 "매일루틴"으로 인식되는 값을 모두 찾는다."""
        candidates = set()
        for table, col in (("tasks", "project"), ("daily_recurring", "project"), ("projects", "name")):
            rows = self.conn.execute(f"SELECT DISTINCT {col} FROM {table} WHERE {col} IS NOT NULL").fetchall()
            for (name,) in rows:
                if name and name != ROUTINE_PROJECT and name.replace(" ", "") == "매일루틴":
                    candidates.add(name)
        if not candidates:
            return
        for legacy_name in candidates:
            self.conn.execute("UPDATE tasks SET project=? WHERE project=?", (ROUTINE_PROJECT, legacy_name))
            self.conn.execute(
                "UPDATE daily_recurring SET project=? WHERE project=?", (ROUTINE_PROJECT, legacy_name)
            )
            self.conn.execute("DELETE FROM projects WHERE name=?", (legacy_name,))
        self.conn.commit()

    # ---- projects ----
    def get_projects(self):
        rows = self.conn.execute("SELECT name FROM projects ORDER BY name").fetchall()
        return [r[0] for r in rows]

    def add_project(self, name):
        name = name.strip()
        if not name:
            return False
        try:
            self.conn.execute(
                "INSERT INTO projects (name, created_at) VALUES (?,?)",
                (name, datetime.datetime.now().isoformat(timespec="seconds")),
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_task_ids_with_project(self, project):
        return [r[0] for r in self.conn.execute(
            "SELECT id FROM tasks WHERE project=?", (project,)
        ).fetchall()]

    def get_daily_recurring_ids_with_project(self, project):
        return [r[0] for r in self.conn.execute(
            "SELECT id FROM daily_recurring WHERE project=?", (project,)
        ).fetchall()]

    def set_tasks_project(self, task_ids, project):
        if not task_ids:
            return
        placeholders = ",".join("?" for _ in task_ids)
        self.conn.execute(f"UPDATE tasks SET project=? WHERE id IN ({placeholders})", [project, *task_ids])
        self.conn.commit()

    def set_daily_recurring_project(self, rec_ids, project):
        if not rec_ids:
            return
        placeholders = ",".join("?" for _ in rec_ids)
        self.conn.execute(
            f"UPDATE daily_recurring SET project=? WHERE id IN ({placeholders})", [project, *rec_ids]
        )
        self.conn.commit()

    def delete_project(self, name):
        self.conn.execute("DELETE FROM projects WHERE name=?", (name,))
        self.conn.commit()

    # ---- tasks (통합: 업무로그 + 할일) ----
    def add_task(self, reg_date, reg_time, project, category, content, priority, due_date, status,
                 memo=None, recurring_id=None):
        now = datetime.datetime.now().isoformat(timespec="seconds")
        completed_at = now if status == "완료" else None
        cur = self.conn.execute(
            """INSERT INTO tasks
               (reg_date, reg_time, project, category, content, priority, due_date, status, memo,
                created_at, completed_at, recurring_id)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
            (reg_date, reg_time, project, category, content, priority, due_date, status, memo,
             now, completed_at, recurring_id),
        )
        self.conn.commit()
        return cur.lastrowid

    def get_task(self, task_id):
        return self.conn.execute(
            """SELECT id, reg_date, reg_time, project, category, content, priority, due_date, status, memo
               FROM tasks WHERE id=?""",
            (task_id,),
        ).fetchone()

    def get_task_full(self, task_id):
        """undo용: created_at/completed_at/recurring_id을 포함한 모든 컬럼을 반환."""
        return self.conn.execute(
            """SELECT id, reg_date, reg_time, project, category, content, priority, due_date, status, memo,
                      created_at, completed_at, recurring_id
               FROM tasks WHERE id=?""",
            (task_id,),
        ).fetchone()

    def restore_task(self, row):
        """undo로 삭제를 되돌릴 때, 같은 id/생성시각으로 그대로 복원한다."""
        if not row:
            return
        self.conn.execute(
            """INSERT INTO tasks
               (id, reg_date, reg_time, project, category, content, priority, due_date, status, memo,
                created_at, completed_at, recurring_id)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            row,
        )
        self.conn.commit()

    def update_task(self, task_id, reg_date, reg_time, project, category, content, priority, due_date, status, memo=None):
        completed_at = datetime.datetime.now().isoformat(timespec="seconds") if status == "완료" else None
        self.conn.execute(
            """UPDATE tasks SET reg_date=?, reg_time=?, project=?, category=?, content=?, priority=?,
               due_date=?, status=?, memo=?, completed_at=? WHERE id=?""",
            (reg_date, reg_time, project, category, content, priority, due_date, status, memo, completed_at, task_id),
        )
        self.conn.commit()

    def set_task_pinned(self, task_id, pinned):
        """pinned=1: 사용자가 직접 지정한 날짜라 자동 이월이 건드리지 않음."""
        self.conn.execute(
            "UPDATE tasks SET pinned=? WHERE id=?", (1 if pinned else 0, task_id)
        )
        self.conn.commit()

    def set_task_status(self, task_id, status):
        completed_at = datetime.datetime.now().isoformat(timespec="seconds") if status == "완료" else None
        self.conn.execute(
            "UPDATE tasks SET status=?, completed_at=? WHERE id=?", (status, completed_at, task_id)
        )
        self.conn.commit()

    def delete_task(self, task_id):
        self.conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        self.conn.commit()

    def carry_over_tasks(self, task_ids, to_date, today_iso=None):
        """선택한 task_id들 중 미완료(진행중/보류) 항목만 등록일을 to_date로 옮긴다.

        과거 날짜로 옮기는 경우에는 pinned=1로 표시해서 자동 이월이 다시 오늘로 끌어오지
        않도록 한다(사용자가 일부러 그 날짜에 둔 것이므로). 오늘 이후로 옮기면 pinned를 풀어
        평소처럼 자동 이월 대상이 되게 한다."""
        if not task_ids:
            return 0
        if today_iso is None:
            today_iso = datetime.date.today().isoformat()
        pinned = 1 if to_date < today_iso else 0
        placeholders = ",".join("?" for _ in task_ids)
        cur = self.conn.execute(
            f"UPDATE tasks SET reg_date=?, pinned=? WHERE id IN ({placeholders}) AND status != '완료'",
            [to_date, pinned, *task_ids],
        )
        self.conn.commit()
        return cur.rowcount

    def get_tasks(self, reg_date=None, date_from=None, date_to=None, project=None, category=None,
                  status=None, keyword=None, due_date=None):
        q = """SELECT id, reg_date, reg_time, project, category, content, priority, due_date, status, memo
               FROM tasks WHERE 1=1"""
        params = []
        if reg_date:
            q += " AND reg_date=?"
            params.append(reg_date)
        if due_date:
            q += " AND due_date=?"
            params.append(due_date)
        if date_from:
            q += " AND reg_date>=?"
            params.append(date_from)
        if date_to:
            q += " AND reg_date<=?"
            params.append(date_to)
        if project and project != "전체":
            q += " AND project=?"
            params.append(project)
        if category and category != "전체":
            q += " AND category=?"
            params.append(category)
        if status and status != "전체":
            q += " AND status=?"
            params.append(status)
        if keyword:
            q += " AND content LIKE ?"
            params.append(f"%{keyword}%")
        if reg_date:
            # 특정 하루를 조회할 때만 수동 순서(위/아래 이동)를 우선 적용한다.
            q += """ ORDER BY
                CASE WHEN manual_order IS NULL THEN 1 ELSE 0 END, manual_order,
                CASE WHEN project IS NULL OR project='' THEN 1 ELSE 0 END, project,
                CASE WHEN category IS NULL OR category='' THEN 1 ELSE 0 END, category,
                reg_date DESC, reg_time ASC
            """
        else:
            q += """ ORDER BY
                CASE WHEN project IS NULL OR project='' THEN 1 ELSE 0 END, project,
                CASE WHEN category IS NULL OR category='' THEN 1 ELSE 0 END, category,
                reg_date DESC, reg_time ASC
            """
        return self.conn.execute(q, params).fetchall()

    def get_tasks_completed_between(self, date_from, date_to, project=None, exclude_project=None):
        q = """SELECT id, project, category, content, priority, due_date, completed_at
               FROM tasks WHERE status='완료' AND substr(completed_at,1,10) BETWEEN ? AND ?"""
        params = [date_from, date_to]
        if project and project != "전체":
            q += " AND project=?"
            params.append(project)
        if exclude_project:
            q += " AND (project IS NULL OR project != ?)"
            params.append(exclude_project)
        q += " ORDER BY completed_at ASC"
        return self.conn.execute(q, params).fetchall()

    def get_categories(self, project=None):
        """업무종류 목록. project를 지정하면 해당 프로젝트에서 실제 사용된 업무종류만 반환(연계 입력용)."""
        if project:
            rows = self.conn.execute(
                """SELECT DISTINCT category FROM tasks
                   WHERE project=? AND category IS NOT NULL AND category<>'' ORDER BY category""",
                (project,),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT DISTINCT category FROM tasks WHERE category IS NOT NULL AND category<>'' ORDER BY category"
            ).fetchall()
        return [r[0] for r in rows]

    def get_task_ids_with_category(self, category):
        return [r[0] for r in self.conn.execute(
            "SELECT id FROM tasks WHERE category=?", (category,)
        ).fetchall()]

    def get_daily_recurring_ids_with_category(self, category):
        return [r[0] for r in self.conn.execute(
            "SELECT id FROM daily_recurring WHERE category=?", (category,)
        ).fetchall()]

    def set_tasks_category(self, task_ids, category):
        """업무종류 이름변경/삭제(비우기)에 사용. category=None이면 비운다."""
        if not task_ids:
            return
        placeholders = ",".join("?" for _ in task_ids)
        self.conn.execute(f"UPDATE tasks SET category=? WHERE id IN ({placeholders})", [category, *task_ids])
        self.conn.commit()

    def set_daily_recurring_category(self, rec_ids, category):
        if not rec_ids:
            return
        placeholders = ",".join("?" for _ in rec_ids)
        self.conn.execute(
            f"UPDATE daily_recurring SET category=? WHERE id IN ({placeholders})", [category, *rec_ids]
        )
        self.conn.commit()

    def get_pending_counts_for_month(self, year, month):
        """해당 월에 대해, 마감일(없으면 등록일) 기준으로 미완료 항목 개수를 날짜별로 집계
        (루틴 프로젝트 항목은 반복 업무일 뿐이라 달력 배지 집계에서 제외한다)"""
        start = f"{year:04d}-{month:02d}-01"
        last_day = calendar.monthrange(year, month)[1]
        end = f"{year:04d}-{month:02d}-{last_day:02d}"
        q = """
            SELECT COALESCE(due_date, reg_date) AS d, COUNT(*)
            FROM tasks
            WHERE status != '완료' AND COALESCE(due_date, reg_date) BETWEEN ? AND ?
              AND (project IS NULL OR project != ?)
            GROUP BY d
        """
        rows = self.conn.execute(q, (start, end, ROUTINE_PROJECT)).fetchall()
        return {r[0]: r[1] for r in rows}

    # ---- schedules (달력 주요 일정) ----
    def add_schedule(self, sched_date, content):
        self.conn.execute(
            "INSERT INTO schedules (sched_date, content, created_at) VALUES (?,?,?)",
            (sched_date, content, datetime.datetime.now().isoformat(timespec="seconds")),
        )
        self.conn.commit()

    def update_schedule(self, schedule_id, content):
        self.conn.execute("UPDATE schedules SET content=? WHERE id=?", (content, schedule_id))
        self.conn.commit()

    def delete_schedule(self, schedule_id):
        self.conn.execute("DELETE FROM schedules WHERE id=?", (schedule_id,))
        self.conn.commit()

    def get_schedules(self, sched_date=None):
        if sched_date:
            return self.conn.execute(
                "SELECT id, sched_date, content, created_at FROM schedules WHERE sched_date=? ORDER BY created_at",
                (sched_date,),
            ).fetchall()
        return self.conn.execute(
            "SELECT id, sched_date, content, created_at FROM schedules ORDER BY sched_date, created_at"
        ).fetchall()

    def get_schedule_dates_for_month(self, year, month):
        start = f"{year:04d}-{month:02d}-01"
        last_day = calendar.monthrange(year, month)[1]
        end = f"{year:04d}-{month:02d}-{last_day:02d}"
        rows = self.conn.execute(
            "SELECT DISTINCT sched_date FROM schedules WHERE sched_date BETWEEN ? AND ?", (start, end)
        ).fetchall()
        return {r[0] for r in rows}

    # ---- daily_recurring (매일 해야할 일) ----
    def get_daily_recurring(self, active_only=False):
        q = "SELECT id, project, category, content, priority, active FROM daily_recurring"
        if active_only:
            q += " WHERE active=1"
        q += " ORDER BY id"
        return self.conn.execute(q).fetchall()

    def add_daily_recurring(self, project, category, content, priority):
        self.conn.execute(
            """INSERT INTO daily_recurring (project, category, content, priority, active, created_at)
               VALUES (?,?,?,?,1,?)""",
            (project, category, content, priority, datetime.datetime.now().isoformat(timespec="seconds")),
        )
        self.conn.commit()

    def update_daily_recurring(self, rec_id, project, category, content, priority):
        self.conn.execute(
            "UPDATE daily_recurring SET project=?, category=?, content=?, priority=? WHERE id=?",
            (project, category, content, priority, rec_id),
        )
        self.conn.commit()

    def set_daily_recurring_active(self, rec_id, active):
        self.conn.execute("UPDATE daily_recurring SET active=? WHERE id=?", (1 if active else 0, rec_id))
        self.conn.commit()

    def delete_daily_recurring(self, rec_id):
        self.conn.execute("DELETE FROM daily_recurring WHERE id=?", (rec_id,))
        self.conn.commit()

    def apply_daily_recurring(self, date_iso):
        """활성 상태인 반복 업무 템플릿을 해당 날짜에 적용한다. 이미 그 날짜에 항목이 있으면
        아무 것도 하지 않는다(중복 방지). 그렇지 않을 때: 이전 날짜에 그 템플릿의 미완료
        (진행중/보류) 항목이 남아있으면 새로 만들지 않고 그 항목을 이 날짜로 그대로 이월하고,
        없으면(=이전 항목을 완료했거나 최초 적용) 새 항목을 만든다. 이렇게 해야 완료하지 않은
        항목이 날짜마다 중복으로 쌓이지 않고 하나만 계속 이어진다."""
        templates = self.get_daily_recurring(active_only=True)
        for rec_id, project, category, content, priority, active in templates:
            exists = self.conn.execute(
                "SELECT 1 FROM tasks WHERE recurring_id=? AND reg_date=?", (rec_id, date_iso)
            ).fetchone()
            if exists:
                continue
            # 이 날짜보다 같거나 이후 날짜에 이미 이 반복업무 항목이 있으면(이미 다음날로 이월/생성됨)
            # 과거 날짜를 다시 들여다볼 때 중복으로 재생성하지 않는다.
            already_ahead = self.conn.execute(
                "SELECT 1 FROM tasks WHERE recurring_id=? AND reg_date >= ? LIMIT 1", (rec_id, date_iso)
            ).fetchone()
            if already_ahead:
                continue
            leftover = self.conn.execute(
                """SELECT id FROM tasks WHERE recurring_id=? AND status != '완료' AND reg_date < ?
                   ORDER BY reg_date DESC LIMIT 1""",
                (rec_id, date_iso),
            ).fetchone()
            if leftover:
                self.conn.execute("UPDATE tasks SET reg_date=? WHERE id=?", (date_iso, leftover[0]))
                self.conn.commit()
            else:
                self.add_task(
                    date_iso, datetime.datetime.now().strftime("%H:%M"),
                    project, category, content, priority, None, "진행중", recurring_id=rec_id,
                )

    def move_task(self, task_id, direction):
        """'오늘 업무' 목록에서 항목을 한 칸 위/아래로 옮긴다(같은 등록일 항목 안에서만 순서가 바뀜).
        direction: 'up' 또는 'down'. 성공적으로 옮겼으면 True, 이미 맨 위/아래라 옮길 수 없으면 False."""
        row = self.conn.execute("SELECT reg_date FROM tasks WHERE id=?", (task_id,)).fetchone()
        if not row:
            return False
        reg_date = row[0]
        ordered = self.get_tasks(reg_date=reg_date)
        ids = [r[0] for r in ordered]
        if task_id not in ids:
            return False
        # 이 날짜의 항목 중 아직 수동 순서가 없는 것이 있으면, 지금 보이는 순서 그대로 기준값을 매겨둔다.
        need_init = self.conn.execute(
            "SELECT COUNT(*) FROM tasks WHERE reg_date=? AND manual_order IS NULL", (reg_date,)
        ).fetchone()[0]
        if need_init:
            for i, tid in enumerate(ids):
                self.conn.execute("UPDATE tasks SET manual_order=? WHERE id=?", (i * 10, tid))
        idx = ids.index(task_id)
        swap_idx = idx - 1 if direction == "up" else idx + 1
        if swap_idx < 0 or swap_idx >= len(ids):
            self.conn.commit()
            return False
        other_id = ids[swap_idx]
        a = self.conn.execute("SELECT manual_order FROM tasks WHERE id=?", (task_id,)).fetchone()[0]
        b = self.conn.execute("SELECT manual_order FROM tasks WHERE id=?", (other_id,)).fetchone()[0]
        self.conn.execute("UPDATE tasks SET manual_order=? WHERE id=?", (b, task_id))
        self.conn.execute("UPDATE tasks SET manual_order=? WHERE id=?", (a, other_id))
        self.conn.commit()
        return True

    def carry_forward_unfinished_tasks(self, today_iso):
        """지난 날짜에 남아있는 미완료(진행중/보류) 일반 업무를 '오늘'로 끌어온다.

        중요: 인자는 반드시 실제 오늘 날짜여야 한다. 예전에는 '보고 있는 날짜'를 넘겼는데,
        그러면 달력에서 미래 날짜를 한 번 열어보는 것만으로 미완료 항목 전체가 그 날짜로
        쓸려가 버리고(그 뒤로는 오늘보다 미래라 되돌아오지도 않음), 이월/되돌리기/달력 숫자가
        전부 어긋나는 심각한 버그가 있었다.

        마감일이 있는 항목은 마감일을 넘겨서까지 밀지 않고 마감일에 고정한다."""
        # pinned=1인 항목은 사용자가 그 날짜를 직접 지정한 것이므로 절대 옮기지 않는다.
        # 1) 마감일이 없거나 아직 마감 전인 항목 -> 오늘로 이월
        self.conn.execute(
            """UPDATE tasks SET reg_date=?
               WHERE recurring_id IS NULL AND status IN ('진행중','보류') AND reg_date < ?
                 AND COALESCE(pinned,0)=0
                 AND (due_date IS NULL OR due_date='' OR due_date >= ?)""",
            (today_iso, today_iso, today_iso),
        )
        # 2) 마감일이 이미 지난 항목 -> 마감일에 고정 (마감일보다 뒤로는 밀지 않는다)
        self.conn.execute(
            """UPDATE tasks SET reg_date=due_date
               WHERE recurring_id IS NULL AND status IN ('진행중','보류') AND reg_date < ?
                 AND COALESCE(pinned,0)=0
                 AND due_date IS NOT NULL AND due_date<>'' AND due_date < ?
                 AND reg_date < due_date""",
            (today_iso, today_iso),
        )
        self.conn.commit()

    def preview_future_tasks(self, today_iso):
        """오늘보다 뒤쪽 날짜에 있는 미완료 일반 업무 목록(복구 대상 후보)을 날짜별로 세어 돌려준다."""
        rows = self.conn.execute(
            """SELECT reg_date, COUNT(*) FROM tasks
               WHERE recurring_id IS NULL AND status IN ('진행중','보류') AND reg_date > ?
               GROUP BY reg_date ORDER BY reg_date""",
            (today_iso,),
        ).fetchall()
        return [{"date": r[0], "count": r[1]} for r in rows]

    def preview_moved_tasks(self, limit=300):
        """등록일이 '처음 만든 날짜'와 달라진 미완료 항목 목록.
        이월 버그로 날짜가 밀려버린 항목을 찾아내는 용도다(정상 자동 이월된 항목도 포함될 수 있어
        사용자가 눈으로 보고 고르도록 목록 그대로 돌려준다)."""
        rows = self.conn.execute(
            """SELECT id, reg_date, substr(created_at,1,10), content, project, status
               FROM tasks
               WHERE recurring_id IS NULL AND status IN ('진행중','보류')
                 AND created_at IS NOT NULL AND substr(created_at,1,10) <> reg_date
               ORDER BY substr(created_at,1,10), id LIMIT ?""",
            (limit,),
        ).fetchall()
        return [
            {"id": str(r[0]), "regDate": r[1], "createdDate": r[2],
             "content": r[3], "project": r[4] or "", "status": r[5]}
            for r in rows
        ]

    def restore_to_created_dates(self, ids=None):
        """항목을 '처음 만든 날짜'로 되돌린다.
        되돌린 뒤 자동 이월이 다시 오늘로 끌어가지 않도록 pinned=1로 고정한다."""
        q = """SELECT id, reg_date, COALESCE(pinned,0), substr(created_at,1,10) FROM tasks
               WHERE recurring_id IS NULL AND status IN ('진행중','보류')
                 AND created_at IS NOT NULL AND substr(created_at,1,10) <> reg_date"""
        params = []
        if ids:
            ph = ",".join("?" for _ in ids)
            q += f" AND id IN ({ph})"
            params = [int(i) for i in ids]
        rows = self.conn.execute(q, params).fetchall()
        prev = []
        for task_id, reg_date, pinned, created_day in rows:
            prev.append({"id": str(task_id), "date": reg_date, "pinned": pinned})
            self.conn.execute(
                "UPDATE tasks SET reg_date=?, pinned=1 WHERE id=?", (created_day, task_id)
            )
        self.conn.commit()
        return prev

    def pull_future_tasks_to_today(self, today_iso, from_date=None):
        """미래 날짜에 있는 미완료 일반 업무를 오늘로 되돌린다.
        from_date를 주면 그 날짜의 항목만 옮긴다(이월 버그로 한 날짜에 몰린 경우에 사용).
        되돌리기(Ctrl+Z)용으로 옮기기 전 상태를 함께 반환한다."""
        q = """SELECT id, reg_date, COALESCE(pinned,0) FROM tasks
               WHERE recurring_id IS NULL AND status IN ('진행중','보류') AND reg_date > ?"""
        params = [today_iso]
        if from_date:
            q += " AND reg_date=?"
            params.append(from_date)
        rows = self.conn.execute(q, params).fetchall()
        prev = [{"id": str(r[0]), "date": r[1], "pinned": r[2]} for r in rows]
        for task_id, _, _ in rows:
            self.conn.execute("UPDATE tasks SET reg_date=?, pinned=0 WHERE id=?", (today_iso, task_id))
        self.conn.commit()
        return prev

    def restore_task_dates(self, prev):
        """복구 기능(pull_future_tasks_to_today / restore_to_created_dates)을 그대로 되돌린다.
        날짜뿐 아니라 고정(pinned) 상태까지 원래대로 복원한다."""
        for item in prev or []:
            self.conn.execute(
                "UPDATE tasks SET reg_date=?, pinned=? WHERE id=?",
                (item["date"], int(item.get("pinned") or 0), int(item["id"])),
            )
        self.conn.commit()

    # ---- holidays (사용자 등록 휴일: 추가 공휴일 또는 개인 연차) ----
    def add_holiday(self, hdate, name, leave_type="custom"):
        try:
            self.conn.execute(
                "INSERT INTO holidays (hdate, name, leave_type, created_at) VALUES (?,?,?,?)",
                (hdate, name, leave_type, datetime.datetime.now().isoformat(timespec="seconds")),
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def delete_holiday(self, holiday_id):
        self.conn.execute("DELETE FROM holidays WHERE id=?", (holiday_id,))
        self.conn.commit()

    def get_all_holidays(self):
        return self.conn.execute(
            "SELECT id, hdate, name, leave_type FROM holidays ORDER BY hdate"
        ).fetchall()

    def get_holiday_by_date(self, hdate):
        return self.conn.execute(
            "SELECT id, hdate, name, leave_type FROM holidays WHERE hdate=?", (hdate,)
        ).fetchone()

    def get_holiday_dates_for_month(self, year, month):
        """사용자가 직접 등록한 날짜만 반환 (이름, 유형). 공휴일 자동 계산은 get_kr_public_holidays 참고."""
        start = f"{year:04d}-{month:02d}-01"
        last_day = calendar.monthrange(year, month)[1]
        end = f"{year:04d}-{month:02d}-{last_day:02d}"
        rows = self.conn.execute(
            "SELECT hdate, name, leave_type FROM holidays WHERE hdate BETWEEN ? AND ?", (start, end)
        ).fetchall()
        return {r[0]: (r[1], r[2]) for r in rows}

    # ---- 업무종류별 진행률 (대시보드 "업무종류별 진행률" 카드용) ----
    def get_category_stats(self, project):
        rows = self.conn.execute(
            """SELECT category, COUNT(*), SUM(CASE WHEN status='완료' THEN 1 ELSE 0 END)
               FROM tasks WHERE project=? AND category IS NOT NULL AND category<>''
               GROUP BY category ORDER BY category""",
            (project,),
        ).fetchall()
        return [{"name": r[0], "total": r[1], "done": r[2]} for r in rows]


# ---------------------------------------------------------------------------
# pywebview API 브리지 - JS 대시보드(web/dashboard.html)에서 pywebview.api.xxx()로 호출한다.
# 여기서 만드는 dict/list는 그대로 JSON으로 직렬화되어 프론트엔드에 전달된다.
# task의 id는 JS 쪽에서 항상 문자열로 다루므로(예: data-id 속성) 여기서도 문자열로 변환해 내려준다.
# ---------------------------------------------------------------------------

def _task_row_to_dict(row):
    # row: (id, reg_date, reg_time, project, category, content, priority, due_date, status, memo)
    return {
        "id": str(row[0]),
        "date": row[1],
        "time": row[2],
        "project": row[3] or "",
        "category": row[4] or "",
        "content": row[5],
        "priority": row[6],
        "due": row[7],
        "status": row[8],
    }


class Api:
    # 중요: 이 클래스의 인스턴스 속성은 반드시 밑줄(_)로 시작해야 한다.
    # pywebview가 JS API를 만들 때 인스턴스의 속성을 재귀적으로 훑는데, 밑줄로 시작하지 않는
    # 속성(예: self.db, self.window)이 있으면 그 안의 sqlite3.Connection이나 특히 pywebview
    # Window(내부에 WinForms 네이티브 컨트롤을 순환 참조로 물고 있음)까지 파고들다가
    # RecursionError(무한 재귀)로 API 생성 자체가 멈춰버린다. 실제로 이 문제로 앱이 먹통이 됐었다.
    def __init__(self):
        self._db = DB()
        for name in DEFAULT_PROJECTS:
            self._db.add_project(name)
        self._window = None  # webview.start() 이후 main()에서 채워짐 (파일 저장 대화상자용)

    # ---- 공통 ----
    def get_app_info(self):
        return {"version": APP_VERSION, "dbPath": DB_PATH}

    def get_projects(self):
        return self._db.get_projects()

    def get_categories(self, project=None):
        return self._db.get_categories(project=project or None)

    def _ensure_project_registered(self, name):
        name = (name or "").strip()
        if name:
            self._db.add_project(name)

    # ---- 오늘 업무: 항목 CRUD ----
    def get_tasks_for_date(self, date):
        today = datetime.date.today().isoformat()
        weekday = datetime.date.fromisoformat(date).weekday()
        # 미래 날짜를 열어볼 때는 절대로 데이터를 옮기지 않는다.
        # (예전에는 여기서 '보고 있는 날짜'로 이월해버려서 미래 날짜를 한 번 보기만 해도
        #  미완료 항목 전체가 그 날짜로 쓸려가는 심각한 버그가 있었다)
        if date <= today:
            if weekday < 5:
                self._db.apply_daily_recurring(date)
            self._db.carry_forward_unfinished_tasks(today)
        return [_task_row_to_dict(r) for r in self._db.get_tasks(reg_date=date)]

    # ---- 이월 버그 복구 (설정 탭) ----
    def preview_future_tasks(self):
        today = datetime.date.today().isoformat()
        return {"today": today, "groups": self._db.preview_future_tasks(today)}

    def pull_future_tasks_to_today(self, from_date=None):
        today = datetime.date.today().isoformat()
        prev = self._db.pull_future_tasks_to_today(today, from_date or None)
        return {"count": len(prev), "prev": prev}

    def preview_moved_tasks(self):
        return self._db.preview_moved_tasks()

    def restore_to_created_dates(self, ids=None):
        prev = self._db.restore_to_created_dates(ids or None)
        return {"count": len(prev), "prev": prev}

    def restore_task_dates(self, prev):
        self._db.restore_task_dates(prev)

    def get_task(self, task_id):
        row = self._db.get_task(int(task_id))
        return _task_row_to_dict(row) if row else None

    def add_task(self, payload):
        project = (payload.get("project") or "").strip()
        category = (payload.get("category") or "").strip()
        content = (payload.get("content") or "").strip()
        if not content:
            return {"ok": False, "error": "content_required"}
        priority = payload.get("priority") or "중"
        due = payload.get("due") or None
        status = payload.get("status") or "진행중"
        time_input = (payload.get("time") or "").strip()
        time_str = time_input or datetime.datetime.now().strftime("%H:%M")
        self._ensure_project_registered(project)
        reg_date = payload["date"]
        new_id = self._db.add_task(reg_date, time_str, project, category, content, priority, due, status)
        # 지난 날짜에 직접 만든 미완료 항목은 사용자가 그 날짜를 의도한 것이므로 고정한다.
        # (고정하지 않으면 자동 이월이 곧바로 오늘로 끌어와 버린다)
        if reg_date < datetime.date.today().isoformat() and status != "완료":
            self._db.set_task_pinned(new_id, True)
        return {"ok": True, "task": _task_row_to_dict(self._db.get_task(new_id))}

    def update_task(self, task_id, payload):
        task_id = int(task_id)
        old = self._db.get_task(task_id)
        if not old:
            return {"ok": False, "error": "not_found"}
        content = (payload.get("content") or "").strip()
        if not content:
            return {"ok": False, "error": "content_required"}
        project = (payload.get("project") or "").strip()
        category = (payload.get("category") or "").strip()
        priority = payload.get("priority") or "중"
        due = payload.get("due") or None
        status = payload.get("status") or "진행중"
        time_input = (payload.get("time") or "").strip()
        time_str = time_input or old[2]  # 비워두면 원래 시간 유지
        self._ensure_project_registered(project)
        self._db.update_task(task_id, payload["date"], time_str, project, category, content, priority, due, status)
        return {"ok": True, "task": _task_row_to_dict(self._db.get_task(task_id)), "prev": list(old)}

    def undo_update_task(self, prev):
        # prev: [id, reg_date, reg_time, project, category, content, priority, due_date, status, memo]
        self._db.update_task(prev[0], *prev[1:9])

    def delete_tasks(self, ids):
        rows = []
        for tid in ids:
            full = self._db.get_task_full(int(tid))
            if full:
                rows.append(list(full))
                self._db.delete_task(int(tid))
        return rows

    def restore_tasks(self, rows):
        for row in rows:
            self._db.restore_task(tuple(row))

    def set_status(self, ids, status):
        prev = {}
        for tid in ids:
            row = self._db.get_task(int(tid))
            if row:
                prev[str(tid)] = row[8]
                self._db.set_task_status(int(tid), status)
        return prev

    def undo_set_status(self, prev_map):
        for tid, status in prev_map.items():
            self._db.set_task_status(int(tid), status)

    def carry_over(self, ids, to_date):
        moved = self._db.carry_over_tasks([int(x) for x in ids], to_date)
        return {"moved": moved}

    def move_task(self, task_id, direction):
        return {"ok": self._db.move_task(int(task_id), direction)}

    # ---- 미니 달력 ----
    def get_calendar_month(self, year, month):
        counts = self._db.get_pending_counts_for_month(year, month)
        sched_dates = list(self._db.get_schedule_dates_for_month(year, month))
        custom = self._db.get_holiday_dates_for_month(year, month)
        public = get_kr_public_holidays(year)
        if month == 12:
            public.update(get_kr_public_holidays(year + 1))
        if month == 1:
            public.update(get_kr_public_holidays(year - 1))
        return {
            "counts": counts,
            "scheduleDates": sched_dates,
            "customHolidays": {d: {"name": v[0], "type": v[1]} for d, v in custom.items()},
            "publicHolidays": public,
        }

    def toggle_leave(self, date):
        row = self._db.get_holiday_by_date(date)
        if row and row[3] == "annual_leave":
            self._db.delete_holiday(row[0])
            return {"isLeave": False}
        if row:
            return {"isLeave": False, "error": "occupied"}
        self._db.add_holiday(date, "연차", "annual_leave")
        return {"isLeave": True}

    # ---- 주요 일정 ----
    def get_schedules_for_date(self, date):
        return [{"id": str(r[0]), "content": r[2]} for r in self._db.get_schedules(sched_date=date)]

    def add_schedule(self, date, content):
        self._db.add_schedule(date, content)
        return self.get_schedules_for_date(date)

    def update_schedule(self, schedule_id, content):
        self._db.update_schedule(int(schedule_id), content)

    def delete_schedule(self, schedule_id):
        self._db.delete_schedule(int(schedule_id))

    # ---- 마감일 항목 ----
    def get_due_items(self, date):
        return [_task_row_to_dict(r) for r in self._db.get_tasks(due_date=date)]

    # ---- 업무종류별 진행률 ----
    def get_category_stats(self, project):
        return self._db.get_category_stats(project)

    # ---- 전체 조회/관리 ----
    def search_tasks(self, filters):
        rows = self._db.get_tasks(
            date_from=filters.get("from") or None,
            date_to=filters.get("to") or None,
            project=filters.get("project") or None,
            category=filters.get("category") or None,
            status=filters.get("status") or None,
            keyword=filters.get("keyword") or None,
        )
        return [_task_row_to_dict(r) for r in rows]

    # ---- 주간 리포트 ----
    def get_report_data(self, week_start, week_end, project_filter):
        project_filter = project_filter if project_filter and project_filter != "전체" else None
        completed = self._db.get_tasks_completed_between(
            week_start, week_end, project=project_filter, exclude_project=ROUTINE_PROJECT
        )
        completed_out = [
            {"project": r[1] or UNASSIGNED, "category": r[2] or "", "content": r[3], "completedAt": r[6]}
            for r in completed
        ]
        all_tasks = self._db.get_tasks(project=project_filter)
        ongoing_out = [
            _task_row_to_dict(r) for r in all_tasks
            if r[8] in ("진행중", "보류") and (r[3] or "") != ROUTINE_PROJECT
        ]
        return {"completed": completed_out, "ongoing": ongoing_out}

    # ---- 파일 내보내기 (실제 저장 대화상자 사용) ----
    def _pick_save_path(self, default_name, file_types):
        if not self._window:
            return None
        result = self._window.create_file_dialog(
            webview.SAVE_DIALOG, save_filename=default_name, file_types=file_types
        )
        if not result:
            return None
        return result[0] if isinstance(result, (list, tuple)) else result

    def export_text_file(self, text, default_name):
        path = self._pick_save_path(default_name, ("텍스트 파일 (*.txt)",))
        if not path:
            return {"ok": False, "cancelled": True}
        if not path.lower().endswith(".txt"):
            path += ".txt"
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return {"ok": True, "path": path}

    def export_excel_file(self, headers, rows, default_name):
        try:
            from openpyxl import Workbook
        except ImportError:
            return {"ok": False, "error": "openpyxl_missing"}
        path = self._pick_save_path(default_name, ("Excel 파일 (*.xlsx)",))
        if not path:
            return {"ok": False, "cancelled": True}
        if not path.lower().endswith(".xlsx"):
            path += ".xlsx"
        wb = Workbook()
        ws = wb.active
        ws.title = "내보내기"
        ws.append(headers)
        for row in rows:
            ws.append(row)
        for col_cells in ws.columns:
            length = max((len(str(c.value)) if c.value else 0) for c in col_cells)
            ws.column_dimensions[col_cells[0].column_letter].width = min(max(length + 2, 10), 60)
        wb.save(path)
        return {"ok": True, "path": path}

    def export_pdf_file(self, *_args, **_kwargs):
        return {"ok": False, "error": "not_implemented"}

    def export_ppt_file(self, *_args, **_kwargs):
        return {"ok": False, "error": "not_implemented"}

    # ---- 설정 > 프로젝트 관리 ----
    def add_project(self, name):
        return self._db.add_project(name)

    def rename_project(self, old_name, new_name):
        new_name = (new_name or "").strip()
        if not new_name or new_name == old_name:
            return {"ok": False}
        merging = new_name in self._db.get_projects()
        task_ids = self._db.get_task_ids_with_project(old_name)
        rec_ids = self._db.get_daily_recurring_ids_with_project(old_name)
        self._db.set_tasks_project(task_ids, new_name)
        self._db.set_daily_recurring_project(rec_ids, new_name)
        self._db.delete_project(old_name)
        self._db.add_project(new_name)
        return {"ok": True, "taskIds": task_ids, "recIds": rec_ids, "merging": merging}

    def undo_rename_project(self, task_ids, rec_ids, old_name, new_name, merging):
        self._db.set_tasks_project(task_ids, old_name)
        self._db.set_daily_recurring_project(rec_ids, old_name)
        self._db.add_project(old_name)
        if not merging:
            self._db.delete_project(new_name)

    def delete_project(self, name):
        self._db.delete_project(name)

    # ---- 설정 > 업무종류 관리 ----
    def rename_category(self, old_name, new_name):
        new_name = (new_name or "").strip()
        if not new_name or new_name == old_name:
            return {"ok": False}
        task_ids = self._db.get_task_ids_with_category(old_name)
        rec_ids = self._db.get_daily_recurring_ids_with_category(old_name)
        self._db.set_tasks_category(task_ids, new_name)
        self._db.set_daily_recurring_category(rec_ids, new_name)
        return {"ok": True, "taskIds": task_ids, "recIds": rec_ids}

    def delete_category(self, name):
        task_ids = self._db.get_task_ids_with_category(name)
        rec_ids = self._db.get_daily_recurring_ids_with_category(name)
        self._db.set_tasks_category(task_ids, None)
        self._db.set_daily_recurring_category(rec_ids, None)
        return {"ok": True, "taskIds": task_ids, "recIds": rec_ids}

    def undo_category_change(self, task_ids, rec_ids, name):
        self._db.set_tasks_category(task_ids, name)
        self._db.set_daily_recurring_category(rec_ids, name)

    # ---- 설정 > 매일 해야할 일 관리 ----
    def get_daily_recurring(self):
        rows = self._db.get_daily_recurring()
        return [
            {"id": str(r[0]), "project": r[1] or "", "category": r[2] or "", "content": r[3],
             "priority": r[4], "active": bool(r[5])}
            for r in rows
        ]

    def add_daily_recurring(self, payload):
        project = (payload.get("project") or "").strip() or ROUTINE_PROJECT
        category = (payload.get("category") or "").strip() or None
        content = (payload.get("content") or "").strip()
        if not content:
            return {"ok": False}
        self._ensure_project_registered(project)
        self._db.add_daily_recurring(project, category, content, payload.get("priority") or "중")
        return {"ok": True}

    def update_daily_recurring(self, rec_id, payload):
        project = (payload.get("project") or "").strip() or ROUTINE_PROJECT
        category = (payload.get("category") or "").strip() or None
        content = (payload.get("content") or "").strip()
        if not content:
            return {"ok": False}
        self._ensure_project_registered(project)
        self._db.update_daily_recurring(int(rec_id), project, category, content, payload.get("priority") or "중")
        return {"ok": True}

    def toggle_daily_recurring_active(self, rec_id, active):
        self._db.set_daily_recurring_active(int(rec_id), active)

    def delete_daily_recurring(self, rec_id):
        self._db.delete_daily_recurring(int(rec_id))

    def apply_daily_recurring_now(self, date):
        self._db.apply_daily_recurring(date)

    # ---- 설정 > 휴일/연차 관리 ----
    def get_all_holidays(self):
        return [
            {"id": str(r[0]), "date": r[1], "name": r[2], "type": r[3]}
            for r in self._db.get_all_holidays()
        ]

    def add_holiday(self, date, name, leave_type):
        try:
            iso = parse_flexible_date(date)
        except ValueError:
            return {"ok": False, "error": "bad_date"}
        if not iso:
            return {"ok": False, "error": "empty_date"}
        ok = self._db.add_holiday(iso, name, leave_type)
        return {"ok": ok}

    def delete_holiday(self, holiday_id):
        self._db.delete_holiday(int(holiday_id))

    # ---- 설정 > 데이터 백업 ----
    def backup_data(self):
        if not os.path.exists(DB_PATH):
            return {"ok": False, "error": "no_data"}
        path = self._pick_save_path(
            f"work_manager_backup_{datetime.date.today().isoformat()}.db", ("DB 파일 (*.db)",)
        )
        if not path:
            return {"ok": False, "cancelled": True}
        if not path.lower().endswith(".db"):
            path += ".db"
        try:
            shutil.copy2(DB_PATH, path)
            return {"ok": True, "path": path}
        except OSError as e:
            return {"ok": False, "error": str(e)}


def main():
    api = Api()
    html_path = get_resource_path("web", "dashboard.html")
    window = webview.create_window(
        f"일일업무 & 할일 관리 (v{APP_VERSION})",
        html_path,
        js_api=api,
        width=1440,
        height=900,
        min_size=(1080, 700),
    )
    api._window = window
    webview.start()


if __name__ == "__main__":
    main()

