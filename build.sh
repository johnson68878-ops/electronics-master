#!/bin/bash
set -e
export JAVA_TOOL_OPTIONS=-Djava.io.tmpdir=$HOME/workspace/android-build/tmp
export JAVA_HOME=$HOME/workspace/android-build/tools/jdk-17.0.21.1+2
export ANDROID_HOME=$HOME/workspace/android-build/sdk
export PATH=$JAVA_HOME/bin:$PATH
BT=$ANDROID_HOME/build-tools/36.1.0
APP=$HOME/workspace/android-build/apps/electronics
OUT=$APP/out
KEYDIR=$HOME/.android-keys
PW=${KEYSTORE_PASSWORD:?}
rm -rf $OUT && mkdir -p $OUT/classes $OUT/dex $OUT/res $OUT/proto $OUT/module $OUT/gen
$BT/aapt2 compile --dir $APP/res -o $OUT/res.zip
$BT/aapt2 link -o $OUT/unsigned.apk -I $ANDROID_HOME/platforms/android-36/android.jar \
  --manifest $APP/AndroidManifest.xml -A $APP/assets --java $OUT/gen \
  --min-sdk-version 26 --target-sdk-version 36 --version-code 6 --version-name 1.5 \
  $OUT/res.zip
javac -encoding UTF-8 -source 17 -target 17 -cp $ANDROID_HOME/platforms/android-36/android.jar \
  -d $OUT/classes $(find $APP/src $OUT/gen -name "*.java")
$BT/d8 --lib $ANDROID_HOME/platforms/android-36/android.jar --min-api 26 \
  --output $OUT/dex $(find $OUT/classes -name '*.class')
cd $OUT && zip -q unsigned.apk -j dex/classes.dex
$BT/zipalign -f 4 $OUT/unsigned.apk $OUT/aligned.apk
mkdir -p $HOME/workspace/your_files/app-apks
$BT/apksigner sign --ks $KEYDIR/electronics-release.keystore --ks-pass pass:"$PW" --key-pass pass:"$PW" \
  --ks-key-alias electronics \
  --out "$HOME/workspace/your_files/app-apks/electronics-full.apk" $OUT/aligned.apk
cp "$HOME/workspace/your_files/app-apks/electronics-full.apk" "$HOME/workspace/your_files/app-apks/基本電學大師通-完整版.apk"
rm -f "$HOME/workspace/your_files/app-apks/electronics-full.apk.idsig"
# AAB
$BT/aapt2 link --proto-format -o $OUT/proto/base.apk \
  -I $ANDROID_HOME/platforms/android-36/android.jar \
  --manifest $APP/AndroidManifest.xml -A $APP/assets \
  --min-sdk-version 26 --target-sdk-version 36 --version-code 6 --version-name 1.5 \
  $OUT/res.zip
cd $OUT/proto && unzip -q -o base.apk
mkdir -p $OUT/module/manifest $OUT/module/dex
cp $OUT/proto/AndroidManifest.xml $OUT/module/manifest/
cp $OUT/proto/resources.pb $OUT/module/ 2>/dev/null || true
cp -r $OUT/proto/res $OUT/module/ 2>/dev/null || true
cp -r $OUT/proto/assets $OUT/module/ 2>/dev/null || true
cp $OUT/dex/classes.dex $OUT/module/dex/
cd $OUT/module && zip -qr $OUT/base.zip .
java -jar $HOME/workspace/android-build/tools/bundletool.jar build-bundle \
  --modules=$OUT/base.zip --output=$OUT/unsigned.aab
jarsigner -keystore $KEYDIR/electronics-release.keystore -storepass "$PW" -keypass "$PW" \
  -signedjar "$HOME/workspace/your_files/app-apks/electronics-full.aab" \
  $OUT/unsigned.aab electronics >/dev/null
cp "$HOME/workspace/your_files/app-apks/electronics-full.aab" "$HOME/workspace/your_files/app-apks/基本電學大師通-完整版.aab"
echo BUILD_OK
