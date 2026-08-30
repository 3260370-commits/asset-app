# -*- coding: utf-8 -*-
"""
업무관리 프로그램 exe 빌드 스크립트 (v9 / v4.0.0)

setup_and_build.bat / build_exe.bat 이 최종적으로 호출하는 실제 빌드 스크립트다.

[왜 배치 파일에서 PyInstaller를 직접 부르지 않는가]
"빌드가 끝난 것처럼 보이는데 dist 폴더에 exe가 없다"는 문제가 반복적으로 보고됐다.
배치 파일에서 PyInstaller를 바로 호출하면 아래 상황을 구분할 수가 없다.

  1. 압축을 풀지 않고 zip 안에서 바로 실행한 경우
     -> 빌드는 윈도우 임시 폴더에서 일어나고, dist 폴더도 그 임시 폴더에 생겼다가 사라진다.
  2. Microsoft Store 의 python 껍데기(App Execution Alias)가 잡힌 경우
     -> where python 은 성공하는데 실제로는 아무 것도 실행되지 않고 스토어 창만 뜬다.
  3. 배치 파일 인코딩 문제로 --name "업무관리" 인자가 깨진 경우
     -> 이름이 깨진 exe가 만들어져서 "업무관리.exe"를 찾으면 없다.
  4. dist 폴더의 이전 exe가 실행 중이라 덮어쓰지 못하는 경우
     -> --noconfirm 이 없으면 PyInstaller가 y/N 을 물어보고 그대로 중단되기도 한다.
  5. 백신/보안 프로그램이 방금 만들어진 onefile exe를 즉시 격리/삭제한 경우
     -> PyInstaller는 성공했다고 끝나는데 파일만 사라진다.
  6. 네트워크 드라이브(\\\\server\\share 형태)에서 실행한 경우
     -> cd /d 가 실패해서 엉뚱한 폴더에서 빌드된다.

이 스크립트는 위 상황을 빌드 전에 검사하고, 빌드가 끝난 뒤에는 exe가 실제로
만들어졌는지까지 확인한 다음 결과 파일의 전체 경로를 출력한다.
모든 로그는 같은 폴더의 build_log.txt 에 저장된다.

직접 실행할 수도 있다.
    python build.py            (재빌드만)
    python build.py --setup    (필요한 패키지 설치 + 빌드)
    python build.py --onedir   (onefile 대신 폴더 형태로 빌드; 백신이 exe를 지울 때)
"""

import argparse
import os
import shutil
import subprocess
import sys
import time

APP_NAME_KR = "업무관리"          # 사용자에게 보여줄 최종 exe 이름
BUILD_NAME = "WorkManager"        # 인코딩 사고를 피하려고 빌드는 항상 ASCII 이름으로 한다
EXE_SUFFIX = ".exe" if os.name == "nt" else ""
HERE = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(HERE, "dist")
WORK_DIR = os.path.join(HERE, "build")
LOG_PATH = os.path.join(HERE, "build_log.txt")

_log_file = None


# ---------------------------------------------------------------------------
# 로그 출력 (콘솔 코드페이지가 한글을 못 찍어도 죽지 않도록 감싼다)
# ---------------------------------------------------------------------------

def log(msg=""):
    text = str(msg)
    try:
        print(text, flush=True)
    except UnicodeEncodeError:
        enc = sys.stdout.encoding or "ascii"
        print(text.encode(enc, "replace").decode(enc, "replace"), flush=True)
    if _log_file is not None:
        try:
            _log_file.write(text + "\n")
            _log_file.flush()
        except Exception:
            pass


_step = [0]


def head(title, step=False):
    if step:
        _step[0] += 1
        title = "%d. %s" % (_step[0], title)
    log("")
    log("=" * 62)
    log(" " + title)
    log("=" * 62)


def die(*lines):
    log("")
    log("-" * 62)
    log("[빌드 실패]")
    for line in lines:
        log(line)
    log("")
    log("자세한 로그는 아래 파일에 저장돼 있습니다. 해결이 안 되면 이 파일을 보내주세요.")
    log("  " + LOG_PATH)
    log("-" * 62)
    finish(1)


def finish(code):
    """배치 파일 없이 직접 더블클릭해서 실행한 경우에도 창이 바로 닫히지 않게 한다."""
    if _log_file is not None:
        try:
            _log_file.close()
        except Exception:
            pass
    if not os.environ.get("WM_BUILD_FROM_BAT"):
        try:
            input("\n엔터를 누르면 창이 닫힙니다...")
        except Exception:
            pass
    sys.exit(code)


# ---------------------------------------------------------------------------
# 1단계 : 빌드하기 전에 폴더/환경부터 확인한다
# ---------------------------------------------------------------------------

def check_layout():
    head("폴더와 실행 환경 확인", step=True)

    os.chdir(HERE)
    log("작업 폴더 : " + HERE)

    if HERE.startswith("\\\\"):
        die("네트워크 경로(\\\\서버\\공유폴더)에서는 빌드할 수 없습니다.",
            "이 폴더를 C:\\ 아래(예: C:\\work\\v9)로 복사한 뒤 다시 실행해 주세요.")

    lowered = HERE.lower()
    temp_root = (os.environ.get("TEMP") or os.environ.get("TMP") or "").lower()
    in_temp = bool(temp_root) and lowered.startswith(temp_root)
    zip_markers = ("\\temp1_", "\\temp2_", "\\rar$", "\\7zo", "\\appdata\\local\\temp\\")
    if in_temp or any(m in lowered for m in zip_markers):
        die("zip 압축을 풀지 않고 zip 안에서 바로 실행한 것으로 보입니다.",
            "지금 위치는 윈도우 임시 폴더입니다:",
            "  " + HERE,
            "",
            "이 상태로 빌드하면 dist 폴더도 임시 폴더에 만들어졌다가 사라지기 때문에",
            "\"dist 폴더에 exe가 없다\"가 됩니다.",
            "",
            "해결 방법: zip 파일에서 마우스 오른쪽 > \"압축 풀기\"로 C:\\work\\v9 같은",
            "일반 폴더에 완전히 푼 다음, 그 폴더 안의 배치 파일을 실행해 주세요.")

    missing = [f for f in ("main.py", "requirements.txt", os.path.join("web", "dashboard.html"))
               if not os.path.isfile(os.path.join(HERE, f))]
    if missing:
        die("이 폴더에 꼭 있어야 하는 파일이 없습니다: " + ", ".join(missing),
            "",
            "zip을 풀 때 폴더 구조가 흐트러졌을 수 있습니다.",
            "main.py, build.py, requirements.txt, web\\dashboard.html 이 모두",
            "같은 폴더에 있어야 합니다. zip을 다시 풀어주세요.")
    log("필수 파일 확인 : main.py / web\\dashboard.html / requirements.txt 모두 있음")

    if "onedrive" in lowered:
        log("[주의] OneDrive 동기화 폴더에서 빌드하고 있습니다.")
        log("       동기화 때문에 빌드가 실패하면 C:\\work 같은 일반 폴더로 옮겨서 다시 해보세요.")

    try:
        free_gb = shutil.disk_usage(HERE).free / (1024 ** 3)
        log("남은 디스크 공간 : %.1f GB" % free_gb)
        if free_gb < 1.5:
            log("[주의] 디스크 여유 공간이 적습니다. 빌드에는 1GB 이상이 필요합니다.")
    except Exception:
        pass

    log("파이썬 : %s" % sys.executable)
    log("버전   : %s" % sys.version.split()[0])
    if sys.version_info < (3, 8):
        die("파이썬 3.8 이상이 필요합니다. 현재 버전: %s" % sys.version.split()[0])
    if "windowsapps" in sys.executable.lower():
        die("Microsoft Store 용 파이썬 껍데기(App Execution Alias)가 실행됐습니다.",
            "이 상태로는 빌드가 되지 않습니다.",
            "",
            "https://www.python.org/downloads/ 에서 파이썬을 설치하면서",
            "\"Add Python to PATH\"를 체크해 주세요.")


# ---------------------------------------------------------------------------
# 2단계 : 패키지 설치 / 확인
# ---------------------------------------------------------------------------

def run_streaming(args, title):
    """자식 프로세스 출력을 화면과 로그에 그대로 흘려보내고 (종료코드, 출력전문)을 돌려준다."""
    shown = [a if len(a) < 60 else a[:57].replace("\n", " ") + "..." for a in args]
    log("")
    log("> " + " ".join(shown))
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    collected = []
    try:
        proc = subprocess.Popen(
            args, cwd=HERE, env=env,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            universal_newlines=True, encoding="utf-8", errors="replace",
        )
    except OSError as e:
        die("%s 를 실행하지 못했습니다: %s" % (title, e))
    for line in proc.stdout:
        line = line.rstrip("\r\n")
        collected.append(line)
        log(line)
    proc.wait()
    return proc.returncode, "\n".join(collected)


def pip_install():
    head("필요한 패키지 설치 (openpyxl, pyinstaller, pywebview, holidays)", step=True)
    log("인터넷 상황에 따라 1~2분 정도 걸릴 수 있습니다.")

    run_streaming([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], "pip 업그레이드")

    rc, out = run_streaming(
        [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], "패키지 설치")
    if rc != 0:
        hints = []
        low = out.lower()
        if "proxy" in low or "ssl" in low or "certificate" in low or "timed out" in low:
            hints += ["회사 네트워크(프록시/보안장비) 때문일 수 있습니다. 아래 명령을 대신 써보세요.",
                      "  python -m pip install -r requirements.txt --trusted-host pypi.org "
                      "--trusted-host files.pythonhosted.org"]
        if "permission" in low or "access is denied" in low or "winerror 5" in low:
            hints += ["권한 문제로 보입니다. 아래처럼 사용자 계정에만 설치해 보세요.",
                      "  python -m pip install -r requirements.txt --user"]
        die("패키지 설치에 실패했습니다. 위쪽 로그를 확인해 주세요.", *hints)


def check_packages():
    """빌드에 필요한 모듈이 실제로 import 되는지 확인하고, clr_loader 유무를 돌려준다."""
    head("설치된 패키지 확인", step=True)

    probe = (
        "import importlib, sys\n"
        "names = ['PyInstaller', 'webview', 'holidays', 'openpyxl']\n"
        "missing = []\n"
        "for n in names:\n"
        "    try:\n"
        "        m = importlib.import_module(n)\n"
        "        print('OK   %-12s %s' % (n, getattr(m, '__version__', '')))\n"
        "    except Exception as e:\n"
        "        missing.append(n)\n"
        "        print('FAIL %-12s %s' % (n, e))\n"
        "try:\n"
        "    importlib.import_module('clr_loader')\n"
        "    print('OK   clr_loader')\n"
        "except Exception:\n"
        "    print('NONE clr_loader')\n"
        "sys.exit(1 if missing else 0)\n"
    )
    rc, out = run_streaming([sys.executable, "-c", probe], "패키지 확인")
    if rc != 0:
        die("빌드에 필요한 패키지가 설치되어 있지 않습니다.",
            "처음 빌드하는 PC라면 build_exe.bat 대신 setup_and_build.bat 을 먼저 실행해 주세요.")

    # clr_loader(pythonnet)는 윈도우 pywebview에서만 쓰이고, 없을 수도 있다.
    # 예전 스크립트는 무조건 --collect-all clr_loader 를 넘겨서, 없는 PC에서는
    # 빌드 자체가 실패했다. 있을 때만 넘긴다.
    return "OK   clr_loader" in out


# ---------------------------------------------------------------------------
# 3단계 : 빌드
# ---------------------------------------------------------------------------

def clear_previous_outputs():
    """이전 결과물을 미리 지워본다. 여기서 막히면 exe가 실행 중이라는 뜻이다."""
    for name in (BUILD_NAME + EXE_SUFFIX, APP_NAME_KR + EXE_SUFFIX):
        path = os.path.join(DIST_DIR, name)
        if os.path.isfile(path):
            try:
                os.remove(path)
                log("이전 파일 삭제 : " + path)
            except PermissionError:
                die("이전에 만든 exe가 실행 중이라 새로 만들 수 없습니다.",
                    "  " + path,
                    "",
                    "작업표시줄에서 업무관리 프로그램을 완전히 종료한 뒤 다시 실행해 주세요.",
                    "(창을 닫아도 남아있다면 작업 관리자에서 업무관리.exe 를 끝내주세요)")
            except OSError:
                pass


def build(onefile, have_clr):
    mode = "onefile(단일 exe)" if onefile else "onedir(폴더 형태)"
    head("exe 생성 - %s" % mode, step=True)
    log("시간이 다소 걸립니다. 창을 닫지 말고 기다려 주세요.")

    clear_previous_outputs()

    args = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",              # dist 폴더를 지울지 되묻다가 중단되는 것을 막는다
        "--clean",
        "--onefile" if onefile else "--onedir",
        "--windowed",
        "--name", BUILD_NAME,       # 한글 이름은 빌드가 끝난 뒤에 바꾼다
        # --specpath 를 쓰면 PyInstaller가 상대 경로를 spec 파일 기준으로 찾기 때문에
        # 원본 경로는 반드시 절대 경로로 넘긴다 (web 폴더를 못 찾는 원인이 된다)
        "--add-data", os.path.join(HERE, "web") + os.pathsep + "web",
        "--collect-all", "webview",
        "--collect-data", "holidays",
        "--distpath", DIST_DIR,
        "--workpath", WORK_DIR,
        "--specpath", WORK_DIR,
        os.path.join(HERE, "main.py"),
    ]
    if have_clr:
        # main.py 앞에 옵션을 끼워넣는다
        args = args[:-1] + ["--collect-all", "clr_loader"] + args[-1:]

    started = time.time()
    rc, out = run_streaming(args, "PyInstaller")
    log("")
    log("PyInstaller 종료 코드 : %d (%.0f초 소요)" % (rc, time.time() - started))

    if rc != 0:
        die(*(["exe 생성 중 오류가 발생했습니다."] + diagnose(out)))
    return True


def diagnose(out):
    """PyInstaller 출력에서 자주 나오는 실패 원인을 찾아 안내 문구를 만든다."""
    low = out.lower()
    hints = []
    if "user aborted" in low:
        hints.append("dist 폴더를 지울지 묻는 질문에서 중단됐습니다. 다시 실행해 주세요.")
    if "access is denied" in low or "winerror 5" in low or "permissionerror" in low:
        hints += ["파일 접근이 거부됐습니다. 아래를 확인해 주세요.",
                  " - 업무관리 프로그램이 실행 중이면 완전히 종료",
                  " - 백신 실시간 검사가 dist 폴더를 막고 있는지 확인",
                  " - dist / build 폴더를 탐색기나 다른 창에서 열어두었다면 닫기"]
    if "when adding binary and data files" in low:
        hints.append("web 폴더를 찾지 못했습니다. main.py 옆에 web\\dashboard.html 이 있어야 합니다.")
    if "no module named" in low:
        hints.append("빠진 패키지가 있습니다. setup_and_build.bat 을 먼저 실행해 주세요.")
    if "no space left" in low or "not enough space" in low or "memoryerror" in low:
        hints.append("디스크 공간이나 메모리가 부족합니다. 여유 공간을 확보한 뒤 다시 시도해 주세요.")
    if not hints:
        hints.append("위쪽 로그의 마지막 부분에 원인이 적혀 있습니다. build_log.txt 를 확인해 주세요.")
    return hints


# ---------------------------------------------------------------------------
# 4단계 : 결과물이 실제로 만들어졌는지 확인하고 한글 이름으로 바꾼다
# ---------------------------------------------------------------------------

def finalize(onefile):
    """만들어진 exe 경로를 돌려준다. 파일이 없으면 None."""
    if onefile:
        built = os.path.join(DIST_DIR, BUILD_NAME + EXE_SUFFIX)
        if not os.path.isfile(built):
            return None
        target = os.path.join(DIST_DIR, APP_NAME_KR + EXE_SUFFIX)
    else:
        built = os.path.join(DIST_DIR, BUILD_NAME, BUILD_NAME + EXE_SUFFIX)
        if not os.path.isfile(built):
            return None
        target = os.path.join(DIST_DIR, BUILD_NAME, APP_NAME_KR + EXE_SUFFIX)

    try:
        if os.path.isfile(target):
            os.remove(target)
        os.replace(built, target)
    except OSError as e:
        log("[주의] 한글 이름으로 바꾸지 못했습니다(%s). 영문 이름 그대로 사용하시면 됩니다." % e)
        target = built

    if not onefile:
        # 폴더 이름도 한글로 바꿔준다 (실패해도 동작에는 지장 없음)
        src_dir = os.path.join(DIST_DIR, BUILD_NAME)
        dst_dir = os.path.join(DIST_DIR, APP_NAME_KR)
        try:
            if os.path.isdir(dst_dir):
                shutil.rmtree(dst_dir)
            os.replace(src_dir, dst_dir)
            target = os.path.join(dst_dir, os.path.basename(target))
        except OSError:
            pass
    return target


def report_missing_exe():
    head("[확인 필요] PyInstaller는 성공했는데 exe 파일이 없습니다")
    log("이 경우는 거의 대부분 백신/보안 프로그램이 방금 만들어진 exe를 격리한 것입니다.")
    log("(회사 PC의 보안 프로그램은 PyInstaller의 단일 exe를 자주 오탐합니다)")
    log("")
    log("dist 폴더 내용:")
    if os.path.isdir(DIST_DIR):
        entries = sorted(os.listdir(DIST_DIR))
        if entries:
            for name in entries:
                log("  - " + name)
        else:
            log("  (비어 있음)")
    else:
        log("  (dist 폴더 자체가 없습니다)")


def success(exe_path, onefile):
    size_mb = os.path.getsize(exe_path) / (1024 * 1024)
    head("완료!")
    log("만들어진 파일 : " + exe_path)
    log("크기          : %.1f MB" % size_mb)
    if onefile:
        log("")
        log("이 exe 파일 하나만 원하는 위치로 복사해서 쓰시면 됩니다.")
    else:
        log("")
        log("폴더 형태로 만들어졌습니다. \"%s\" 폴더 전체를 통째로 복사해서 쓰셔야 합니다."
            % os.path.basename(os.path.dirname(exe_path)))
        log("(폴더 안의 exe만 따로 빼내면 실행되지 않습니다)")
    if onefile and size_mb < 5:
        log("")
        log("[주의] 파일 크기가 지나치게 작습니다. 백신이 내용을 지웠을 수 있으니")
        log("       실행이 안 되면 dist 폴더를 백신 검사 예외로 등록한 뒤 다시 빌드해 주세요.")
    log("")
    log("데이터는 %APPDATA%\\WorkManager\\work_manager.db 에 저장되므로")
    log("이전 버전 exe를 이 파일로 교체해도 기록은 그대로 이어집니다.")


# ---------------------------------------------------------------------------

def main():
    global _log_file

    parser = argparse.ArgumentParser(description="업무관리 exe 빌드")
    parser.add_argument("--setup", action="store_true",
                        help="필요한 패키지를 먼저 설치한 뒤 빌드한다")
    parser.add_argument("--onedir", action="store_true",
                        help="단일 exe 대신 폴더 형태로 빌드한다 (백신이 exe를 지울 때)")
    opts = parser.parse_args()

    try:
        _log_file = open(LOG_PATH, "w", encoding="utf-8")
    except OSError:
        _log_file = None

    head("업무관리 프로그램 빌드 (v4.0.0)")
    log("시작 시각 : " + time.strftime("%Y-%m-%d %H:%M:%S"))
    log("로그 파일 : " + LOG_PATH)

    check_layout()
    if opts.setup:
        pip_install()
    have_clr = check_packages()

    onefile = not opts.onedir
    build(onefile, have_clr)
    exe_path = finalize(onefile)

    if exe_path is None and onefile:
        report_missing_exe()
        log("")
        log("폴더 형태(onedir)로 자동 재시도합니다. 이 방식은 백신에 덜 걸립니다...")
        onefile = False
        build(onefile, have_clr)
        exe_path = finalize(onefile)

    if exe_path is None:
        report_missing_exe()
        die("exe 파일을 만들지 못했습니다.",
            "",
            "백신/보안 프로그램에서 아래 폴더를 검사 예외(허용)로 등록한 뒤 다시 실행해 주세요.",
            "  " + HERE,
            "",
            "회사 정책상 예외 등록이 어렵다면, 격리된 파일을 보안 프로그램의",
            "\"격리 저장소\"에서 복원할 수 있는지 확인해 주세요.")

    success(exe_path, onefile)
    finish(0)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("\n사용자가 중단했습니다.")
        finish(1)
