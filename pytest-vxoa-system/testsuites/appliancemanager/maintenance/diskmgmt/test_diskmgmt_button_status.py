import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.diskmgmt,
    pytest.mark.test_diskmgmt_button_status
]
class TestDiskManagememtButtonStatus(unittest.TestCase):
    """
    Verify the status of buttons when selecting different disk entries.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_DiskManagememtButtonStatus(self):
        dm = DiskMgmt()
        self.step.genStep("Get columns data in the table.")
        table_data = dm.tb.data()
        self.step.genStep("Select disk entries one by one, and verify the status of buttons")
        for entry in table_data:
            dm.tb.select(row=entry[0])
            if entry[5] == 'no':
                exp_rem = False
                exp_ins = False if entry[1] == 'OK' else True
            else:
                exp_ins = False
                exp_rem = True if entry[1] == 'OK' else False
            act_rem = dm.be.button(ui_name=dm.el['button def_remove']).is_enabled()
            act_ins = dm.be.button(ui_name=dm.el['button def_insert']).is_enabled()
            self.step.genInfo("Remove Button Expected: %s. Actual: %s." % (exp_rem,act_rem))
            assert_equal(exp_rem,act_rem)
            self.step.genInfo("Insert Button Expected: %s. Actual: %s." % (exp_ins,act_ins))
            assert_equal(exp_ins,act_ins)
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
