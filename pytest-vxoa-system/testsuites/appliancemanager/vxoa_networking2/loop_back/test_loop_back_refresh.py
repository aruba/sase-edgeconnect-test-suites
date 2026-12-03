import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.loop_back,
    pytest.mark.test_loop_back_refresh
]
class TestLoopBackRefresh(VxoaTableRefreshTemp, unittest.TestCase):
    """
    VXOA-49442: [VXOA-Configuration-Loopback] Verify the Refresh button in the Loopback page works well
    author: jlin
    """

    def init(self):
        self.page = ConfLoopback()

    def postData(self):
        self.page.addLoopbacks()
        time.sleep(30)

    def getUIData(self):
        self.step.genStep('Get UI data.')
        self.ui_rep = self.page.tb.data(columns=[self.page.el['table edit'], ''], included=False)
        return self.ui_rep

    def test_loop_back_refresh(self):
        self.vxoaTableRefreshTemp()
