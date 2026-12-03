import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.sysinfo,
    pytest.mark.TestSystemInfoDefaultView
]
class TestSystemInfoDefaultView(unittest.TestCase):
    """
    Verify the System Info is the same as RestUI
    author: tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_SystemInfoDefaultView(self):
        sysinfo = SystemInfo()
        self.step.genStep("Verify the title '%s' is displayed" % sysinfo.el['text title'])
        assert_equal(sysinfo.be.icon(attr=sysinfo.el['section title']).text, sysinfo.el['text title'])
        rest = applianceGet(RestURL().SYSTEM_INFO)
        restinfo = sysinfo.parseRest(rest)
        info = {}
        for val in list(sysinfo.be.dict_filter(sysinfo.el, 'text info_').values()):
            self.step.genStep("Verify the Info '%s' is the same as RestURL" % val)
            info[val] = sysinfo.be.icon(attr="text: "+val).text
            if val == sysinfo.el['text info_uptime']:
                tmp = info[val].split()
                info[val] = 0
                for i in tmp:
                    if i[-1]=='d':
                        info[val] = info[val] + int(i[:-1]) * 24 * 60 * 60
                    if i[-1]=='h':
                        info[val] = info[val] + int(i[:-1]) * 60 * 60
                    if i[-1]=='m':
                        info[val] = info[val] + int(i[:-1]) * 60
                    if i[-1]=='s':
                        info[val] = info[val] + int(i[:-1])
                
                info[val] = info[val] * 1000
                self.step.genInfo("Info: %s, RestInfo: %s" % (info[val], restinfo[val]))
                assert_true(int(restinfo[val])-info[val]<=10000)
                continue
                
            if val == sysinfo.el['text info_datetime']:
                self.step.genInfo("Info: %s, RestInfo: %s" % (info[val], restinfo[val]))
                tmp = info[val].split()
                resttmp = restinfo[val].split()
                
                for i in range(len(tmp)):
                    if i==1:
                        act = tmp[i].split(':')
                        act = int(act[0]) * 3600 + int(act[1]) * 60 + int(act[2])
                        exp = resttmp[i].split(':')
                        exp = int(exp[0]) * 3600 + int(exp[1]) * 60 + int(exp[2])
                        assert_true(exp-act<=10)
                        continue
                    assert_equal(tmp[i], resttmp[i])
                continue
            
            if val == sysinfo.el['text info_serial']:
                restinfo[val] = restinfo[val].replace('-', '')
                
            self.step.genInfo("Info: %s, RestInfo: %s" % (info[val], restinfo[val]))
            assert_equal(str(info[val]).lower(), str(restinfo[val]).lower())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
