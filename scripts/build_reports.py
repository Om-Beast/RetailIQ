"""Python MIS orchestration; authors editable XLSX through the provided runtime.

Existing reports are included for use in Excel without this development runtime.
This builder requires the Codex primary artifact runtime; it is not a public npm
dependency. See docs/EXCEL_GUIDE.md for portable template refresh instructions.
"""
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile
import time
from prepare_reports import prepare,ROOT


def build_reports():
    prepare()
    runtime_node=os.getenv('CODEX_PRIMARY_RUNTIME_NODE')
    runtime_modules=os.getenv('CODEX_PRIMARY_RUNTIME_NODE_MODULES')
    if not runtime_node or not runtime_modules:
        raise SystemExit('The optional authoring builder needs the Codex primary artifact runtime. Included Excel workbooks open normally; use Excel Refresh / the documented input tables on Windows.')
    output=ROOT.parent/'outputs/retailiq';output.mkdir(parents=True,exist_ok=True)
    (ROOT/'docs/validation').mkdir(parents=True,exist_ok=True)
    started=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='retailiq-excel-') as task_tmp:
        tmp=Path(task_tmp);(tmp/'node_modules').symlink_to(runtime_modules,target_is_directory=True)
        shutil.copyfile(ROOT/'scripts/build_workbook.mjs',tmp/'build_workbook.mjs')
        env=os.environ.copy();env.update(RETAILIQ_ROOT=str(ROOT),RETAILIQ_OUTPUT_DIR=str(output))
        subprocess.run([runtime_node,'--max-old-space-size=2400','--expose-gc',str(tmp/'build_workbook.mjs')],cwd=tmp,env=env,check=True)
    result=dict(elapsed_seconds=round(time.perf_counter()-started,3),reports=9,manual_workflow_benchmark='Not measured')
    (ROOT/'docs/validation/report_runtime.json').write_text(json.dumps(result,indent=2));print(result)


if __name__=='__main__':build_reports()
