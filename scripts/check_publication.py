"""공개 대상의 파일명만 보고하며 탐지한 비밀값은 출력하지 않습니다."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = [re.compile(r"sk-[A-Za-z0-9_-]{24,}"), re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),
            re.compile(r"hf_[A-Za-z0-9]{30,}"), re.compile(r"rnd_[A-Za-z0-9]{20,}"),
            re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----")]

def scan():
    git = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True)
    if git.returncode:
        raise RuntimeError("먼저 프로젝트 폴더에서 Git 저장소를 초기화하세요.")
    findings = []
    for name in git.stdout.splitlines():
        path = ROOT / name
        if not path.is_file():
            continue
        if path.name.startswith(".env") and path.name != ".env.example":
            findings.append((name, "environment file"))
            continue
        if path.suffix == ".zip" or "data/raw/" in name:
            findings.append((name, "unreviewed archive/raw material"))
            continue
        content = path.read_text(errors="replace")
        if any(p.search(content) for p in PATTERNS):
            findings.append((name, "credential pattern"))
    return findings

if __name__ == "__main__":
    findings = scan()
    for name, reason in findings:
        print(f"CHECK {name}: {reason}")
    print("PASS: 공개 대상에서 알려진 비밀 패턴을 찾지 못했습니다. 수동 검토는 별도입니다." if not findings else "FAIL: 공개 전 검토가 필요합니다.")
    raise SystemExit(bool(findings))
