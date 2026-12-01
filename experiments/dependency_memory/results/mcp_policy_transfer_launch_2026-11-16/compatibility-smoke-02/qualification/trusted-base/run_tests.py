import json,sys,unittest
from pathlib import Path
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
class RecordedResult(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.cases=[]
    def addSuccess(self,test):
        super().addSuccess(test);self.cases.append([test.id(),"passed"])
    def addFailure(self,test,error):
        super().addFailure(test,error);self.cases.append([test.id(),"failed"])
    def addError(self,test,error):
        super().addError(test,error);self.cases.append([test.id(),"error"])
    def addSkip(self,test,reason):
        super().addSkip(test,reason);self.cases.append([test.id(),"skipped"])
suite=unittest.defaultTestLoader.discover(str(root/"tests"))
result=unittest.TextTestRunner(resultclass=RecordedResult,verbosity=2).run(suite)
print(json.dumps({"cases":result.cases,"tests_run":result.testsRun,"passed":result.wasSuccessful()}))
raise SystemExit(0 if result.wasSuccessful() else 1)
