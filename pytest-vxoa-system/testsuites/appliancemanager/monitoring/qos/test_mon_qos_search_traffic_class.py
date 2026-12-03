import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monqos,
    pytest.mark.TestMonQoSSearchTrafficClass
]
class TestMonQoSSearchTrafficClass(VxoaTableSearchTemp, unittest.TestCase):
    """
    sel-658:Verify the "Search" function works correctly with Traffic Class view.
    author: yizhang
    """
    def init(self):
        self.page = MonQoS()
        self.page.waitWaitingDialogInvisiable()
        self.page.be.button(ui_name=self.page.el['button def_tc']).click()
        self.page.waitWaitingDialogInvisiable()
        self.search_columns = [self.page.el['table tc_tt']]
        self.tables = [self.page.tc_tb]
        
    def before(self):
        self.tgs = createAllTgInfos()
        sshLogin(self.tgs[0], self.tgs[1])
        time.sleep(30)
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click()
        self.page.waitWaitingDialogInvisiable()

    def restore(self):
        abortSshLogin(self.tgs[0])
        clearAllTgInfos(self.tgs)
    
    def test_monQoSSearchTrafficClass(self):
        self.vxoaTableSearchTemp()
