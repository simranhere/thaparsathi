import subprocess,sys,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
os.environ['OPENBLAS_NUM_THREADS']=os.environ['OMP_NUM_THREADS']='1'
for module in ['prepare','ml','experiments','export_net','challenge','build','verify','report']:
    print('Running',module,flush=True)
    subprocess.run([sys.executable,module+'.py'],check=True)
