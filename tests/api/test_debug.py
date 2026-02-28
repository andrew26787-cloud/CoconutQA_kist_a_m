# tests/api/test_debug.py
import sys
import os


def test_debug_paths():
    print("\n🔍 Текущая директория:", os.getcwd())
    print("\n🔍 PYTHONPATH:")
    for path in sys.path:
        print(f"  - {path}")

    try:
        from resources.user_creds import SuperAdminCreds
        print(f"\n✅ SuperAdminCreds.USERNAME = {SuperAdminCreds.USERNAME}")
    except ImportError as e:
        print(f"\n❌ Ошибка импорта: {e}")

        # Проверим, видит ли Python папку resources
        import glob
        resources_paths = glob.glob("**/resources", recursive=True)
        print(f"\n🔍 Найденные папки resources: {resources_paths}")