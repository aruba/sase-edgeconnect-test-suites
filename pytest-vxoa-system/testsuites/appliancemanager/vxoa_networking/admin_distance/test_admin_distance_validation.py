import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.admin_distance,
    pytest.mark.test_admin_distance_validation
]
class TestPeerPriorityValidation(unittest.TestCase):
    """
    Verify validation for 'Distance'
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = ConfAdminDistance()
        self.msg_bar = self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg'], comment='Global Message')

    def test_ConfAdminDistanceValidation(self):
        invalichar1 =  genRandomChar(str_type = "alphabet",length=6)
        invalichar2 =  genRandomChar(str_type = "spec_char",length=6)
        self.peer_name = self.page.el['table distance']
        self.cancel_btn = self.page.be.button(ui_name=self.page.el['button cancel'])
        self.apply_btn = self.page.be.button(ui_name=self.page.el['button apply'])

        self.step.genStep("Set '!@#' or 'ADV' for 'Distance', Verify the message:%s" %self.page.el['text validation_distance_message'])
        for i in range(0,7):
            for j in [invalichar1,invalichar2]:
                self.page.tb.set(row=i+1, value={self.page.el['table distance']: j})
                assert_equal(self.msg_bar.text, self.page.el['text validation_distance_message'])
                self.cancel_btn.click(1)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

