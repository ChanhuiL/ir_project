# 정보검색 기말 프로젝트
TF-IDF & BM25 기반 간략한 검색 시스템

# 빠른 실행
```powershell
# if needed
conda create -n ir_final python=3.13 -y
conda activate ir_final

python -m pip install -r requirements.txt

python -m scripts.build_index
python -m scripts.build_docstore

python app.py
```
