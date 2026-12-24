import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "companion"))
import companion
assert companion.SLOTS == [3, 2, 1, 4, 5, 6]
assert companion.profile_dir(3).name == "muse3"
print("companion tests pass")
