#!/usr/bin/env python3
"""基本電學大師通 — 可攜式 Android 編譯腳本（Codex 還原用）。

從倉庫根目錄直接編譯出與正式版相同介面的 APK（assets/ 原封不動打包）。
需求：JDK 17、Android SDK（build-tools 與 platforms;android-36 或 34）。
環境變數：
    ANDROID_HOME / ANDROID_SDK_ROOT   SDK 路徑（必填，或 sdk 在預設位置）
    JAVA_HOME                         JDK 路徑（選填）
    KEYSTORE                          簽章金鑰路徑（選填；未給則產出 unsigned APK）
    KEYSTORE_PASSWORD                 簽章密碼（有 KEYSTORE 時必填，不寫死、不入庫）
    KEY_ALIAS                         金鑰別名（預設 electronics）
    BUNDLETOOL_JAR                    bundletool.jar 路徑（選填，有才產 AAB）
用法：
    python3 build.py            # dist/electronics-master.apk（有金鑰則簽章）
    python3 build.py --aab      # 另產 AAB（需 BUNDLETOOL_JAR）
    python3 build.py --restore-icons-only  # 只還原 base64 圖示（res/ 與 chrome-extension/icons/）
"""
import argparse, base64, os, pathlib, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent
VERSION_NAME, VERSION_CODE = "1.5", 6
MIN_SDK, TARGET_SDK = 26, 36

def find_sdk():
    for k in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        if os.environ.get(k):
            return pathlib.Path(os.environ[k])
    for p in (pathlib.Path.home()/"Android/Sdk", pathlib.Path.home()/"workspace/android-build/sdk"):
        if p.exists():
            return p
    sys.exit("找不到 Android SDK，請設定 ANDROID_HOME")

def newest(d):
    xs = sorted([p for p in d.iterdir() if p.is_dir()], reverse=True) if d.exists() else []
    return xs[0] if xs else None

def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def restore_icons():
    """圖示 PNG 為二進位、snapshot(UTF-8) 推不上 GitHub，改以 .b64 文字入庫；
    編譯前還原成原圖示：res-base64/<path>.b64 -> res/<path>，
    chrome-extension/icons/*.png.b64 -> 同目錄 *.png（若有）。"""
    done = []
    src = ROOT / "res-base64"
    if src.exists():
        for b in sorted(src.rglob("*.b64")):
            dst = ROOT / "res" / b.relative_to(src).with_suffix("")
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(base64.b64decode(b.read_text(encoding="ascii")))
            done.append(dst)
    ext = ROOT / "chrome-extension" / "icons"
    if ext.exists():
        for b in sorted(ext.glob("*.b64")):
            dst = b.with_suffix("")
            dst.write_bytes(base64.b64decode(b.read_text(encoding="ascii")))
            done.append(dst)
    for d in done:
        print("還原圖示:", d.relative_to(ROOT))
    return done

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aab", action="store_true")
    ap.add_argument("--restore-icons-only", action="store_true")
    args = ap.parse_args()
    restore_icons()
    if args.restore_icons_only:
        return
    sdk = find_sdk()
    bt = newest(sdk/"build-tools") or sys.exit("SDK 缺 build-tools")
    plat = newest(sdk/"platforms") or sys.exit("SDK 缺 platforms")
    android_jar = plat/"android.jar"
    if os.environ.get("JAVA_HOME"):
        os.environ["PATH"] = str(pathlib.Path(os.environ["JAVA_HOME"])/"bin") + os.pathsep + os.environ.get("PATH","")
    javac = shutil.which("javac")
    if not javac:
        for cand in [pathlib.Path(os.environ.get("JAVA_HOME",""))/"bin/javac",
                     *sorted((pathlib.Path.home()/"workspace/android-build/tools").glob("jdk*/bin/javac")),
                     *sorted(pathlib.Path("/usr/lib/jvm").glob("*/bin/javac"))]:
            if cand.exists():
                javac = str(cand)
                os.environ["PATH"] = str(cand.parent) + os.pathsep + os.environ.get("PATH","")
                break
    if not javac:
        sys.exit("找不到 javac，請安裝 JDK 17 並設定 JAVA_HOME")
    out = ROOT/"dist"; work = out/"work"
    if work.exists(): shutil.rmtree(work)
    (work/"classes").mkdir(parents=True); (work/"dex").mkdir(); (work/"gen").mkdir()
    res = ROOT/"res"
    link = [bt/"aapt2","link","-o",work/"unsigned.apk","-I",android_jar,
            "--manifest",ROOT/"AndroidManifest.xml","-A",ROOT/"assets",
            "--java",work/"gen","--min-sdk-version",MIN_SDK,
            "--target-sdk-version",TARGET_SDK,
            "--version-code",VERSION_CODE,"--version-name",VERSION_NAME]
    if res.exists() and any(res.rglob("*.*")):
        run([bt/"aapt2","compile","--dir",res,"-o",work/"res.zip"])
        link.append(work/"res.zip")
    run(link)
    javas = [str(p) for p in (ROOT/"src").rglob("*.java")] + [str(p) for p in (work/"gen").rglob("*.java")]
    run([javac,"-encoding","UTF-8","-source","17","-target","17","-cp",android_jar,"-d",work/"classes",*javas])
    classes = [str(p) for p in (work/"classes").rglob("*.class")]
    run([bt/"d8","--lib",android_jar,"--min-api",MIN_SDK,"--output",work/"dex",*classes])
    run(["zip","-q",work/"unsigned.apk","-j",work/"dex/classes.dex"])
    run([bt/"zipalign","-f","4",work/"unsigned.apk",work/"aligned.apk"])
    apk = out/"electronics-master.apk"; out.mkdir(exist_ok=True)
    ks, pw = os.environ.get("KEYSTORE"), os.environ.get("KEYSTORE_PASSWORD")
    if ks:
        if not pw: sys.exit("有 KEYSTORE 必須以環境變數 KEYSTORE_PASSWORD 提供密碼")
        run([bt/"apksigner","sign","--ks",ks,"--ks-pass",f"pass:{pw}","--key-pass",f"pass:{pw}",
             "--ks-key-alias",os.environ.get("KEY_ALIAS","electronics"),"--out",apk,work/"aligned.apk"])
    else:
        shutil.copyfile(work/"aligned.apk", apk)
        print("未給 KEYSTORE：產出 unsigned APK（介面相同，正式發布需自備金鑰簽章）")
    print("APK:", apk)
    if args.aab:
        jar = os.environ.get("BUNDLETOOL_JAR") or sys.exit("--aab 需 BUNDLETOOL_JAR")
        proto, module = work/"proto", work/"module"
        (module/"manifest").mkdir(parents=True); (module/"dex").mkdir()
        cmd = [bt/"aapt2","link","--proto-format","-o",proto/"base.apk","-I",android_jar,
               "--manifest",ROOT/"AndroidManifest.xml","-A",ROOT/"assets",
               "--min-sdk-version",MIN_SDK,"--target-sdk-version",TARGET_SDK,
               "--version-code",VERSION_CODE,"--version-name",VERSION_NAME]
        if (work/"res.zip").exists(): cmd.append(work/"res.zip")
        proto.mkdir(exist_ok=True); run(cmd)
        run(["unzip","-q","-o",proto/"base.apk"], cwd=proto)
        shutil.copyfile(proto/"AndroidManifest.xml", module/"manifest/AndroidManifest.xml")
        for n in ("resources.pb","res","assets"):
            s = proto/n
            if s.is_file(): shutil.copyfile(s, module/n)
            elif s.is_dir(): shutil.copytree(s, module/n)
        shutil.copyfile(work/"dex/classes.dex", module/"dex/classes.dex")
        run(["zip","-qr",work/"base.zip","."], cwd=module)
        aab = out/"electronics-master.aab"
        run(["java","-jar",jar,"build-bundle",f"--modules={work/'base.zip'}",f"--output={work/'unsigned.aab'}","--overwrite"])
        if ks:
            run(["jarsigner","-keystore",ks,"-storepass",pw,"-keypass",pw,
                 "-signedjar",aab,work/"unsigned.aab",os.environ.get("KEY_ALIAS","electronics")])
        else:
            shutil.copyfile(work/"unsigned.aab", aab)
        print("AAB:", aab)

if __name__ == "__main__":
    main()
