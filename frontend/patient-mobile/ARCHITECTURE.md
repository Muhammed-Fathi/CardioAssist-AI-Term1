# تنظيم الكود

```
lib/
  core/
    di/            app_dependencies.dart  (هنا كل حاجة بتتوصل ببعض)
    network/       الاتصال بالباك إند وعنوان السيرفر
    storage/       الـ token والتخزين المحلي
    localization/  كل نصوص العربي والإنجليزي (ملف لكل feature)
    errors/  settings/  theme/
  features/<name>/
    data/          models + repositories (كلام السيرفر والتخزين)
    domain/        entities + repository interfaces + use cases
    presentation/  screens + controllers
```

- عايزة تغيري نص؟ `core/localization/`. النصوص المشتركة ورسايل الأخطاء في `common_strings.dart`.
- البيانات اللي الباك إند مش بيقبلها (الاسم، التليفون، الكوليسترول، السكر، المية، التدخين،
  التاريخ العائلي، الأمراض المزمنة) متخزنة على الموبايل بس، لكل مريض لوحده.

# التشغيل

```
flutter pub get
flutter analyze
flutter run                      # emulator
# موبايل حقيقي بـ USB:
adb reverse tcp:8000 tcp:8000
flutter run --dart-define=API_BASE_URL=http://127.0.0.1:8000
```
