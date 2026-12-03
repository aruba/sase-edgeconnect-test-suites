import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.loop_back,
    pytest.mark.test_loop_back_search
]
class TestLoopBackSearch(VxoaTableSearchTemp, unittest.TestCase):
    """
    VXOA-49402: [VXOA-Configuration-Loopback] Verify the search function in the Loopback page works well
    author: jlin
    """

    def init(self):
        self.page = ConfLoopback()
        self.search_columns = [self.page.el['table interface']]

    def before(self):
        self.page.addLoopbacks()
        self.page.be.button(ui_name=self.page.el['button refresh']).click(10)

    def restore(self):
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el["button def_apply"], section=self.page.el["text title"]).click()


    def test_loop_back_search(self):
        self.vxoaTableSearchTemp()
