"""python render.py <저장 폴더> : Secret 문서 카드 5장을 뽑고 넘침을 검사한다. 도구와 base.css는 ../dcs-insta-2027의 것을 쓴다."""
from pathlib import Path
here = Path(__file__).resolve().parent
import importlib.util as U
spec = U.spec_from_file_location("cards", here.parent / "dcs-insta-2027" / "render.py")
R = U.module_from_spec(spec); spec.loader.exec_module(R)
R.here, R.NAME = here, {'secret': '새움학원 Secret 문서 인스타'}
R.main()
