import os
from unittest_globals import UnitTestGlobals 

sps=UnitTestGlobals.getTestbed().SPs()
sp_list = {'a':['awacommon','awavx'],
           'c':['awacommon','awavr'],
           'd':['awacommon','awanx'],
           'e':['awacommon','awart']}
for sp in sps:
    os.environ['SELENIUM_APPLIANCE']=str(sp)
    sp_postfix = sp['name'][-1]
    if sp_postfix in sp_list:
        group = ''
        for grp in sp_list[sp_postfix]:
            group = group + ' --group=' + grp
        os.system("python run_tests.py {} --with-xunit --xunit-file=TestResult/testResult{}.xml \
                  --logging-level=INFO --log-file=TestResult/`date +%Y%m%d%H%M%S`.txt".format(group, sp['name']))
