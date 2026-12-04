"""Build the Android test app: python tools/build_android.py [--install]     -> out/catarena-debug.apk

No Gradle: aapt2 + javac + d8 + apksigner straight from %LOCALAPPDATA%/catarena-android (JDK 17 and three SDK packages, downloaded 2026-12-03; delete
that folder to remove everything). Signed with a throw-away test key kept there, so this file is for phones and emulators, not for the store.
--install puts it on the connected device and starts it; --url http://127.0.0.1:8778/ opens another server (adb reverse is set up).
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
T = Path(os.environ["LOCALAPPDATA"]) / "catarena-android"
JDK, BT, JAR, ADB = next((T / "jdk").iterdir()), T / "sdk/build-tools", T / "sdk/platform/android.jar", T / "sdk/platform-tools/adb.exe"
A, W, APK = ROOT / "android", T / "build", ROOT / "out" / "catarena-debug.apk"
ENV = {**os.environ, "JAVA_HOME": str(JDK), "PATH": f"{JDK / 'bin'};{os.environ['PATH']}"}


def run(*a):
    r = subprocess.run([str(x) for x in a], env=ENV, capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, timeout=180)      # the .bat wrappers hang here, so java runs the jars directly
    if r.returncode:
        sys.exit(f"{Path(str(a[0])).name} failed:\n{(r.stdout + r.stderr)[-3000:]}")
    return r.stdout


def main():
    shutil.rmtree(W, ignore_errors=True)
    for d in ("cls", "gen"):
        (W / d).mkdir(parents=True)
    APK.parent.mkdir(exist_ok=True)
    im = Image.open(ROOT / "design/gen/nav_cat/source.png").convert("RGBA")            # icon: the game's cat on a transparent 108 dp canvas (launcher crops to the middle)
    im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    k = 432 * .56 / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    fg = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
    fg.alpha_composite(im, ((432 - im.width) // 2, (432 - im.height) // 2))
    fg.save(A / "res/drawable-nodpi/icon_fg.png")
    run(BT / "aapt2.exe", "compile", "--dir", A / "res", "-o", W / "res.zip")
    run(BT / "aapt2.exe", "link", "-o", W / "a.apk", "-I", JAR, "--manifest", A / "AndroidManifest.xml", "--java", W / "gen", "--min-sdk-version", "26", "--target-sdk-version", "36",
        "--version-code", "1", "--version-name", "0.1", "--debug-mode", "--auto-add-overlay", W / "res.zip")
    run(JDK / "bin/javac.exe", "-encoding", "utf-8", "-source", "11", "-target", "11", "-nowarn", "-classpath", JAR, "-d", W / "cls", *(A / "src").rglob("*.java"), *(W / "gen").rglob("*.java"))
    run(JDK / "bin/java.exe", "-cp", BT / "lib/d8.jar", "com.android.tools.r8.D8", "--lib", JAR, "--min-api", "26", "--output", W, *(W / "cls").rglob("*.class"))
    import zipfile
    with zipfile.ZipFile(W / "a.apk", "a", zipfile.ZIP_DEFLATED) as z:
        z.write(W / "classes.dex", "classes.dex")
    run(BT / "zipalign.exe", "-f", "4", W / "a.apk", W / "b.apk")
    key = T / "test.keystore"
    if not key.exists():
        run(JDK / "bin/keytool.exe", "-genkeypair", "-keystore", key, "-storepass", "android", "-keypass", "android", "-alias", "test", "-keyalg", "RSA", "-keysize", "2048", "-validity", "9000", "-dname", "CN=Test")
    run(JDK / "bin/java.exe", "-jar", BT / "lib/apksigner.jar", "sign", "--ks", key, "--ks-pass", "pass:android", "--out", APK, W / "b.apk")
    print(f"{APK}: {APK.stat().st_size // 1024} KB")
    if "--install" in sys.argv:
        print(run(ADB, "install", "-r", APK).strip().splitlines()[-1])
        extra = []
        if "--url" in sys.argv:
            extra = ["--es", "url", sys.argv[sys.argv.index("--url") + 1]]
            run(ADB, "reverse", "tcp:8778", "tcp:8778")
        run(ADB, "shell", "am", "start", "-S", "-n", "com.catarena.app/.MainActivity", *extra)


if __name__ == "__main__":
    main()
