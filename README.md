# AWE Streamlit Demo

Public Streamlit Community Cloud demo for AWE.

## Views

- Run AWE Demo: placeholder-safe demo runner. Phase 1 does not connect real runtime.
- AWE Dashboard: static dashboard snapshot copied from the main AWE repo for demo viewing only.

## Safety boundary

- No gold answers exposed.
- No hidden expected outputs intentionally linked as separate report artifacts.
- No private source registry secrets.
- No self-learning.
- No registry or inventory mutation.

## Local run

```powershell
cd C:\Users\Hasan\Documents\AWE_Streamlit_Demo
$env:PYTHONPATH='.'
python -m streamlit run apps\awe_streamlit_demo.py
```
